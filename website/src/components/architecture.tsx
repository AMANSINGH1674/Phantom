"use client";

import { motion } from "framer-motion";
import {
  Terminal,
  Globe,
  Network,
  ShieldCheck,
  Database,
  ArrowDown,
  Cpu,
} from "lucide-react";

const layers = [
  {
    icon: Terminal,
    label: "CLI Layer",
    description: "Typer CLI — 7 commands: init, query, budget, fedavg, evaluate, tradeoff, serve",
    color: "violet",
    tech: ["Typer", "Rich"],
  },
  {
    icon: Globe,
    label: "REST API",
    description: "FastAPI async server — /health, /query, /budget, /silos endpoints",
    color: "violet",
    tech: ["FastAPI", "Pydantic v2", "Uvicorn"],
  },
  {
    icon: Network,
    label: "Federation Protocol",
    description: "FedAvg orchestration with DP-SGD. Broadcast, collect, aggregate cycle.",
    color: "indigo",
    tech: ["NumPy", "PyTorch"],
  },
  {
    icon: ShieldCheck,
    label: "Privacy Layer",
    description: "Laplace/Gaussian noise injection, epsilon accounting, R\u00E9nyi composition",
    color: "cyan",
    tech: ["Custom DP Engine", "structlog"],
  },
  {
    icon: Database,
    label: "Data Silos",
    description: "5 isolated silos with local embeddings (all-MiniLM-L6-v2, 384 dims)",
    color: "cyan",
    tech: ["sentence-transformers", "SQLAlchemy 2.0"],
  },
];

const colorMap: Record<string, { border: string; bg: string; text: string; iconBg: string }> = {
  violet: {
    border: "border-violet-500/20",
    bg: "bg-violet-500/5",
    text: "text-violet-400",
    iconBg: "bg-violet-500/10",
  },
  indigo: {
    border: "border-indigo-500/20",
    bg: "bg-indigo-500/5",
    text: "text-indigo-400",
    iconBg: "bg-indigo-500/10",
  },
  cyan: {
    border: "border-cyan-500/20",
    bg: "bg-cyan-500/5",
    text: "text-cyan-400",
    iconBg: "bg-cyan-500/10",
  },
};

const techStack = [
  { category: "Runtime", items: ["Python 3.11+", "asyncio"] },
  { category: "API", items: ["FastAPI", "Pydantic v2", "Uvicorn"] },
  { category: "CLI", items: ["Typer", "Rich"] },
  { category: "ML", items: ["sentence-transformers", "PyTorch", "NumPy"] },
  { category: "Data", items: ["SQLAlchemy 2.0", "async sessions"] },
  { category: "Privacy", items: ["Laplace", "Gaussian", "R\u00E9nyi DP"] },
  { category: "Logging", items: ["structlog", "JSON output"] },
];

export function Architecture() {
  return (
    <section id="architecture" className="relative py-32 overflow-hidden">
      <div className="absolute inset-0 bg-grid opacity-20" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="text-center mb-16"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-indigo-500/20 bg-indigo-500/5 text-xs font-medium text-indigo-300 mb-4">
            System Design
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            Layered <span className="text-gradient-violet">Architecture</span>
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            Clean separation of concerns. Privacy enforced at the protocol level, not the application level.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Layer stack */}
          <div className="lg:col-span-2">
            <div className="space-y-3">
              {layers.map((layer, i) => {
                const colors = colorMap[layer.color];
                return (
                  <div key={layer.label}>
                    <motion.div
                      initial={{ opacity: 0, x: -20 }}
                      whileInView={{ opacity: 1, x: 0 }}
                      viewport={{ once: true }}
                      transition={{ delay: i * 0.1, duration: 0.5, ease: "easeOut" as const }}
                      className={`p-5 rounded-xl border ${colors.border} ${colors.bg} backdrop-blur-sm`}
                    >
                      <div className="flex items-start gap-4">
                        <div className={`w-10 h-10 rounded-lg ${colors.iconBg} flex items-center justify-center shrink-0`}>
                          <layer.icon className={`h-5 w-5 ${colors.text}`} />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-3 mb-1">
                            <h3 className="text-base font-semibold text-foreground">
                              {layer.label}
                            </h3>
                            <div className="flex gap-1.5 flex-wrap">
                              {layer.tech.map((t) => (
                                <span
                                  key={t}
                                  className="px-2 py-0.5 rounded-md bg-white/5 text-[10px] font-mono text-muted-foreground"
                                >
                                  {t}
                                </span>
                              ))}
                            </div>
                          </div>
                          <p className="text-sm text-muted-foreground">{layer.description}</p>
                        </div>
                      </div>
                    </motion.div>
                    {/* Arrow between layers */}
                    {i < layers.length - 1 && (
                      <div className="flex justify-center py-1">
                        <ArrowDown className="h-4 w-4 text-violet-500/30" />
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Tech stack sidebar */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6, delay: 0.3, ease: "easeOut" as const }}
            className="p-6 rounded-2xl border border-violet-500/15 bg-card/40 backdrop-blur-sm h-fit"
          >
            <div className="flex items-center gap-2 mb-6">
              <Cpu className="h-5 w-5 text-violet-400" />
              <h3 className="text-lg font-semibold">Tech Stack</h3>
            </div>
            <div className="space-y-5">
              {techStack.map((group) => (
                <div key={group.category}>
                  <span className="text-xs font-mono uppercase tracking-wider text-violet-400/70 mb-2 block">
                    {group.category}
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {group.items.map((item) => (
                      <span
                        key={item}
                        className="px-2.5 py-1 rounded-lg border border-violet-500/10 bg-violet-500/5 text-xs text-muted-foreground"
                      >
                        {item}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        </div>

        {/* Data flow */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="mt-12 p-6 rounded-2xl border border-violet-500/10 bg-card/30 backdrop-blur-sm"
        >
          <h3 className="text-base font-semibold mb-4 text-center">Data Flow</h3>
          <div className="flex flex-wrap items-center justify-center gap-2 text-sm">
            {[
              { label: "User Query", color: "text-violet-300" },
              { label: "Encode", color: "text-violet-400" },
              { label: "Broadcast", color: "text-indigo-300" },
              { label: "Local Search", color: "text-indigo-400" },
              { label: "+ Noise", color: "text-cyan-300" },
              { label: "Budget Check", color: "text-cyan-400" },
              { label: "Aggregate", color: "text-indigo-300" },
              { label: "Re-rank", color: "text-violet-300" },
              { label: "Results", color: "text-violet-400" },
            ].map((step, i, arr) => (
              <span key={step.label} className="flex items-center gap-2">
                <span className={`font-mono font-medium ${step.color}`}>{step.label}</span>
                {i < arr.length - 1 && (
                  <span className="text-violet-500/30">&rarr;</span>
                )}
              </span>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  );
}
