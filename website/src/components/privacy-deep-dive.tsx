"use client";

import { motion } from "framer-motion";
import {
  ShieldOff,
  ShieldCheck,
  AlertTriangle,
  XCircle,
  CheckCircle,
  AlertCircle,
} from "lucide-react";

const withoutDP = [
  { icon: XCircle, text: "Raw embeddings transmitted in cleartext", bad: true },
  { icon: XCircle, text: "Centralized data store — single point of failure", bad: true },
  { icon: XCircle, text: "No formal privacy guarantees", bad: true },
  { icon: XCircle, text: "Membership inference attacks possible", bad: true },
  { icon: XCircle, text: "Regulatory non-compliance (GDPR, HIPAA)", bad: true },
];

const withPhantom = [
  { icon: CheckCircle, text: "Noise-calibrated embeddings with Laplace mechanism", good: true },
  { icon: CheckCircle, text: "Federated architecture — data stays in silos", good: true },
  { icon: CheckCircle, text: "\u03B5-differential privacy — mathematical guarantees", good: true },
  { icon: CheckCircle, text: "Per-silo budget accounting with auto-shutoff", good: true },
  { icon: CheckCircle, text: "R\u00E9nyi composition for tight multi-query bounds", good: true },
];

const budgetTiers = [
  {
    threshold: "0\u201370%",
    label: "Normal",
    color: "text-emerald-400",
    bg: "bg-emerald-500/10",
    border: "border-emerald-500/20",
    barColor: "bg-emerald-500",
    barWidth: "w-[70%]",
    description: "Full query capability. All silos responding normally.",
  },
  {
    threshold: "70\u201390%",
    label: "Warning",
    color: "text-amber-400",
    bg: "bg-amber-500/10",
    border: "border-amber-500/20",
    barColor: "bg-amber-500",
    barWidth: "w-[90%]",
    description: "Budget running low. Warnings emitted. Consider reducing epsilon.",
  },
  {
    threshold: "90\u2013100%",
    label: "Critical",
    color: "text-red-400",
    bg: "bg-red-500/10",
    border: "border-red-500/20",
    barColor: "bg-red-500",
    barWidth: "w-[97%]",
    description: "Near exhaustion. Silo will auto-shutoff at 100% budget spent.",
  },
];

export function PrivacyDeepDive() {
  return (
    <section id="privacy" className="relative py-32 overflow-hidden">
      <div className="absolute inset-0 bg-dots opacity-15" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="text-center mb-16"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-cyan-500/20 bg-cyan-500/5 text-xs font-medium text-cyan-300 mb-4">
            Privacy Mechanisms
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            The <span className="text-gradient-violet">Differential Privacy</span> Advantage
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            Mathematical privacy guarantees that hold regardless of auxiliary information.
          </p>
        </motion.div>

        {/* Comparison */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-16">
          {/* Without DP */}
          <motion.div
            initial={{ opacity: 0, x: -30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6, ease: "easeOut" as const }}
            className="p-6 rounded-2xl border border-red-500/20 bg-red-500/5 backdrop-blur-sm"
          >
            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 rounded-lg bg-red-500/10 flex items-center justify-center">
                <ShieldOff className="h-5 w-5 text-red-400" />
              </div>
              <h3 className="text-xl font-bold text-red-300">Without DP</h3>
            </div>
            <div className="space-y-3">
              {withoutDP.map((item, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: -10 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: i * 0.08, duration: 0.4, ease: "easeOut" as const }}
                  className="flex items-start gap-3"
                >
                  <item.icon className="h-5 w-5 text-red-400 shrink-0 mt-0.5" />
                  <span className="text-sm text-red-200/80">{item.text}</span>
                </motion.div>
              ))}
            </div>
          </motion.div>

          {/* With Phantom */}
          <motion.div
            initial={{ opacity: 0, x: 30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6, ease: "easeOut" as const }}
            className="p-6 rounded-2xl border border-emerald-500/20 bg-emerald-500/5 backdrop-blur-sm"
          >
            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 rounded-lg bg-emerald-500/10 flex items-center justify-center">
                <ShieldCheck className="h-5 w-5 text-emerald-400" />
              </div>
              <h3 className="text-xl font-bold text-emerald-300">With PHANTOM</h3>
            </div>
            <div className="space-y-3">
              {withPhantom.map((item, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, x: 10 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: i * 0.08, duration: 0.4, ease: "easeOut" as const }}
                  className="flex items-start gap-3"
                >
                  <item.icon className="h-5 w-5 text-emerald-400 shrink-0 mt-0.5" />
                  <span className="text-sm text-emerald-200/80">{item.text}</span>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>

        {/* Laplace mechanism */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="mb-16 p-6 sm:p-8 rounded-2xl border border-violet-500/20 bg-card/60 backdrop-blur-sm text-center"
        >
          <h3 className="text-lg font-semibold text-violet-300 mb-4">The Laplace Mechanism</h3>
          <div className="code-block inline-block px-6 sm:px-10 py-4 sm:py-6 text-base sm:text-lg">
            <span className="text-violet-300">M</span>
            <span className="text-muted-foreground">(</span>
            <span className="text-cyan-300">x</span>
            <span className="text-muted-foreground">) = </span>
            <span className="text-cyan-300">f</span>
            <span className="text-muted-foreground">(</span>
            <span className="text-cyan-300">x</span>
            <span className="text-muted-foreground">) + </span>
            <span className="text-violet-300">Lap</span>
            <span className="text-muted-foreground">(</span>
            <span className="text-amber-300">&Delta;f</span>
            <span className="text-muted-foreground"> / </span>
            <span className="text-emerald-300">&epsilon;</span>
            <span className="text-muted-foreground">)</span>
          </div>
          <p className="mt-4 text-sm text-muted-foreground max-w-lg mx-auto">
            Where <span className="text-amber-300 font-mono">&Delta;f</span> is the L2 sensitivity (bounded by normalization)
            and <span className="text-emerald-300 font-mono">&epsilon;</span> is the privacy budget parameter.
            Smaller &epsilon; = more noise = stronger privacy.
          </p>
        </motion.div>

        {/* Budget tiers */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
        >
          <h3 className="text-xl font-semibold text-center mb-8">
            Privacy Budget Tiers
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {budgetTiers.map((tier, i) => (
              <motion.div
                key={tier.label}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1, duration: 0.5, ease: "easeOut" as const }}
                className={`p-5 rounded-xl border ${tier.border} ${tier.bg} backdrop-blur-sm`}
              >
                <div className="flex items-center justify-between mb-3">
                  <span className={`text-sm font-bold ${tier.color}`}>{tier.label}</span>
                  <span className="text-xs font-mono text-muted-foreground">{tier.threshold}</span>
                </div>
                {/* Budget bar */}
                <div className="w-full h-2 rounded-full bg-white/5 mb-3">
                  <div className={`h-full rounded-full ${tier.barColor} ${tier.barWidth} transition-all`} />
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed">
                  {tier.description}
                </p>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  );
}
