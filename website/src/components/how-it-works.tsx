"use client";

import { motion } from "framer-motion";
import {
  Search,
  Radio,
  FileSearch,
  ShieldAlert,
  Wallet,
  GitMerge,
  CheckCircle,
} from "lucide-react";

const steps = [
  {
    num: "01",
    icon: Search,
    title: "User Query",
    description: "Natural language query encoded into a 384-dim embedding via all-MiniLM-L6-v2",
    color: "violet",
  },
  {
    num: "02",
    icon: Radio,
    title: "Broadcast to Silos",
    description: "Embedding vector sent to all federated data silos simultaneously",
    color: "violet",
  },
  {
    num: "03",
    icon: FileSearch,
    title: "Local Top-k Search",
    description: "Each silo performs local cosine similarity search on its private documents",
    color: "indigo",
  },
  {
    num: "04",
    icon: ShieldAlert,
    title: "Add Calibrated Noise",
    description: "Laplace noise added to result embeddings before transmission. Sensitivity bounded by L2 normalization.",
    color: "cyan",
  },
  {
    num: "05",
    icon: Wallet,
    title: "Debit Privacy Budget",
    description: "Epsilon cost deducted per-silo. Auto-shutoff at 100% with warnings at 70% and 90%.",
    color: "cyan",
  },
  {
    num: "06",
    icon: GitMerge,
    title: "Aggregator Re-ranks",
    description: "Central aggregator merges results and re-ranks by cosine similarity to original query",
    color: "indigo",
  },
  {
    num: "07",
    icon: CheckCircle,
    title: "Global Top-k Returned",
    description: "Final ranked results delivered to user. No raw document data ever left the silos.",
    color: "violet",
  },
];

const colorMap: Record<string, { bg: string; text: string; border: string; line: string }> = {
  violet: {
    bg: "bg-violet-500/10",
    text: "text-violet-400",
    border: "border-violet-500/30",
    line: "from-violet-500",
  },
  indigo: {
    bg: "bg-indigo-500/10",
    text: "text-indigo-400",
    border: "border-indigo-500/30",
    line: "from-indigo-500",
  },
  cyan: {
    bg: "bg-cyan-500/10",
    text: "text-cyan-400",
    border: "border-cyan-500/30",
    line: "from-cyan-500",
  },
};

export function HowItWorks() {
  return (
    <section id="how-it-works" className="relative py-32 overflow-hidden">
      <div className="absolute inset-0 bg-grid opacity-20" />
      <div className="relative max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="text-center mb-16"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-indigo-500/20 bg-indigo-500/5 text-xs font-medium text-indigo-300 mb-4">
            Query Pipeline
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            How <span className="text-gradient-violet">PHANTOM</span> Works
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            Seven steps from query to result. Privacy enforced at every stage.
          </p>
        </motion.div>

        {/* Steps timeline */}
        <div className="relative">
          {/* Vertical line */}
          <div className="absolute left-6 md:left-1/2 top-0 bottom-0 w-px bg-gradient-to-b from-violet-500/30 via-indigo-500/20 to-cyan-500/10 hidden sm:block" />

          <div className="space-y-8 sm:space-y-12">
            {steps.map((step, i) => {
              const colors = colorMap[step.color];
              const isEven = i % 2 === 0;

              return (
                <motion.div
                  key={step.num}
                  initial={{ opacity: 0, x: isEven ? -30 : 30 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true, margin: "-50px" }}
                  transition={{ duration: 0.5, delay: i * 0.05, ease: "easeOut" as const }}
                  className={`relative flex flex-col sm:flex-row items-start gap-4 sm:gap-8 ${
                    isEven ? "sm:flex-row" : "sm:flex-row-reverse"
                  }`}
                >
                  {/* Content card */}
                  <div className={`flex-1 ${isEven ? "sm:text-right" : "sm:text-left"}`}>
                    <div
                      className={`inline-block p-5 rounded-xl border ${colors.border} bg-card/60 backdrop-blur-sm max-w-md ${
                        isEven ? "sm:ml-auto" : "sm:mr-auto"
                      }`}
                    >
                      <div className={`flex items-center gap-3 mb-2 ${isEven ? "sm:flex-row-reverse" : ""}`}>
                        <div className={`w-8 h-8 rounded-lg ${colors.bg} flex items-center justify-center`}>
                          <step.icon className={`h-4 w-4 ${colors.text}`} />
                        </div>
                        <span className={`text-xs font-mono font-bold ${colors.text}`}>
                          STEP {step.num}
                        </span>
                      </div>
                      <h3 className="text-lg font-semibold text-foreground mb-1">
                        {step.title}
                      </h3>
                      <p className="text-sm text-muted-foreground leading-relaxed">
                        {step.description}
                      </p>
                    </div>
                  </div>

                  {/* Center dot */}
                  <div className="hidden sm:flex absolute left-1/2 -translate-x-1/2 w-3 h-3 rounded-full bg-violet-400/50 border-2 border-background z-10 top-6" />

                  {/* Spacer for other side */}
                  <div className="flex-1 hidden sm:block" />
                </motion.div>
              );
            })}
          </div>
        </div>

        {/* Callout */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="mt-16 text-center"
        >
          <div className="inline-flex items-center gap-3 px-6 py-4 rounded-2xl border border-cyan-500/20 bg-cyan-500/5 backdrop-blur-sm glow-violet">
            <ShieldAlert className="h-6 w-6 text-cyan-400 shrink-0" />
            <span className="text-lg sm:text-xl font-bold text-cyan-300">
              RAW DATA NEVER LEAVES THE SILO
            </span>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
