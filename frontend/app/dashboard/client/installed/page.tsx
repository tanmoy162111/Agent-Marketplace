"use client";

import { useEffect, useState } from "react";

interface InstallConfig {
  defaults: Record<string, unknown>;
  preferred_tier_key: string | null;
}

interface Installation {
  id: string;
  agent_id: string;
  agent_name: string;
  agent_category: string;
  avg_rating: number | null;
  installed_at: string;
  is_active: boolean;
  config: InstallConfig | null;
}

interface EditState {
  installId: string;
  defaults: string;
  tierKey: string;
}

interface QuickSubmitState {
  installId: string;
  agentName: string;
  input: string;
}

const TIER_OPTIONS = ["starter", "standard", "pro"];

export default function InstalledAgentsPage() {
  const [installs, setInstalls] = useState<Installation[]>([]);
  const [loading, setLoading] = useState(true);
  const [editState, setEditState] = useState<EditState | null>(null);
  const [quickSubmit, setQuickSubmit] = useState<QuickSubmitState | null>(null);
  const [configSaving, setConfigSaving] = useState(false);
  const [taskSubmitting, setTaskSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const token = () => localStorage.getItem("token") ?? "";

  useEffect(() => {
    async function fetchInstalls() {
      try {
        const res = await fetch("/api/installations", {
          headers: { Authorization: `Bearer ${token()}` },
        });
        if (res.ok) setInstalls(await res.json());
      } finally {
        setLoading(false);
      }
    }
    fetchInstalls();
  }, []);

  function openEdit(install: Installation) {
    setEditState({
      installId: install.id,
      defaults: JSON.stringify(install.config?.defaults ?? {}, null, 2),
      tierKey: install.config?.preferred_tier_key ?? "standard",
    });
    setErrorMsg(null);
  }

  async function saveConfig() {
    if (!editState) return;
    setConfigSaving(true);
    setErrorMsg(null);
    try {
      let defaults: Record<string, unknown>;
      try {
        defaults = JSON.parse(editState.defaults);
      } catch {
        setErrorMsg("Defaults must be valid JSON");
        return;
      }
      const res = await fetch(`/api/installations/${editState.installId}/config`, {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token()}` },
        body: JSON.stringify({ defaults, preferred_tier_key: editState.tierKey || null }),
      });
      if (!res.ok) {
        const err = await res.json();
        setErrorMsg(err.detail ?? "Failed to save config");
        return;
      }
      setInstalls((prev) =>
        prev.map((i) =>
          i.id === editState.installId
            ? { ...i, config: { defaults, preferred_tier_key: editState.tierKey || null } }
            : i
        )
      );
      setEditState(null);
      setSuccessMsg("Config saved.");
      setTimeout(() => setSuccessMsg(null), 3000);
    } finally {
      setConfigSaving(false);
    }
  }

  function openQuickSubmit(install: Installation) {
    setQuickSubmit({
      installId: install.id,
      agentName: install.agent_name,
      input: JSON.stringify(install.config?.defaults ?? {}, null, 2),
    });
    setErrorMsg(null);
  }

  async function submitQuickTask() {
    if (!quickSubmit) return;
    setTaskSubmitting(true);
    setErrorMsg(null);
    try {
      let inputPayload: Record<string, unknown>;
      try {
        inputPayload = JSON.parse(quickSubmit.input);
      } catch {
        setErrorMsg("Input must be valid JSON");
        return;
      }
      const install = installs.find((i) => i.id === quickSubmit.installId);
      if (!install) return;
      const res = await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token()}` },
        body: JSON.stringify({ agent_id: install.agent_id, input_data: inputPayload }),
      });
      if (!res.ok) {
        const err = await res.json();
        setErrorMsg(err.detail ?? "Failed to submit task");
        return;
      }
      const task = await res.json();
      setQuickSubmit(null);
      setSuccessMsg(`Task ${task.id} submitted successfully.`);
      setTimeout(() => setSuccessMsg(null), 4000);
    } finally {
      setTaskSubmitting(false);
    }
  }

  async function uninstall(installId: string) {
    setInstalls((prev) => prev.filter((i) => i.id !== installId));
    const res = await fetch(`/api/installations/${installId}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token()}` },
    });
    if (!res.ok) setErrorMsg("Uninstall failed — please try again");
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">My Installed Agents</h1>

      {successMsg && (
        <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded text-green-800 text-sm">
          {successMsg}
        </div>
      )}
      {errorMsg && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded text-red-700 text-sm">
          {errorMsg}
        </div>
      )}

      {loading ? (
        <p className="text-gray-500">Loading…</p>
      ) : installs.length === 0 ? (
        <p className="text-gray-500">No installed agents. Browse the marketplace to install one.</p>
      ) : (
        <div className="space-y-4">
          {installs.map((install) => (
            <div key={install.id} className="border border-gray-200 rounded-xl p-5 flex flex-col gap-3">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h2 className="font-semibold text-gray-900">{install.agent_name}</h2>
                  <p className="text-xs text-gray-500 mt-0.5">
                    {install.agent_category}
                    {install.avg_rating !== null && (
                      <span className="ml-2">{install.avg_rating.toFixed(1)} / 5</span>
                    )}
                  </p>
                  <p className="text-xs text-gray-400 mt-0.5">
                    Installed {new Date(install.installed_at).toLocaleDateString()}
                  </p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <button
                    onClick={() => openEdit(install)}
                    className="px-3 py-1.5 text-xs font-medium border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
                  >
                    Edit Config
                  </button>
                  <button
                    onClick={() => openQuickSubmit(install)}
                    className="px-3 py-1.5 text-xs font-medium bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
                  >
                    Quick Submit
                  </button>
                  <button
                    onClick={() => uninstall(install.id)}
                    className="px-3 py-1.5 text-xs font-medium bg-red-50 text-red-700 border border-red-200 rounded-md hover:bg-red-100 transition-colors"
                  >
                    Uninstall
                  </button>
                </div>
              </div>

              {editState?.installId === install.id && (
                <div className="border border-blue-200 rounded-lg p-4 bg-blue-50">
                  <h3 className="text-sm font-semibold text-blue-900 mb-3">Edit Config</h3>
                  <label className="block text-xs text-blue-800 mb-1">Default Input (JSON)</label>
                  <textarea
                    className="w-full border border-blue-300 rounded-md p-2 text-xs font-mono resize-none bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
                    rows={5}
                    value={editState.defaults}
                    onChange={(e) =>
                      setEditState((prev) => prev && { ...prev, defaults: e.target.value })
                    }
                  />
                  <label className="block text-xs text-blue-800 mt-3 mb-1">Preferred Tier</label>
                  <select
                    className="border border-blue-300 rounded-md p-1.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
                    value={editState.tierKey}
                    onChange={(e) =>
                      setEditState((prev) => prev && { ...prev, tierKey: e.target.value })
                    }
                  >
                    {TIER_OPTIONS.map((t) => (
                      <option key={t} value={t}>{t}</option>
                    ))}
                  </select>
                  {errorMsg && <p className="mt-2 text-xs text-red-600">{errorMsg}</p>}
                  <div className="mt-3 flex gap-2 justify-end">
                    <button
                      onClick={() => setEditState(null)}
                      className="px-3 py-1.5 text-xs rounded-md border border-gray-300 hover:bg-gray-50"
                    >
                      Cancel
                    </button>
                    <button
                      onClick={saveConfig}
                      disabled={configSaving}
                      className="px-3 py-1.5 text-xs font-medium rounded-md bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50"
                    >
                      {configSaving ? "Saving…" : "Save"}
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {quickSubmit && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-xl shadow-xl p-6 w-full max-w-md mx-4">
            <h2 className="text-lg font-semibold mb-1">Quick Submit — {quickSubmit.agentName}</h2>
            <p className="text-sm text-gray-500 mb-3">
              Pre-populated from your saved config defaults. Edit before submitting.
            </p>
            <textarea
              className="w-full border border-gray-300 rounded-md p-2 text-xs font-mono resize-none focus:outline-none focus:ring-2 focus:ring-blue-400"
              rows={8}
              value={quickSubmit.input}
              onChange={(e) =>
                setQuickSubmit((prev) => prev && { ...prev, input: e.target.value })
              }
            />
            {errorMsg && <p className="mt-2 text-sm text-red-600">{errorMsg}</p>}
            <div className="mt-4 flex justify-end gap-2">
              <button
                onClick={() => setQuickSubmit(null)}
                className="px-4 py-2 text-sm rounded-md border border-gray-300 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={submitQuickTask}
                disabled={taskSubmitting}
                className="px-4 py-2 text-sm font-medium rounded-md bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50"
              >
                {taskSubmitting ? "Submitting…" : "Submit Task"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
