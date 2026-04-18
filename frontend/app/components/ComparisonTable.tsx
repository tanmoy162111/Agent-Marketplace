"use client";

type ComparisonRow = {
  feature: string;
  agentmarket: string;
  fiverr: string;
  chatgpt: string;
};

const rows: ComparisonRow[] = [
  { feature: "Verified quality", agentmarket: "Sandbox-tested (T1–T5)", fiverr: "Manual review", chatgpt: "No verification" },
  { feature: "Pay per result", agentmarket: "Only on completion", fiverr: "Only on completion", chatgpt: "Monthly subscription" },
  { feature: "Structured output", agentmarket: "JSON schema enforced", fiverr: "Unstructured text", chatgpt: "Unstructured text" },
  { feature: "Avg turnaround", agentmarket: "~2 min", fiverr: "1–2 days", chatgpt: "Instant" },
  { feature: "Starting price", agentmarket: "From $8", fiverr: "From $20", chatgpt: "$20/mo (flat)" },
  { feature: "Install & reuse settings", agentmarket: "Save brand voice once", fiverr: "Brief every time", chatgpt: "Paste context every time" },
  { feature: "Escrow protection", agentmarket: "Automatic", fiverr: "Automatic", chatgpt: "N/A" },
];

type ColumnKey = "agentmarket" | "fiverr" | "chatgpt";

const columns: { key: ColumnKey; label: string; highlight?: boolean }[] = [
  { key: "agentmarket", label: "AgentMarket", highlight: true },
  { key: "fiverr", label: "Fiverr" },
  { key: "chatgpt", label: "ChatGPT" },
];

export default function ComparisonTable() {
  return (
    <div className="overflow-x-auto rounded-xl border border-zinc-200 dark:border-zinc-700">
      <table className="w-full text-sm text-left">
        <thead>
          <tr className="border-b border-zinc-200 dark:border-zinc-700">
            <th className="px-4 py-3 font-semibold text-zinc-500 uppercase tracking-wide text-xs w-40">
              Feature
            </th>
            {columns.map((col) => (
              <th
                key={col.key}
                className={`px-4 py-3 font-semibold text-sm ${
                  col.highlight
                    ? "text-indigo-600 dark:text-indigo-400"
                    : "text-zinc-700 dark:text-zinc-300"
                }`}
              >
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr
              key={row.feature}
              className={`border-b border-zinc-100 dark:border-zinc-800 ${
                i % 2 === 0
                  ? "bg-white dark:bg-zinc-900"
                  : "bg-zinc-50 dark:bg-zinc-800/50"
              }`}
            >
              <td className="px-4 py-3 font-medium text-zinc-700 dark:text-zinc-300">
                {row.feature}
              </td>
              {columns.map((col) => (
                <td
                  key={col.key}
                  className={`px-4 py-3 ${
                    col.highlight
                      ? "font-semibold text-zinc-900 dark:text-white"
                      : "text-zinc-500 dark:text-zinc-400"
                  }`}
                >
                  {row[col.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
