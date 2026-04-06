# PHANTOM — Federated RAG with Differential Privacy

**Privacy-preserving retrieval-augmented generation across isolated data silos.**

PHANTOM is a federated RAG system where multiple data silos contribute to search results without exposing raw data. Each silo adds calibrated noise to embeddings before they leave the silo boundary, and a privacy accountant enforces per-silo epsilon budgets with automatic shutoff. Includes a Next.js dashboard with a live query playground.

## Architecture

```
User Query
    |
    v
[Coordinator] -- encode query --> query_embedding
    |
    |-- broadcast query_embedding to all silos
    |
    v
[Silo 1]              [Silo 2]              [Silo N]
  InMemory VectorDB      InMemory VectorDB     InMemory VectorDB
  local top-k            local top-k           local top-k
  + Laplace/Gaussian     + Laplace/Gaussian    + Laplace/Gaussian
  + tangent projection   + tangent projection  + tangent projection
  + budget check         + budget check        + budget check
    |                      |                     |
    +---------- noised embeddings only ----------+
                           |
                           v
                   [Aggregator]
                   re-rank by cosine sim
                   deduplicate by hash
                   global top-k
                           |
                           v
                   [Results to User]
```

### Key Privacy Properties

- **Data isolation**: Raw documents and embeddings never leave a silo
- **Laplace mechanism**: Calibrated noise (Lap(sensitivity/epsilon) per dimension)
- **Gaussian mechanism**: Calibrated noise with (epsilon, delta)-DP guarantees
- **Tangent-space projection**: Noise projected onto the unit sphere tangent plane to prevent norm leakage
- **Privacy accountant**: Tracks cumulative epsilon per silo, auto-shuts down when exhausted
- **Sequential / Advanced composition**: Basic summation or Dwork-Rothblum-Vadhan (2010) for tighter budgets
- **FedAvg + DP-SGD**: Embedding model improves via gradient sharing with noise, no raw data exchange
- **Budget persistence**: SQLAlchemy async ledger survives server restarts

## Stack

| Component | Technology |
|-----------|------------|
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) / mock fallback |
| Vector Store | In-memory NumPy cosine similarity (swappable to Qdrant/Milvus) |
| Privacy | Laplace/Gaussian mechanisms, sequential/advanced composition |
| FedAvg | Weight averaging with DP-SGD gradient noise + clipping |
| Budget Ledger | SQLAlchemy 2.0 async + aiosqlite (PostgreSQL-swappable) |
| API | FastAPI with Pydantic v2, CORS enabled |
| CLI | Typer |
| Website | Next.js 16, React 19, Tailwind v4, shadcn/ui, Framer Motion |
| Logging | structlog |

## Quick Start

### Backend

```bash
cd ~/Downloads/phantom

# Install
pip install -e .

# Initialize silos with sample data
phantom init

# Run a federated query
phantom query "What are the latest advances in gene therapy?" --epsilon 1.0

# Check privacy budgets
phantom budget

# Run FedAvg training
phantom fedavg --rounds 5

# Evaluate retrieval quality
phantom evaluate --epsilon 1.0

# Generate privacy-utility tradeoff curve
phantom tradeoff --trials 3

# Start API server
phantom serve --port 8000
```

#### With Real Embeddings

```bash
pip install -e ".[ml]"
phantom query "gene therapy advances" --real --epsilon 0.5
```

### Website

```bash
cd website
npm install
npm run dev
```

Open `http://localhost:3000`. The live playground section auto-connects to the backend at `http://localhost:8000`.

To point the frontend at a different backend URL:

```bash
NEXT_PUBLIC_API_URL=http://your-host:8000 npm run dev
```

### Running Both Together

```bash
# Terminal 1 — Backend
phantom serve --port 8000

# Terminal 2 — Frontend
cd website && npm run dev
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `phantom init` | Initialize silos with sample data, verify setup |
| `phantom query TEXT` | Federated RAG query across all active silos |
| `phantom budget` | Display per-silo privacy budget consumption |
| `phantom fedavg` | Run federated averaging training rounds |
| `phantom evaluate` | Evaluate retrieval metrics at a specific epsilon |
| `phantom tradeoff` | Generate NDCG@10 vs epsilon Pareto curve |
| `phantom serve` | Start FastAPI server |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check, returns active silo IDs |
| POST | `/query` | Federated RAG query (`{query, epsilon, top_k, silo_ids}`) |
| GET | `/budget` | Per-silo privacy budget status |
| GET | `/silos` | Silo metadata and document counts |

### Example Query

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "gene therapy advances", "epsilon": 1.0, "top_k": 5}'
```

## Differential Privacy Details

### Noise Calibration

For normalized embeddings on the unit sphere, the L1 sensitivity is bounded by 2 (worst case: opposite unit vectors). The Laplace mechanism adds `Lap(0, sensitivity/epsilon)` noise per dimension. The Gaussian mechanism adds `N(0, sigma^2)` noise calibrated for (epsilon, delta)-DP.

After noise addition, a tangent-space projection removes the radial component so the noised embedding stays on the unit sphere without leaking norm information.

### Composition

- **Sequential**: `epsilon_total = sum(epsilon_i)` — simple but loose
- **Advanced** (Dwork, Rothblum, Vadhan 2010): `epsilon_total = sqrt(2 * sum(epsilon_i^2) * ln(1/delta)) + sum(epsilon_i * (e^epsilon_i - 1))` — sub-linear growth for many small queries

### Budget Policy

Each silo has a total epsilon budget. The accountant:
1. Checks if the requested epsilon fits within remaining budget
2. Records the expenditure with timestamp and query ID
3. Alerts at 70% (warning) and 90% (critical) consumption
4. Auto-refuses queries when budget is exhausted
5. Persists cumulative spend to SQLite so budgets survive restarts

## Testing

```bash
pytest -v
```

101 tests covering privacy mechanisms, accountant composition, vector store, federation protocol, FedAvg training, evaluation metrics, and database persistence.

## Papers

- McMahan et al. (2017) — "Communication-Efficient Learning of Deep Networks from Decentralized Data" (FedAvg)
- Abadi et al. (2016) — "Deep Learning with Differential Privacy" (DP-SGD)
- Dwork & Roth (2014) — "The Algorithmic Foundations of Differential Privacy"
- Dwork, Rothblum & Vadhan (2010) — "Boosting and Differential Privacy" (Advanced Composition)
- Mironov (2017) — "Renyi Differential Privacy" (RDP)

## File Structure

```
phantom/
├── cli.py              # Typer CLI
├── config.py           # Pydantic v2 settings
├── server.py           # FastAPI server with CORS
├── silo/
│   ├── data_silo.py    # DataSilo — isolated partition with vector store + accountant
│   ├── manager.py      # SiloManager — multi-silo orchestrator
│   └── sample_data.py  # 50 sample documents (5 domains x 10 docs) + eval queries
├── privacy/
│   ├── mechanisms.py   # Laplace/Gaussian noise with tangent-space projection
│   ├── accountant.py   # Privacy accountant (sequential + advanced composition)
│   └── budget.py       # Budget policy with alerting and auto-shutoff
├── federation/
│   ├── protocol.py     # Federated query broadcast + collection
│   └── aggregator.py   # Cross-silo result merging and re-ranking
├── fedavg/
│   └── trainer.py      # FedAvg training loop with DP-SGD gradient noise
├── embedding/
│   └── model.py        # sentence-transformers wrapper with mock fallback
├── evaluation/
│   ├── metrics.py      # NDCG@10, precision, recall, MRR, average precision
│   └── tradeoff.py     # Privacy-utility Pareto curve generator
├── vectorstore/
│   └── memory.py       # In-memory NumPy vector store (cosine similarity)
├── db/
│   ├── engine.py       # SQLAlchemy 2.0 async engine
│   ├── models.py       # Budget ledger + query log tables
│   └── persistence.py  # Async budget persistence + restore
tests/
├── conftest.py
├── test_mechanisms.py
├── test_accountant.py
├── test_budget.py
├── test_vectorstore.py
├── test_metrics.py
├── test_federation.py
├── test_fedavg.py
├── test_embedding.py
└── test_db.py
website/
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   ├── live-demo.tsx   # Interactive query playground
│   │   ├── hero.tsx
│   │   ├── features.tsx
│   │   ├── architecture.tsx
│   │   ├── privacy-deep-dive.tsx
│   │   ├── quickstart.tsx
│   │   └── ...
│   └── lib/
│       ├── api.ts          # Type-safe API client
│       └── utils.ts
└── package.json
```

---

*Built by Aman Singh.*
