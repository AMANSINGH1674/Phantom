const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/+$/, "") ??
  "http://localhost:8000";

export interface QueryResultItem {
  doc_id: string;
  silo_id: string;
  score: number;
  rank: number;
  content: string;
}

export interface QueryResponse {
  query_id: string;
  query: string;
  results: QueryResultItem[];
  silos_queried: number;
  silos_responded: number;
  silos_exhausted: number;
  epsilon_per_silo: number;
}

export interface BudgetStatus {
  silo_id: string;
  total_budget: number;
  consumed: number;
  remaining: number;
  queries_served: number;
  is_exhausted: boolean;
}

export interface SiloInfo {
  silo_id: string;
  name: string;
  doc_count: number;
  budget_remaining: number;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`, { signal: AbortSignal.timeout(3000) });
    return res.ok;
  } catch {
    return false;
  }
}

export async function queryPhantom(
  query: string,
  epsilon?: number,
  topK?: number,
): Promise<QueryResponse> {
  const body: Record<string, unknown> = { query };
  if (epsilon !== undefined) body.epsilon = epsilon;
  if (topK !== undefined) body.top_k = topK;

  const res = await fetch(`${API_BASE}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Query failed (${res.status}): ${text}`);
  }

  return res.json();
}

export async function fetchBudgets(): Promise<BudgetStatus[]> {
  const res = await fetch(`${API_BASE}/budget`);
  if (!res.ok) throw new Error(`Budget fetch failed (${res.status})`);
  return res.json();
}

export async function fetchSilos(): Promise<{ silos: SiloInfo[]; total_documents: number }> {
  const res = await fetch(`${API_BASE}/silos`);
  if (!res.ok) throw new Error(`Silos fetch failed (${res.status})`);
  return res.json();
}
