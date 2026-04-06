"use client";

import { motion } from "framer-motion";
import {
  Network,
  ShieldCheck,
  Gauge,
  Brain,
  Sigma,
  BarChart3,
  Layers,
  Terminal,
} from "lucide-react";

const features = [
  {
    icon: Network,
    title: "Federated Architecture",
    description:
      "Search across isolated data silos without data centralization. Each silo retains full ownership of its documents.",
    accent: "violet",
  },
  {
    icon: ShieldCheck,
    title: "Differential Privacy",
    description:
      "Calibrated Laplace and Gaussian noise on all transmitted embeddings. Mathematically guaranteed privacy bounds.",
    accent: "indigo",
  },
  {
    icon: Gauge,
    title: "Budget Accounting",
    description:
      "Per-silo epsilon tracking with auto-shutoff at exhaustion. Warnings at 70% and 90% thresholds.",
    accent: "cyan",
  },
  {
    icon: Brain,
    title: "FedAvg + DP-SGD",
    description:
      "Improve embedding models collaboratively via Federated Averaging without sharing raw gradients.",
    accent: "violet",
  },
  {
    icon: Sigma,
    title: "R\u00E9nyi Composition",
    description:
      "Tighter privacy bounds across multiple queries via R\u00E9nyi Differential Privacy composition.",
    accent: "indigo",
  },
  {
    icon: BarChart3,
    title: "Built-in Evaluation",
    description:
      "NDCG@10, Precision@10, Recall@10, and MRR out of the box. Measure quality at every epsilon.",
    accent: "cyan",
  },
  {
    icon: Layers,
    title: "Five Data Domains",
    description:
      "Medical, Legal, Financial, Engineering, and HR sample datasets with 50 documents ready to query.",
    accent: "violet",
  },
  {
    icon: Terminal,
    title: "REST API + CLI",
    description:
      "Full FastAPI server and Typer CLI for every operation. Seven commands covering init through serve.",
    accent: "indigo",
  },
];

const accentMap: Record<string, { border: string; bg: string; text: string; shadow: string }> = {
  violet: {
    border: "border-violet-500/20 group-hover:border-violet-500/40",
    bg: "bg-violet-500/10",
    text: "text-violet-400",
    shadow: "group-hover:shadow-violet-500/5",
  },
  indigo: {
    border: "border-indigo-500/20 group-hover:border-indigo-500/40",
    bg: "bg-indigo-500/10",
    text: "text-indigo-400",
    shadow: "group-hover:shadow-indigo-500/5",
  },
  cyan: {
    border: "border-cyan-500/20 group-hover:border-cyan-500/40",
    bg: "bg-cyan-500/10",
    text: "text-cyan-400",
    shadow: "group-hover:shadow-cyan-500/5",
  },
};

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.08,
    },
  },
};

const cardVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.5, ease: "easeOut" as const },
  },
};

export function Features() {
  return (
    <section id="features" className="relative py-32 overflow-hidden">
      <div className="absolute inset-0 bg-dots opacity-20" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="text-center mb-16"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-violet-500/20 bg-violet-500/5 text-xs font-medium text-violet-300 mb-4">
            Core Capabilities
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            <span className="text-gradient-violet">Privacy-First</span> by Design
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            Every component engineered for mathematical privacy guarantees without sacrificing search quality.
          </p>
        </motion.div>

        {/* Grid */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, margin: "-50px" }}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4"
        >
          {features.map((feature) => {
            const accent = accentMap[feature.accent];
            return (
              <motion.div
                key={feature.title}
                variants={cardVariants}
                className={`group relative p-6 rounded-xl border ${accent.border} bg-card/50 backdrop-blur-sm hover:bg-card/80 transition-all duration-300 shadow-lg shadow-transparent ${accent.shadow}`}
              >
                <div
                  className={`inline-flex items-center justify-center w-10 h-10 rounded-lg ${accent.bg} mb-4`}
                >
                  <feature.icon className={`h-5 w-5 ${accent.text}`} />
                </div>
                <h3 className="text-base font-semibold text-foreground mb-2">
                  {feature.title}
                </h3>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {feature.description}
                </p>
              </motion.div>
            );
          })}
        </motion.div>
      </div>
    </section>
  );
}
