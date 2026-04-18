"use client";

import { useEffect, useState } from "react";

interface AgentSearchResult {
  id: string;
  name: string;
  category: string;
}

interface StackItem {
  id: string;
  agent_id: string;
  position: number;
  tier_key: string | null;
  input_mapping: Record<string, unknown>;
}

interface Stack {
  id: string;
  name: string;
  description: string | null;
  created_at: string;
  updated_at: string;
  items?: StackItem[];
}

interface RunResult {
  agent_id: string;
  position: number;
  output: unknown;
}

interface RunOutput {
  stack_id: string;
  results: RunResult[];
}

const TIER_OPTIONS = ["starter", "standard", "pro"];

export default function StacksPage() {
  const [stacks, setStacks] = useState<Stack[]>([]);
  const [loading, setLoading] = useState(true);
  const [newStackName, setNewStackName] = useState("");
  const [creating, setCreating] = useState(false);
  const [expandedStack, setExpandedStack] = useState<string | null>(null);
  const [stackItems, setStackItems] = useState<Record<string, StackItem[]>>({});
  const [agentSearch, setAgentSearch] = useState("");
  const [agentResults, setAgentResults] = useState<AgentSearchResult[]>([]);
  const [addingItem, setAddingItem] = useState<{
    stackId: string;
    agentId: string;
    tierKey: string;
    position: number;
  } | null>(null);
  const [runModal, setRunModal] = useState<{ stackId: string; stackName: string } | null>(null);
  const [initialInput, setInitialInput] = useState("{}");
  const [running, setRunning] = useState(false);
  const [runOutput, setRunOutput] = useState<RunOutput | null>(null);
  const [runError, setRunError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const token = () => localStorage.getItem("token") ?? "";

  useEffect(() => { fetchStacks(); }, []);

  async function fetchStacks() {
    try {
      const res = await fetch("/api/stacks", { headers: { Authorization: `Bearer ${token()}` } });
      if (res.ok) setStacks(await res.json());
    } finally {
      setLoading(false);
    }
  }

  async function createStack() {
    if (!newStackName.trim()) return;
    setCreating(true);
    const res = await fetch("/api/stacks", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token()}` },
      body: JSON.stringify({ name: newStackName.trim() }),
    });
    if (res.ok) {
      const stack: Stack = await res.json();
      setStacks((prev) => [stack, ...prev]);
      setNewStackName("");
    }
    setCreating(false);
  }

  async function deleteStack(stackId: string) {
    setStacks((prev) => prev.filter((s) => s.id !== stackId));
    await fetch(`/api/stacks/${stackId}`, { method: "DELETE", headers: { Authorization: `Bearer ${token()}` } });
  }

  async function toggleExpand(stackId: string) {
    if (expandedStack === stackId) { setExpandedStack(null); return; }
    setExpandedStack(stackId);
    if (!stackItems[stackId]) {
      const res = await fetch(`/api/stacks/${stackId}/items`, { headers: { Authorization: `Bearer ${token()}` } });
      if (res.ok) { const items = await res.json(); setStackItems((prev) => ({ ...prev, [stackId]: items })); }
    }
  }

  async function searchAgents(q: string) {
    setAgentSearch(q);
    if (q.length < 2) { setAgentResults([]); return; }
    const res = await fetch(`/api/agents?q=${encodeURIComponent(q)}`, { headers: { Authorization: `Bearer ${token()}` } });
    if (res.ok) {
      const data = await res.json();
      setAgentResults(Array.isArray(data) ? data : (data.agents ?? []));
    }
  }

  async function addAgentToStack() {
    if (!addingItem) return;
    setErrorMsg(null);
    const res = await fetch(`/api/stacks/${addingItem.stackId}/items`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${token()}` },
      body: JSON.stringify({ agent_id: addingItem.agentId, position: addingItem.position, tier_key: addingItem.tierKey || null, input_mapping: {} }),
    });
    if (res.ok) {
      const item: StackItem = await res.json();
      setStackItems((prev) => ({
        ...prev,
        [addingItem.stackId]: [...(prev[addingItem.stackId] ?? []), item].sort((a, b) => a.position - b.position),
      }));
      setAddingItem(null);
      setAgentSearch("");
      setAgentResults([]);
    } else {
      const err = await res.json();
      setErrorMsg(err.detail ?? "Failed to add agent");
    }
  }

  async function removeItem(stackId: string, itemId: string) {
    setStackItems((prev) => ({ ...prev, [stackId]: (prev[stackId] ?? []).filter((i) => i.id !== itemId) }));
    await fetch(`/api/stacks/${stackId}/items/${itemId}`, { method: "DELETE", headers: { Authorization: `Bearer ${token()}` } });
  }

  async function runStack() {
    if (!runModal) return;
    setRunning(true);
    setRunError(null);
    setRunOutput(null);
    try {
      let parsedInput: Record<string, unknown>;
      try { parsedInput = JSON.parse(initialInput); }
      catch { setRunError("Initial input must be valid JSON"); return; }
      const res = await fetch(`/api/stacks/${runModal.stackId}/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token()}` },
        body: JSON.stringify({ initial_input: parsedInput }),
      });
      if (!res.ok) { const err = await res.json(); setRunError(err.detail ?? "Stack run failed"); return; }
      setRunOutput(await res.json());
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Agent Stacks</h1>

      {successMsg && <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded text-green-800 text-sm">{successMsg}</div>}
      {errorMsg && <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded text-red-700 text-sm">{errorMsg}</div>}

      <div className="flex gap-2 mb-6">
        <input
          type="text"
          className="flex-1 border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
          placeholder="Stack name…"
          value={newStackName}
          onChange={(e) => setNewStackName(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && createStack()}
        />
        <button onClick={createStack} disabled={creating || !newStackName.trim()}
          className="px-4 py-2 text-sm font-medium rounded-md bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 transition-colors">
          {creating ? "Creating…" : "New Stack"}
        </button>
      </div>

      {loading ? <p className="text-gray-500">Loading…</p> : stacks.length === 0 ? (
        <p className="text-gray-500">No stacks yet. Create one above.</p>
      ) : (
        <div className="space-y-4">
          {stacks.map((stack) => (
            <div key={stack.id} className="border border-gray-200 rounded-xl overflow-hidden">
              <div className="flex items-center justify-between p-4 bg-gray-50">
                <button className="text-left flex-1" onClick={() => toggleExpand(stack.id)}>
                  <span className="font-semibold text-gray-900">{stack.name}</span>
                  {stack.description && <span className="ml-2 text-sm text-gray-500">{stack.description}</span>}
                </button>
                <div className="flex items-center gap-2 shrink-0">
                  <button onClick={() => { setRunModal({ stackId: stack.id, stackName: stack.name }); setInitialInput("{}"); setRunOutput(null); setRunError(null); }}
                    className="px-3 py-1.5 text-xs font-medium bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors">
                    Run Stack
                  </button>
                  <button onClick={() => deleteStack(stack.id)}
                    className="px-3 py-1.5 text-xs font-medium bg-red-50 text-red-700 border border-red-200 rounded-md hover:bg-red-100 transition-colors">
                    Delete
                  </button>
                </div>
              </div>

              {expandedStack === stack.id && (
                <div className="p-4 border-t border-gray-200">
                  <h3 className="text-sm font-semibold text-gray-700 mb-3">Agents in Stack</h3>
                  {(stackItems[stack.id] ?? []).length === 0 ? (
                    <p className="text-sm text-gray-400 mb-3">No agents added yet.</p>
                  ) : (
                    <ol className="space-y-2 mb-4">
                      {(stackItems[stack.id] ?? []).map((item) => (
                        <li key={item.id} className="flex items-center justify-between border border-gray-100 rounded-lg px-3 py-2 bg-white">
                          <span className="text-sm text-gray-700">
                            <span className="font-mono text-gray-400 mr-2">{item.position}.</span>
                            Agent ID: {item.agent_id.slice(0, 8)}…
                            {item.tier_key && <span className="ml-2 text-xs text-blue-600">[{item.tier_key}]</span>}
                          </span>
                          <button onClick={() => removeItem(stack.id, item.id)} className="text-xs text-red-500 hover:text-red-700">Remove</button>
                        </li>
                      ))}
                    </ol>
                  )}

                  {addingItem?.stackId === stack.id ? (
                    <div className="border border-dashed border-blue-300 rounded-lg p-3 bg-blue-50">
                      <input type="text" className="w-full border border-blue-200 rounded-md px-2 py-1.5 text-sm mb-2 focus:outline-none focus:ring-2 focus:ring-blue-400"
                        placeholder="Search agents by name…" value={agentSearch} onChange={(e) => searchAgents(e.target.value)} autoFocus />
                      {agentResults.length > 0 && (
                        <ul className="mb-2 border border-blue-200 rounded-md bg-white divide-y divide-gray-100 max-h-40 overflow-y-auto">
                          {agentResults.map((agent) => (
                            <li key={agent.id}>
                              <button className="w-full text-left px-3 py-2 text-sm hover:bg-blue-50 transition-colors"
                                onClick={() => setAddingItem((prev) => prev ? { ...prev, agentId: agent.id } : null)}>
                                <span className="font-medium">{agent.name}</span>
                                <span className="ml-2 text-xs text-gray-400">{agent.category}</span>
                              </button>
                            </li>
                          ))}
                        </ul>
                      )}
                      {addingItem.agentId && <p className="text-xs text-blue-700 mb-2">Selected: {addingItem.agentId.slice(0, 8)}…</p>}
                      <div className="flex items-center gap-2">
                        <select className="border border-blue-200 rounded-md p-1.5 text-xs bg-white" value={addingItem.tierKey}
                          onChange={(e) => setAddingItem((prev) => prev ? { ...prev, tierKey: e.target.value } : null)}>
                          {TIER_OPTIONS.map((t) => <option key={t} value={t}>{t}</option>)}
                        </select>
                        <input type="number" min={1} className="w-16 border border-blue-200 rounded-md p-1.5 text-xs" placeholder="Pos"
                          value={addingItem.position}
                          onChange={(e) => setAddingItem((prev) => prev ? { ...prev, position: parseInt(e.target.value, 10) || 1 } : null)} />
                        <button onClick={addAgentToStack} disabled={!addingItem.agentId}
                          className="px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50">Add</button>
                        <button onClick={() => { setAddingItem(null); setAgentSearch(""); setAgentResults([]); }}
                          className="px-3 py-1.5 text-xs rounded-md border border-gray-300 hover:bg-gray-50">Cancel</button>
                      </div>
                    </div>
                  ) : (
                    <button onClick={() => setAddingItem({ stackId: stack.id, agentId: "", tierKey: "standard", position: (stackItems[stack.id]?.length ?? 0) + 1 })}
                      className="text-sm text-blue-600 hover:text-blue-800 underline underline-offset-2">
                      + Add Agent
                    </button>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {runModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-xl shadow-xl p-6 w-full max-w-lg mx-4 max-h-[90vh] overflow-y-auto">
            <h2 className="text-lg font-semibold mb-1">Run Stack — {runModal.stackName}</h2>
            <p className="text-sm text-gray-500 mb-3">Provide initial input for the first agent.</p>
            <label className="block text-xs text-gray-700 mb-1 font-medium">Initial Input (JSON)</label>
            <textarea className="w-full border border-gray-300 rounded-md p-2 text-xs font-mono resize-none focus:outline-none focus:ring-2 focus:ring-green-400"
              rows={6} value={initialInput} onChange={(e) => setInitialInput(e.target.value)} />
            {runError && <p className="mt-2 text-sm text-red-600">{runError}</p>}
            {runOutput && (
              <div className="mt-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Results</h3>
                <ol className="space-y-3">
                  {runOutput.results.map((r) => (
                    <li key={r.position} className="border border-gray-100 rounded-lg p-3 bg-gray-50">
                      <p className="text-xs text-gray-500 mb-1">Agent {r.position} ({r.agent_id.slice(0, 8)}…)</p>
                      <pre className="text-xs overflow-x-auto whitespace-pre-wrap break-all">{JSON.stringify(r.output, null, 2)}</pre>
                    </li>
                  ))}
                </ol>
              </div>
            )}
            <div className="mt-4 flex justify-end gap-2">
              <button onClick={() => { setRunModal(null); setRunOutput(null); }}
                className="px-4 py-2 text-sm rounded-md border border-gray-300 hover:bg-gray-50">Close</button>
              {!runOutput && (
                <button onClick={runStack} disabled={running}
                  className="px-4 py-2 text-sm font-medium rounded-md bg-green-600 text-white hover:bg-green-700 disabled:opacity-50">
                  {running ? "Running…" : "Run"}
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
