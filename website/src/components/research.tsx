"use client";

import { motion } from "framer-motion";
import { BookOpen, ExternalLink, Users } from "lucide-react";

const papers = [
  {
    title: "Communication-Efficient Learning of Deep Networks from Decentralized Data",
    authors: "McMahan et al.",
    year: "2017",
    description:
      "Introduces the Federated Averaging (FedAvg) algorithm for training deep networks across decentralized data. The foundation of PHANTOM's federation protocol.",
    relevance: "FedAvg protocol",
    url: "https://arxiv.org/abs/1602.05629",
    color: "violet",
  },
  {
    title: "Deep Learning with Differential Privacy",
    authors: "Abadi et al.",
    year: "2016",
    description:
      "Presents DP-SGD: differentially private stochastic gradient descent for training deep learning models with formal privacy guarantees. Powers PHANTOM's private model updates.",
    relevance: "DP-SGD",
    url: "https://arxiv.org/abs/1607.00133",
    color: "indigo",
  },
  {
    title: "The Algorithmic Foundations of Differential Privacy",
    authors: "Dwork & Roth",
    year: "2014",
    description:
      "The definitive reference on differential privacy theory, mechanisms (Laplace, Gaussian), composition theorems, and privacy accounting. PHANTOM's theoretical backbone.",
    relevance: "DP foundations",
    url: "https://www.cis.upenn.edu/~aaroth/Papers/privacybook.pdf",
    color: "cyan",
  },
];

const colorMap: Record<string, { border: string; bg: string; text: string; badge: string }> = {
  violet: {
    border: "border-violet-500/20 hover:border-violet-500/30",
    bg: "bg-violet-500/5",
    text: "text-violet-400",
    badge: "bg-violet-500/10 text-violet-300 border-violet-500/20",
  },
  indigo: {
    border: "border-indigo-500/20 hover:border-indigo-500/30",
    bg: "bg-indigo-500/5",
    text: "text-indigo-400",
    badge: "bg-indigo-500/10 text-indigo-300 border-indigo-500/20",
  },
  cyan: {
    border: "border-cyan-500/20 hover:border-cyan-500/30",
    bg: "bg-cyan-500/5",
    text: "text-cyan-400",
    badge: "bg-cyan-500/10 text-cyan-300 border-cyan-500/20",
  },
};

export function Research() {
  return (
    <section className="relative py-32 overflow-hidden">
      <div className="absolute inset-0 bg-grid opacity-15" />
      <div className="relative max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="text-center mb-16"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-violet-500/20 bg-violet-500/5 text-xs font-medium text-violet-300 mb-4">
            Foundations
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            <span className="text-gradient-violet">Research</span> Papers
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            The peer-reviewed research that underpins PHANTOM&apos;s design.
          </p>
        </motion.div>

        {/* Papers */}
        <div className="grid grid-cols-1 gap-4">
          {papers.map((paper, i) => {
            const colors = colorMap[paper.color];
            return (
              <motion.a
                key={paper.title}
                href={paper.url}
                target="_blank"
                rel="noopener noreferrer"
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1, duration: 0.5, ease: "easeOut" as const }}
                className={`group block p-6 rounded-xl border ${colors.border} ${colors.bg} backdrop-blur-sm transition-all duration-300 hover:shadow-lg hover:shadow-violet-500/5`}
              >
                <div className="flex flex-col sm:flex-row sm:items-start gap-4">
                  <div className={`w-10 h-10 rounded-lg bg-white/5 flex items-center justify-center shrink-0`}>
                    <BookOpen className={`h-5 w-5 ${colors.text}`} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start gap-3 mb-2">
                      <h3 className="text-base font-semibold text-foreground group-hover:text-violet-200 transition-colors line-clamp-2">
                        {paper.title}
                      </h3>
                      <ExternalLink className="h-4 w-4 text-muted-foreground shrink-0 mt-1 group-hover:text-violet-400 transition-colors" />
                    </div>
                    <div className="flex items-center gap-3 mb-3">
                      <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
                        <Users className="h-3 w-3" />
                        {paper.authors}
                      </span>
                      <span className="text-xs text-muted-foreground">{paper.year}</span>
                      <span className={`px-2 py-0.5 rounded-md border text-[10px] font-mono ${colors.badge}`}>
                        {paper.relevance}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground leading-relaxed">
                      {paper.description}
                    </p>
                  </div>
                </div>
              </motion.a>
            );
          })}
        </div>
      </div>
    </section>
  );
}
