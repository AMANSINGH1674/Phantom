"use client";

import { motion } from "framer-motion";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts";
import { TrendingUp } from "lucide-react";

const data = [
  { epsilon: "0.01", accuracy: 15, epsilonNum: 0.01 },
  { epsilon: "0.05", accuracy: 28, epsilonNum: 0.05 },
  { epsilon: "0.1", accuracy: 42, epsilonNum: 0.1 },
  { epsilon: "0.25", accuracy: 58, epsilonNum: 0.25 },
  { epsilon: "0.5", accuracy: 68, epsilonNum: 0.5 },
  { epsilon: "1.0", accuracy: 78, epsilonNum: 1.0 },
  { epsilon: "2.0", accuracy: 85, epsilonNum: 2.0 },
  { epsilon: "5.0", accuracy: 91, epsilonNum: 5.0 },
  { epsilon: "10.0", accuracy: 94, epsilonNum: 10.0 },
  { epsilon: "50.0", accuracy: 97, epsilonNum: 50.0 },
];

interface CustomTooltipProps {
  active?: boolean;
  payload?: Array<{ value: number }>;
  label?: string;
}

function CustomTooltip({ active, payload, label }: CustomTooltipProps) {
  if (active && payload && payload.length) {
    return (
      <div className="p-3 rounded-lg border border-violet-500/20 bg-background/95 backdrop-blur-sm shadow-xl">
        <p className="text-xs font-mono text-violet-300 mb-1">
          \u03B5 = {label}
        </p>
        <p className="text-sm font-semibold text-foreground">
          NDCG@10: {payload[0].value}%
        </p>
      </div>
    );
  }
  return null;
}

export function ScalingChart() {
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
          className="text-center mb-12"
        >
          <span className="inline-block px-3 py-1 rounded-full border border-violet-500/20 bg-violet-500/5 text-xs font-medium text-violet-300 mb-4">
            Pareto Analysis
          </span>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-bold mb-4">
            The <span className="text-gradient-violet">Privacy-Utility</span> Tradeoff
          </h2>
          <p className="max-w-2xl mx-auto text-muted-foreground text-lg">
            Higher epsilon means less noise and better accuracy, but weaker privacy.
            PHANTOM helps you find the sweet spot.
          </p>
        </motion.div>

        {/* Chart */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: "easeOut" as const }}
          className="p-4 sm:p-8 rounded-2xl border border-violet-500/15 bg-card/40 backdrop-blur-sm"
        >
          <div className="h-[350px] sm:h-[420px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={data}
                margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="accuracyGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#8b5cf6" stopOpacity={0.3} />
                    <stop offset="50%" stopColor="#6366f1" stopOpacity={0.1} />
                    <stop offset="100%" stopColor="#06b6d4" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="rgba(139, 92, 246, 0.08)"
                  vertical={false}
                />
                <XAxis
                  dataKey="epsilon"
                  tick={{ fill: "rgba(255,255,255,0.5)", fontSize: 12 }}
                  axisLine={{ stroke: "rgba(139, 92, 246, 0.15)" }}
                  tickLine={{ stroke: "rgba(139, 92, 246, 0.1)" }}
                  label={{
                    value: "Privacy Budget (\u03B5)",
                    position: "insideBottom",
                    offset: -5,
                    style: { fill: "rgba(255,255,255,0.4)", fontSize: 12 },
                  }}
                />
                <YAxis
                  tick={{ fill: "rgba(255,255,255,0.5)", fontSize: 12 }}
                  axisLine={{ stroke: "rgba(139, 92, 246, 0.15)" }}
                  tickLine={{ stroke: "rgba(139, 92, 246, 0.1)" }}
                  domain={[0, 100]}
                  label={{
                    value: "NDCG@10 (%)",
                    angle: -90,
                    position: "insideLeft",
                    style: { fill: "rgba(255,255,255,0.4)", fontSize: 12 },
                  }}
                />
                <Tooltip content={<CustomTooltip />} />
                <ReferenceLine
                  x="1.0"
                  stroke="rgba(6, 182, 212, 0.3)"
                  strokeDasharray="5 5"
                  label={{
                    value: "Sweet Spot",
                    position: "top",
                    style: { fill: "#06b6d4", fontSize: 11 },
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="accuracy"
                  stroke="#8b5cf6"
                  strokeWidth={2.5}
                  fill="url(#accuracyGradient)"
                  dot={{
                    fill: "#8b5cf6",
                    stroke: "#1a1030",
                    strokeWidth: 2,
                    r: 4,
                  }}
                  activeDot={{
                    fill: "#06b6d4",
                    stroke: "#1a1030",
                    strokeWidth: 2,
                    r: 6,
                  }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Legend / annotation */}
          <div className="mt-6 flex flex-col sm:flex-row items-center justify-center gap-4 text-sm text-muted-foreground">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-violet-400" />
              <span>
                At <span className="text-cyan-300 font-mono">&epsilon;=1.0</span>, PHANTOM achieves{" "}
                <span className="text-violet-300 font-semibold">78% NDCG@10</span> with strong privacy
              </span>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
