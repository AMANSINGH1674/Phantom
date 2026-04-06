"use client";

import { motion } from "framer-motion";
import { Shield } from "lucide-react";
import { GithubIcon } from "@/components/github-icon";

const docLinks = [
  { label: "Quick Start", href: "#quickstart" },
  { label: "Features", href: "#features" },
  { label: "Architecture", href: "#architecture" },
  { label: "How It Works", href: "#how-it-works" },
  { label: "Privacy", href: "#privacy" },
];

const researchLinks = [
  { label: "McMahan et al. 2017 (FedAvg)", href: "https://arxiv.org/abs/1602.05629" },
  { label: "Abadi et al. 2016 (DP-SGD)", href: "https://arxiv.org/abs/1607.00133" },
  { label: "Dwork & Roth 2014 (DP)", href: "https://www.cis.upenn.edu/~aaroth/Papers/privacybook.pdf" },
];

const projectLinks = [
  { label: "GitHub", href: "https://github.com/AMANSINGH1674/phantom" },
  { label: "Issues", href: "https://github.com/AMANSINGH1674/phantom/issues" },
  { label: "MIT License", href: "https://github.com/AMANSINGH1674/phantom/blob/main/LICENSE" },
];

export function Footer() {
  return (
    <footer className="relative border-t border-violet-500/10 bg-background/80 backdrop-blur-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-10"
        >
          {/* Brand */}
          <div className="sm:col-span-2 lg:col-span-1">
            <div className="flex items-center gap-2 mb-4">
              <Shield className="h-5 w-5 text-violet-400" />
              <span className="text-lg font-bold text-gradient-violet">PHANTOM</span>
            </div>
            <p className="text-sm text-muted-foreground leading-relaxed mb-4">
              Federated RAG with Differential Privacy. Privacy-preserving search across isolated data silos.
            </p>
            <a
              href="https://github.com/AMANSINGH1674/phantom"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-violet-300 transition-colors"
            >
              <GithubIcon className="h-4 w-4" />
              AMANSINGH1674/phantom
            </a>
          </div>

          {/* Documentation */}
          <div>
            <h4 className="text-sm font-semibold text-foreground mb-4">Documentation</h4>
            <ul className="space-y-2.5">
              {docLinks.map((link) => (
                <li key={link.label}>
                  <a
                    href={link.href}
                    className="text-sm text-muted-foreground hover:text-violet-300 transition-colors"
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Research */}
          <div>
            <h4 className="text-sm font-semibold text-foreground mb-4">Research</h4>
            <ul className="space-y-2.5">
              {researchLinks.map((link) => (
                <li key={link.label}>
                  <a
                    href={link.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sm text-muted-foreground hover:text-violet-300 transition-colors"
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>

          {/* Project */}
          <div>
            <h4 className="text-sm font-semibold text-foreground mb-4">Project</h4>
            <ul className="space-y-2.5">
              {projectLinks.map((link) => (
                <li key={link.label}>
                  <a
                    href={link.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sm text-muted-foreground hover:text-violet-300 transition-colors"
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </motion.div>

        {/* Bottom bar */}
        <div className="mt-12 pt-8 border-t border-violet-500/10">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <p className="text-xs text-muted-foreground">
              Built by{" "}
              <a
                href="https://github.com/AMANSINGH1674"
                target="_blank"
                rel="noopener noreferrer"
                className="text-violet-400 hover:text-violet-300 transition-colors"
              >
                Aman Singh
              </a>
            </p>
            <p className="text-xs text-muted-foreground">
              MIT License &middot; v0.1.0 &middot; Research Preview
            </p>
          </div>
        </div>
      </div>
    </footer>
  );
}
