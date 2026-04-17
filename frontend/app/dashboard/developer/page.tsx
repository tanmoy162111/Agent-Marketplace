"use client";

import { useEffect, useState } from "react";

interface TierConversion {
  tier_key: string;
  total_tasks: number;
  completed_tasks: number;
  conversion_rate: number;
}

interface FailureEntry {
  task_id: string;
  agent_id: string;
  error_message: string | null;
  created_at: string;
}

interface DeveloperAnalytics {
  total_earnings: number;
  tasks_last_7d: number;
  tasks_last_30d: number;
  error_rate_24h: number;
  is_circuit_broken: boolean;
  conversion_by_tier: TierConversion[];
  retention_rate: number;
  t4_failures: FailureEntry[];
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function DeveloperDashboard() {
  const [data, setData] = useState<DeveloperAnalytics | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("sb-access-token") ?? "";
    fetch(`${API_BASE}/analytics/developer`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json() as Promise<DeveloperAnalytics>;
      })
      .then((json) => {
        setData(json);
        setLoading(false);
      })
      .catch((err: Error) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen text-gray-400 text-sm">
        Loading analytics…
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="flex items-center justify-center min-h-screen text-red-500 text-sm">
        Failed to load analytics: {error ?? "unknown error"}
      </div>
    );
  }

  const errorRatePercent = (data.error_rate_24h * 100).toFixed(1);
  const retentionPercent = (data.retention_rate * 100).toFixed(1);

  return (
    <main className="max-w-5xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold mb-8">Developer Dashboard</h1>

      {/* KPI strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard label="Total Earnings" value={`$${data.total_earnings.toFixed(2)}`} />
        <StatCard label="Tasks (7d)" value={String(data.tasks_last_7d)} />
        <StatCard label="Tasks (30d)" value={String(data.tasks_last_30d)} />
        <StatCard label="Retention Rate" value={`${retentionPercent}%`} />
      </div>

      {/* Error rate + circuit breaker status */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
        <div className="border border-gray-200 rounded-xl p-5 bg-white">
          <p className="text-xs text-gray-500 mb-1 uppercase tracking-wide">Error Rate (24h)</p>
          <div className="flex items-end gap-2">
            <span
              className={`text-3xl font-bold ${
                data.error_rate_24h > 0.1 ? "text-red-600" : "text-green-600"
              }`}
            >
              {errorRatePercent}%
            </span>
            <span className="text-xs text-gray-400 mb-1">threshold: 10%</span>
          </div>
          <div className="mt-3 h-2 bg-gray-100 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all ${
                data.error_rate_24h > 0.1 ? "bg-red-500" : "bg-green-500"
              }`}
              style={{ width: `${Math.min(data.error_rate_24h * 100, 100)}%` }}
            />
          </div>
        </div>

        <div className="border border-gray-200 rounded-xl p-5 bg-white flex items-center gap-4">
          <div
            className={`w-4 h-4 rounded-full flex-shrink-0 ${
              data.is_circuit_broken ? "bg-red-500" : "bg-green-500"
            }`}
          />
          <div>
            <p className="text-xs text-gray-500 uppercase tracking-wide mb-0.5">Circuit Breaker</p>
            <p className={`text-lg font-semibold ${data.is_circuit_broken ? "text-red-600" : "text-green-700"}`}>
              {data.is_circuit_broken ? "TRIPPED — Agent Suspended" : "Healthy"}
            </p>
            {data.is_circuit_broken && (
              <p className="text-xs text-gray-400 mt-1">
                Contact support or wait for admin reinstatement.
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Conversion by tier */}
      <section className="mb-8">
        <h2 className="text-base font-semibold mb-3">Conversion by Pricing Tier (30d)</h2>
        {data.conversion_by_tier.length === 0 ? (
          <p className="text-sm text-gray-400">No tasks in the last 30 days.</p>
        ) : (
          <div className="border border-gray-200 rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-gray-500 uppercase text-xs">
                <tr>
                  <th className="text-left px-4 py-3">Tier</th>
                  <th className="text-right px-4 py-3">Total Tasks</th>
                  <th className="text-right px-4 py-3">Completed</th>
                  <th className="text-right px-4 py-3">Conv. Rate</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {data.conversion_by_tier.map((row) => (
                  <tr key={row.tier_key} className="bg-white hover:bg-gray-50">
                    <td className="px-4 py-3 font-medium">{row.tier_key}</td>
                    <td className="px-4 py-3 text-right text-gray-600">{row.total_tasks}</td>
                    <td className="px-4 py-3 text-right text-gray-600">{row.completed_tasks}</td>
                    <td className="px-4 py-3 text-right font-semibold">
                      {(row.conversion_rate * 100).toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* T4 failure log */}
      <section>
        <h2 className="text-base font-semibold mb-3">Recent Failures (last 10)</h2>
        {data.t4_failures.length === 0 ? (
          <p className="text-sm text-gray-400">No failures recorded.</p>
        ) : (
          <div className="border border-gray-200 rounded-xl overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 text-gray-500 uppercase text-xs">
                <tr>
                  <th className="text-left px-4 py-3">Task ID</th>
                  <th className="text-left px-4 py-3">Error</th>
                  <th className="text-right px-4 py-3">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {data.t4_failures.map((f) => (
                  <tr key={f.task_id} className="bg-white hover:bg-gray-50">
                    <td className="px-4 py-3 font-mono text-xs text-gray-500">
                      {f.task_id.slice(0, 8)}…
                    </td>
                    <td className="px-4 py-3 text-red-600 text-xs max-w-xs truncate">
                      {f.error_message ?? "No error message recorded"}
                    </td>
                    <td className="px-4 py-3 text-right text-gray-400 text-xs whitespace-nowrap">
                      {new Date(f.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="border border-gray-200 rounded-xl p-5 bg-white">
      <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">{label}</p>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
    </div>
  );
}
