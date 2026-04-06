"use client";

import { useState, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Search,
  Shield,
  Activity,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Loader2,
  Database,
  Zap,
} from "lucide-react";
import {
  checkHealth,
  queryPhantom,
  fetchBudgets,
  type QueryResponse,
  type BudgetStatus,
} from "@/lib/api";

function StatusDot({ connected }: { connected: boolean | null }) {
  if (connected === null) {
    return <span className="relative flex h-2.5 w-2.5"><Loader2 className="h-2.5 w-2.5 animate-spin text-muted-foreground" /></span>;
  }
  return (
    <span className="relative flex h-2.5 w-2.5">
      <span
        className={`absolute inline-flex h-full w-full rounded-full opacity-75 ${
          connected ? "animate-ping bg-emerald-400" : "bg-red-400"
        }`}
      />
      <span
        className={`relative inline-flex h-2.5 w-2.5 rounded-full ${
          connected ? "bg-emerald-500" : "bg-red-500"
        }`}
      />
    </span>
  );
}

function BudgetBar({ budget }: { budget: BudgetStatus }) {
  const pct = budget.total_budget > 0
    ? ((budget.consumed / budget.total_budget) * 100)
    : 0;
  const color =
    pct >= 90 ? "bg-red-500" : pct >= 70 ? "bg-amber-500" : "bg-violet-500";

  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between text-xs">
        <span className="font-mono text-muted-foreground">{budget.silo_id}</span>
        <span className="text-muted-foreground">
          {budget.queries_served} queries · ε {budget.consumed.toFixed(2)} / {budget.total_budget}
        </span>
      </div>
      <div className="h-1.5 w-full rounded-full bg-muted/50 overflow-hidden">
        <motion.div
          className={`h-full rounded-full ${color}`}
          initial={{ width: 0 }}
          animate={{ width: `${Math.min(pct, 100)}%` }}
          transition={{ duration: 0.5, ease: "easeOut" }}
        />
      </div>
    </div>
  );
}

export function LiveDemo() {
  const [connected, setConnected] = useState<boolean | null>(null);
  const [queryText, setQueryText] = useState("");
  const [epsilon, setEpsilon] = useState(1.0);
  const [topK, setTopK] = useState(5);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [budgets, setBudgets] = useState<BudgetStatus[]>([]);
  const [error, setError] = useState<string | null>(null);

  const refreshBudgets = useCallback(async () => {
    try {
      const b = await fetchBudgets();
      setBudgets(b);
    } catch {
      // silent — budgets are supplementary
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    async function check() {
      const ok = await checkHealth();
      if (!cancelled) {
        setConnected(ok);
        if (ok) refreshBudgets();
      }
    }
    check();
    const interval = setInterval(check, 10_000);
    return () => { cancelled = true; clearInterval(interval); };
  }, [refreshBudgets]);

  async function handleQuery(e: React.FormEvent) {
    e.preventDefault();
    if (!queryText.trim() || !connected) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const res = await queryPhantom(queryText.trim(), epsilon, topK);
      setResult(res);
      await refreshBudgets();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Query failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section id="demo" className="relative py-24 sm:py-32">
      <div className="absolute inset-0 bg-dots opacity-30" />
      <div className="relative mx-auto max-w-6xl px-6">
        {/* Header */}
        <motion.div
          className="text-center mb-12"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
        >
          <div className="inline-flex items-center gap-2 rounded-full border border-violet-500/20 bg-violet-500/10 px-4 py-1.5 text-sm text-violet-300 mb-6">
            <Zap className="h-3.5 w-3.5" />
            Live Playground
          </div>
          <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">
            Try <span className="text-gradient-violet">PHANTOM</span> Live
          </h2>
          <p className="mt-4 text-muted-foreground max-w-2xl mx-auto">
            Query the federated system in real-time. Watch privacy budgets decrease
            as differential privacy protects each silo.
          </p>
        </motion.div>

        <div className="grid gap-6 lg:grid-cols-[1fr_340px]">
          {/* Left: Query Panel */}
          <motion.div
            className="space-y-5"
            initial={{ opacity: 0, x: -20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            {/* Connection status */}
            <div className="flex items-center gap-2 text-sm">
              <StatusDot connected={connected} />
              <span className={connected ? "text-emerald-400" : connected === false ? "text-red-400" : "text-muted-foreground"}>
                {connected === null ? "Connecting..." : connected ? "Backend connected" : "Backend offline"}
              </span>
              {connected === false && (
                <span className="text-xs text-muted-foreground ml-2">
                  Run: uvicorn phantom.server:app --port 8000
                </span>
              )}
            </div>

            {/* Query form */}
            <form onSubmit={handleQuery} className="space-y-4">
              <div className="relative">
                <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <input
                  type="text"
                  value={queryText}
                  onChange={(e) => setQueryText(e.target.value)}
                  placeholder="Search across federated silos..."
                  className="w-full rounded-xl border border-violet-500/20 bg-card/60 py-3 pl-10 pr-4 text-sm placeholder:text-muted-foreground/60 focus:border-violet-500/40 focus:outline-none focus:ring-1 focus:ring-violet-500/30 transition-colors"
                  disabled={!connected}
                />
              </div>

              {/* Controls */}
              <div className="flex flex-wrap items-end gap-4">
                <div className="flex-1 min-w-[180px] space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <label className="text-muted-foreground flex items-center gap-1.5">
                      <Shield className="h-3 w-3" /> Privacy Budget (ε)
                    </label>
                    <span className="font-mono text-violet-400">{epsilon.toFixed(1)}</span>
                  </div>
                  <input
                    type="range"
                    min="0.1"
                    max="5.0"
                    step="0.1"
                    value={epsilon}
                    onChange={(e) => setEpsilon(parseFloat(e.target.value))}
                    className="w-full accent-violet-500 h-1.5"
                    disabled={!connected}
                  />
                  <div className="flex justify-between text-[10px] text-muted-foreground/60">
                    <span>More Private</span>
                    <span>More Accurate</span>
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="text-xs text-muted-foreground">Top K</label>
                  <select
                    value={topK}
                    onChange={(e) => setTopK(parseInt(e.target.value))}
                    className="rounded-lg border border-violet-500/20 bg-card/60 px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-violet-500/30"
                    disabled={!connected}
                  >
                    {[3, 5, 10, 15, 20].map((k) => (
                      <option key={k} value={k}>{k}</option>
                    ))}
                  </select>
                </div>

                <button
                  type="submit"
                  disabled={!connected || loading || !queryText.trim()}
                  className="rounded-xl bg-violet-600 px-6 py-2.5 text-sm font-medium text-white transition-all hover:bg-violet-500 disabled:opacity-40 disabled:cursor-not-allowed glow-violet"
                >
                  {loading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    "Query"
                  )}
                </button>
              </div>
            </form>

            {/* Error */}
            <AnimatePresence>
              {error && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  exit={{ opacity: 0, height: 0 }}
                  className="flex items-center gap-2 rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-300"
                >
                  <XCircle className="h-4 w-4 shrink-0" />
                  {error}
                </motion.div>
              )}
            </AnimatePresence>

            {/* Results */}
            <AnimatePresence mode="wait">
              {result && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  className="space-y-3"
                >
                  {/* Result meta */}
                  <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                    <span className="inline-flex items-center gap-1">
                      <CheckCircle2 className="h-3 w-3 text-emerald-400" />
                      {result.results.length} results
                    </span>
                    <span>{result.silos_queried} silos queried</span>
                    <span>ε = {result.epsilon_per_silo} per silo</span>
                    {result.silos_exhausted > 0 && (
                      <span className="inline-flex items-center gap-1 text-amber-400">
                        <AlertTriangle className="h-3 w-3" />
                        {result.silos_exhausted} exhausted
                      </span>
                    )}
                    <span className="font-mono text-violet-400/60 text-[10px]">{result.query_id}</span>
                  </div>

                  {/* Result cards */}
                  <div className="space-y-2">
                    {result.results.map((r, i) => (
                      <motion.div
                        key={`${r.doc_id}-${i}`}
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: i * 0.05 }}
                        className="group rounded-lg border border-violet-500/10 bg-card/60 p-4 hover:border-violet-500/25 transition-colors"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div className="min-w-0 flex-1">
                            <p className="text-sm leading-relaxed text-foreground/90">
                              {r.content || <span className="italic text-muted-foreground">Content withheld (privacy protected)</span>}
                            </p>
                          </div>
                          <div className="shrink-0 text-right space-y-1">
                            <div className="text-xs font-mono text-violet-400">
                              #{r.rank}
                            </div>
                            <div className="text-[10px] text-muted-foreground">
                              {r.score.toFixed(4)}
                            </div>
                          </div>
                        </div>
                        <div className="mt-2 flex items-center gap-3 text-[10px] text-muted-foreground/70">
                          <span className="font-mono">{r.silo_id}</span>
                          <span className="font-mono">{r.doc_id}</span>
                        </div>
                      </motion.div>
                    ))}
                  </div>

                  {result.results.length === 0 && (
                    <div className="text-center py-8 text-muted-foreground text-sm">
                      No results — all silo budgets may be exhausted.
                    </div>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>

          {/* Right: Budget Panel */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="space-y-4"
          >
            <div className="rounded-xl border border-violet-500/10 bg-card/60 p-5 space-y-5 sticky top-24">
              <div className="flex items-center gap-2 text-sm font-medium">
                <Activity className="h-4 w-4 text-violet-400" />
                Privacy Budget Status
              </div>

              {budgets.length === 0 ? (
                <div className="text-center py-6 text-xs text-muted-foreground">
                  {connected ? (
                    <div className="flex flex-col items-center gap-2">
                      <Database className="h-5 w-5 text-muted-foreground/50" />
                      No budget data yet
                    </div>
                  ) : (
                    "Connect to view budgets"
                  )}
                </div>
              ) : (
                <div className="space-y-4">
                  {budgets.map((b) => (
                    <BudgetBar key={b.silo_id} budget={b} />
                  ))}
                </div>
              )}

              {/* Epsilon explainer */}
              <div className="border-t border-violet-500/10 pt-4 space-y-2">
                <h4 className="text-xs font-medium text-muted-foreground flex items-center gap-1.5">
                  <Shield className="h-3 w-3" />
                  What is Epsilon?
                </h4>
                <p className="text-[11px] leading-relaxed text-muted-foreground/70">
                  Epsilon (ε) measures privacy loss. Lower ε = stronger privacy but noisier
                  results. Each query spends ε from the silo&apos;s budget. When the budget
                  hits zero, the silo stops responding.
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
