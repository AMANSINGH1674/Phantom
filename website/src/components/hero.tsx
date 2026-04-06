"use client";

import { motion } from "framer-motion";
import { Shield, Lock, Database, ArrowRight } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { GithubIcon } from "@/components/github-icon";

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.15,
      delayChildren: 0.3,
    },
  },
};

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.7, ease: "easeOut" as const },
  },
};

const stats = [
  { icon: Database, label: "5 Data Silos", sublabel: "Medical, Legal, Financial, Engineering, HR" },
  { icon: Shield, label: "\u03B5-DP Guaranteed", sublabel: "Laplace & Gaussian mechanisms" },
  { icon: Lock, label: "Zero Data Leaks", sublabel: "Raw data never transmitted" },
];

export function Hero() {
  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden pt-16">
      {/* Animated background */}
      <div className="absolute inset-0 bg-grid opacity-40" />
      <div className="absolute inset-0 bg-gradient-to-b from-violet-950/20 via-background to-background" />

      {/* Orbiting rings */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] md:w-[800px] md:h-[800px]">
        <div className="absolute inset-0 rounded-full border border-violet-500/10 animate-orbit" />
        <div className="absolute inset-8 rounded-full border border-indigo-500/8 animate-orbit-reverse" />
        <div className="absolute inset-16 rounded-full border border-cyan-500/6 animate-orbit" style={{ animationDuration: "30s" }} />
        {/* Orbiting dots */}
        <motion.div
          className="absolute top-0 left-1/2 -translate-x-1/2 w-2 h-2 rounded-full bg-violet-400 shadow-lg shadow-violet-400/50"
          animate={{ rotate: 360 }}
          transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
          style={{ transformOrigin: "0 300px" }}
        />
        <motion.div
          className="absolute top-0 left-1/2 -translate-x-1/2 w-1.5 h-1.5 rounded-full bg-cyan-400 shadow-lg shadow-cyan-400/50"
          animate={{ rotate: -360 }}
          transition={{ duration: 25, repeat: Infinity, ease: "linear" }}
          style={{ transformOrigin: "0 250px" }}
        />
      </div>

      {/* Floating shield */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2">
        <motion.div
          animate={{ y: [-8, 8, -8] }}
          transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
          className="w-32 h-32 md:w-40 md:h-40 rounded-full bg-violet-500/5 border border-violet-500/10 flex items-center justify-center backdrop-blur-sm"
        >
          <Shield className="w-12 h-12 md:w-16 md:h-16 text-violet-400/30" />
        </motion.div>
      </div>

      {/* Content */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="relative z-10 max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center"
      >
        {/* Badge */}
        <motion.div variants={itemVariants} className="mb-8">
          <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-violet-500/20 bg-violet-500/5 text-sm text-violet-300 backdrop-blur-sm">
            <span className="w-1.5 h-1.5 rounded-full bg-violet-400 animate-pulse-glow" />
            v0.1.0 — Research Preview
          </span>
        </motion.div>

        {/* Title */}
        <motion.h1
          variants={itemVariants}
          className="text-6xl sm:text-7xl md:text-8xl lg:text-9xl font-bold tracking-tight mb-6"
        >
          <span className="text-gradient-violet">PHANTOM</span>
        </motion.h1>

        {/* Subtitle */}
        <motion.p
          variants={itemVariants}
          className="text-xl sm:text-2xl md:text-3xl font-medium text-violet-200/90 mb-6"
        >
          Federated RAG with Differential Privacy
        </motion.p>

        {/* Description */}
        <motion.p
          variants={itemVariants}
          className="max-w-2xl mx-auto text-base sm:text-lg text-muted-foreground mb-10 leading-relaxed"
        >
          Privacy-preserving search across isolated data silos without exposing raw documents.
          Only noise-calibrated embeddings leave each silo. Raw data never transmitted.
        </motion.p>

        {/* CTA */}
        <motion.div
          variants={itemVariants}
          className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-16"
        >
          <a
            href="#quickstart"
            className={cn(
              buttonVariants({ size: "lg" }),
              "bg-violet-600 hover:bg-violet-500 text-white gap-2 h-12 px-8 text-base"
            )}
          >
            Get Started
            <ArrowRight className="size-4" />
          </a>
          <a
            href="https://github.com/AMANSINGH1674/phantom"
            target="_blank"
            rel="noopener noreferrer"
            className={cn(
              buttonVariants({ variant: "outline", size: "lg" }),
              "border-violet-500/20 hover:border-violet-500/40 hover:bg-violet-500/5 gap-2 h-12 px-8 text-base"
            )}
          >
            <GithubIcon className="size-4" />
            View on GitHub
          </a>
        </motion.div>

        {/* Stats row */}
        <motion.div
          variants={itemVariants}
          className="grid grid-cols-1 sm:grid-cols-3 gap-4 sm:gap-6 max-w-3xl mx-auto"
        >
          {stats.map((stat, i) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 1.0 + i * 0.15, duration: 0.5, ease: "easeOut" as const }}
              className="group flex flex-col items-center gap-2 p-4 rounded-xl border border-violet-500/10 bg-violet-500/5 backdrop-blur-sm hover:border-violet-500/20 transition-all"
            >
              <stat.icon className="h-5 w-5 text-violet-400 group-hover:text-violet-300 transition-colors" />
              <span className="text-sm font-semibold text-foreground">{stat.label}</span>
              <span className="text-xs text-muted-foreground">{stat.sublabel}</span>
            </motion.div>
          ))}
        </motion.div>
      </motion.div>

      {/* Bottom gradient fade */}
      <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-background to-transparent" />
    </section>
  );
}
