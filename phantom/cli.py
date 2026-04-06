"""PHANTOM CLI — Federated RAG with Differential Privacy."""

from __future__ import annotations

import structlog
import typer

structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.dev.ConsoleRenderer(colors=True),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    logger_factory=structlog.PrintLoggerFactory(),
)

from phantom.config import PhantomConfig  # noqa: E402
from phantom.evaluation.tradeoff import TradeoffAnalyzer  # noqa: E402
from phantom.fedavg.trainer import FedAvgTrainer  # noqa: E402
from phantom.federation.protocol import FederatedQueryProtocol  # noqa: E402
from phantom.silo.manager import SiloManager  # noqa: E402

app = typer.Typer(
    name="phantom",
    help="PHANTOM - Federated RAG with Differential Privacy",
    no_args_is_help=True,
)


def _build_system(use_mock: bool = True) -> tuple[PhantomConfig, SiloManager]:
    """Initialize config and silo manager."""
    config = PhantomConfig()
    config.embedding.use_mock = use_mock
    manager = SiloManager(config)
    manager.initialize()
    manager.load_sample_data()
    return config, manager


@app.command()
def init(
    mock: bool = typer.Option(True, "--mock/--real", help="Use mock embeddings (no sentence-transformers needed)"),
) -> None:
    """Initialize silos with sample data and verify setup."""
    config, manager = _build_system(use_mock=mock)

    typer.echo("\n=== PHANTOM System Initialized ===\n")
    model_label = "MOCK (hash-based)" if manager.embedding_model.is_mock else config.embedding.model_name
    typer.echo(f"  Embedding model: {model_label}")
    typer.echo(f"  Embedding dim:   {manager.embedding_model.dimension}")
    typer.echo(f"  Privacy mech:    {config.privacy.mechanism}")
    typer.echo(f"  Composition:     {config.privacy.composition}")
    typer.echo(f"  Total documents: {manager.total_documents()}")
    typer.echo()

    for silo in manager.silos.values():
        typer.echo(f"  [{silo.silo_id}] {silo.name}: {silo.doc_count} docs, budget={silo.settings.epsilon_budget}")

    typer.echo("\n  System ready.\n")


@app.command()
def query(
    text: str = typer.Argument(..., help="Query text"),
    epsilon: float = typer.Option(1.0, "--epsilon", "-e", help="Per-silo epsilon budget"),
    top_k: int = typer.Option(10, "--top-k", "-k", help="Number of results"),
    mock: bool = typer.Option(True, "--mock/--real", help="Use mock embeddings"),
) -> None:
    """Run a federated RAG query across all silos."""
    config, manager = _build_system(use_mock=mock)
    protocol = FederatedQueryProtocol(manager, config)

    result = protocol.query_with_content(
        query_text=text,
        epsilon=epsilon,
        top_k=top_k,
    )

    typer.echo("\n=== Federated Query Results ===")
    typer.echo(f"  Query ID:        {result.query_id}")
    typer.echo(f"  Query:           {result.query_text}")
    typer.echo(f"  Epsilon/silo:    {result.epsilon_per_silo}")
    typer.echo(f"  Silos queried:   {result.silos_queried}")
    typer.echo(f"  Silos responded: {result.silos_responded}")
    typer.echo(f"  Silos exhausted: {result.silos_exhausted}")
    typer.echo(f"  Total epsilon:   {result.total_epsilon_spent}")
    typer.echo()

    if not result.results:
        typer.echo("  No results found.")
        return

    for r in result.results:
        typer.echo(f"  #{r.rank} [{r.silo_id}] {r.doc_id} (score: {r.noised_score:.4f})")
        if r.content:
            # Truncate long content
            display = r.content[:120] + "..." if len(r.content) > 120 else r.content
            typer.echo(f"     {display}")
        typer.echo()


@app.command()
def budget(
    mock: bool = typer.Option(True, "--mock/--real", help="Use mock embeddings"),
) -> None:
    """Show privacy budget status for all silos."""
    config, manager = _build_system(use_mock=mock)

    typer.echo("\n=== Privacy Budget Status ===\n")
    typer.echo(f"  {'Silo':<15} {'Budget':>8} {'Consumed':>10} {'Remaining':>10} {'Queries':>8} {'Status':>10}")
    typer.echo(f"  {'-'*15} {'-'*8} {'-'*10} {'-'*10} {'-'*8} {'-'*10}")

    for snap in manager.all_budget_snapshots():
        status = "EXHAUSTED" if snap.is_exhausted else "active"
        pct = (snap.consumed / snap.total_budget * 100) if snap.total_budget > 0 else 0
        typer.echo(
            f"  {snap.silo_id:<15} {snap.total_budget:>8.2f} "
            f"{snap.consumed:>9.2f} ({pct:>4.0f}%) "
            f"{snap.remaining:>6.2f} {snap.queries_served:>8} {status:>10}"
        )
    typer.echo()


@app.command()
def fedavg(
    rounds: int = typer.Option(5, "--rounds", "-r", help="Number of FedAvg rounds"),
    mock: bool = typer.Option(True, "--mock/--real", help="Use mock embeddings"),
) -> None:
    """Run federated averaging training across silos."""
    config, manager = _build_system(use_mock=mock)
    trainer = FedAvgTrainer(manager, config)

    typer.echo(f"\n=== FedAvg Training ({rounds} rounds) ===\n")
    typer.echo(f"  Local epochs:    {config.fedavg.local_epochs}")
    typer.echo(f"  Learning rate:   {config.fedavg.learning_rate}")
    typer.echo(f"  Clip norm:       {config.fedavg.clip_norm}")
    typer.echo(f"  DP noise mult:   {config.fedavg.dp_noise_multiplier}")
    typer.echo()

    result = trainer.train(rounds=rounds)

    typer.echo(f"\n  {'Round':>6} {'Silos':>6} {'Samples':>8} {'Avg Loss':>10} {'Weight Norm':>12}")
    typer.echo(f"  {'-'*6} {'-'*6} {'-'*8} {'-'*10} {'-'*12}")

    for rr in result.rounds:
        typer.echo(
            f"  {rr.round_num:>6} {len(rr.participating_silos):>6} "
            f"{rr.total_samples:>8} {rr.avg_local_loss:>10.4f} {rr.global_weight_norm:>12.4f}"
        )

    typer.echo(f"\n  Final global weight norm: {result.final_global_norm:.4f}")
    typer.echo("  Training complete.\n")


@app.command()
def evaluate(
    epsilon: float = typer.Option(1.0, "--epsilon", "-e", help="Epsilon for evaluation"),
    mock: bool = typer.Option(True, "--mock/--real", help="Use mock embeddings"),
) -> None:
    """Evaluate retrieval quality at a specific epsilon."""
    from phantom.evaluation.metrics import mean_reciprocal_rank, ndcg_at_k, precision_at_k, recall_at_k
    from phantom.silo.sample_data import EVALUATION_QUERIES

    config, manager = _build_system(use_mock=mock)
    protocol = FederatedQueryProtocol(manager, config)

    typer.echo(f"\n=== Evaluation at epsilon={epsilon} ===\n")

    all_ndcg = []
    all_prec = []
    all_recall = []
    all_mrr = []

    for q in EVALUATION_QUERIES:
        result = protocol.query(q["query"], epsilon=epsilon, top_k=10)
        retrieved = [r.doc_id for r in result.results]
        relevant = set(q["relevant_docs"])

        n = ndcg_at_k(retrieved, relevant, k=10)
        p = precision_at_k(retrieved, relevant, k=10)
        r = recall_at_k(retrieved, relevant, k=10)
        m = mean_reciprocal_rank(retrieved, relevant)

        all_ndcg.append(n)
        all_prec.append(p)
        all_recall.append(r)
        all_mrr.append(m)

        typer.echo(f"  Q: {q['query'][:70]}...")
        typer.echo(f"    NDCG@10={n:.4f}  P@10={p:.4f}  R@10={r:.4f}  MRR={m:.4f}")
        typer.echo()

    import numpy as np
    typer.echo("  --- Averages ---")
    typer.echo(f"  NDCG@10:    {np.mean(all_ndcg):.4f}")
    typer.echo(f"  P@10:       {np.mean(all_prec):.4f}")
    typer.echo(f"  R@10:       {np.mean(all_recall):.4f}")
    typer.echo(f"  MRR:        {np.mean(all_mrr):.4f}")
    typer.echo()


@app.command()
def tradeoff(
    trials: int = typer.Option(3, "--trials", "-t", help="Trials per epsilon (for noise averaging)"),
    mock: bool = typer.Option(True, "--mock/--real", help="Use mock embeddings"),
) -> None:
    """Generate the privacy-utility tradeoff curve (the research contribution)."""
    config, manager = _build_system(use_mock=mock)
    analyzer = TradeoffAnalyzer(manager, config)

    typer.echo("\n=== Privacy-Utility Tradeoff Analysis ===\n")
    typer.echo(f"  Trials per epsilon: {trials}")
    typer.echo("  Evaluation queries: 10")
    typer.echo("  Computing...\n")

    curve = analyzer.run(num_trials=trials)
    output = analyzer.format_curve_ascii(curve)
    typer.echo(output)
    typer.echo()


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Bind host"),
    port: int = typer.Option(8000, "--port", "-p", help="Bind port"),
) -> None:
    """Start the FastAPI server."""
    import uvicorn
    typer.echo(f"\n  Starting PHANTOM server on {host}:{port}...\n")
    uvicorn.run("phantom.server:app", host=host, port=port, reload=False)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
