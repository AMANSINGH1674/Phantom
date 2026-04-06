"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Copy, Check, Terminal, Code, Globe, Download } from "lucide-react";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";

const tabs = [
  {
    id: "install",
    label: "Install",
    icon: Download,
    code: `git clone https://github.com/AMANSINGH1674/phantom.git
cd phantom
pip install -e ".[dev]"
phantom init`,
  },
  {
    id: "cli",
    label: "CLI Usage",
    icon: Terminal,
    code: `# Search across all silos with differential privacy
phantom query "gene therapy clinical trials" --epsilon 1.0 --top-k 5

# Check privacy budget status
phantom budget

# Plot privacy-utility tradeoff curve
phantom tradeoff

# Run full evaluation suite
phantom evaluate --epsilon 1.0`,
  },
  {
    id: "api",
    label: "Python API",
    icon: Code,
    code: `from phantom import PhantomFederation

# Initialize federation with 5 default silos
fed = PhantomFederation()
fed.init()

# Query with ε-differential privacy
results = fed.query(
    "AI regulation compliance",
    epsilon=1.0,
    top_k=5
)

# Check remaining budget
budget = fed.budget()
print(budget)`,
  },
  {
    id: "rest",
    label: "REST API",
    icon: Globe,
    code: `# Start the FastAPI server
phantom serve

# Query via REST
curl -X POST http://localhost:8000/query \\
  -H "Content-Type: application/json" \\
  -d '{"query": "AI regulation compliance", "epsilon": 1.0}'

# Check budget
curl http://localhost:8000/budget

# List silos
curl http://localhost:8000/silos`,
  },
];

function CodeBlock({ code, id }: { code: string; id: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard API unavailable (insecure context or denied permission)
    }
  };

  return (
    <div className="relative group">
      <button
        onClick={handleCopy}
        className="absolute top-3 right-3 p-2 rounded-lg bg-white/5 border border-white/10 text-muted-foreground hover:text-foreground hover:bg-white/10 transition-all opacity-0 group-hover:opacity-100 z-10"
        aria-label="Copy code"
      >
        {copied ? (
          <Check className="h-4 w-4 text-emerald-400" />
        ) : (
          <Copy className="h-4 w-4" />
        )}
      </button>
      <div className="code-block p-4 sm:p-6 overflow-x-auto">
        <pre className="text-sm leading-7">
          <code>
            {code.split("\n").map((line, i) => (
              <span key={`${id}-${i}`} className="block">
                {line.startsWith("#") ? (
                  <span className="text-violet-400/60">{line}</span>
                ) : line.startsWith("curl") || line.startsWith("phantom") || line.startsWith("git") || line.startsWith("cd") || line.startsWith("pip") ? (
                  <>
                    <span className="text-cyan-300">{line.split(" ")[0]}</span>
                    <span className="text-muted-foreground">{" " + line.split(" ").slice(1).join(" ")}</span>
                  </>
                ) : line.startsWith("from") || line.startsWith("import") ? (
                  <>
                    <span className="text-violet-400">{line.split(" ")[0]}</span>
                    <span className="text-cyan-300">{" " + line.split(" ").slice(1, -1).join(" ") + " "}</span>
                    <span className="text-violet-400">{line.split(" ").at(-1)}</span>
                  </>
                ) : line.includes("=") && !line.trimStart().startsWith("-") && !line.trimStart().startsWith("\\") ? (
                  <>
                    <span className="text-foreground/80">{line.split("=")[0]}=</span>
                    <span className="text-emerald-300">{line.split("=").slice(1).join("=")}</span>
                  </>
                ) : line.trimStart().startsWith("\\") || line.trimStart().startsWith("-") ? (
                  <span className="text-muted-foreground">{line}</span>
                ) : (
                  <span className="text-foreground/70">{line}</span>
                )}
              </span>
            ))}
          </code>
        </pre>
      </div>
    </div>
  );
}

export function Quickstart() {
  return (
    <section id="quickstart" className="relative py-32 overflow-hidden">
      <div className="absolute inset-0 bg-dots opacity-15" />
      <div className="relative max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-100px" }}
          transition={{ duration: 0.6, ease: "easeOut" as const }}
          className="text-center mb-12"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-cyan-500/20 bg-cyan-500/5 text-xs font-medium text-cyan-300 mb-4">
            Get Started
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            <span className="text-gradient-violet">Quick Start</span>
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            Up and running in under a minute. Install, initialize, and query.
          </p>
        </motion.div>

        {/* Tabbed code blocks */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.7, ease: "easeOut" as const }}
        >
          <Tabs defaultValue="install" className="w-full">
            <TabsList className="w-full justify-start bg-card/60 border border-violet-500/10 rounded-xl p-1 mb-4 overflow-x-auto flex-nowrap">
              {tabs.map((tab) => (
                <TabsTrigger
                  key={tab.id}
                  value={tab.id}
                  className="gap-2 data-active:bg-violet-500/10 data-active:text-violet-300 rounded-lg whitespace-nowrap"
                >
                  <tab.icon className="h-3.5 w-3.5" />
                  {tab.label}
                </TabsTrigger>
              ))}
            </TabsList>
            {tabs.map((tab) => (
              <TabsContent key={tab.id} value={tab.id}>
                <CodeBlock code={tab.code} id={tab.id} />
              </TabsContent>
            ))}
          </Tabs>
        </motion.div>
      </div>
    </section>
  );
}
