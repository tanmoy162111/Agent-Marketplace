"use client";

import { useEffect, useState } from "react";

interface Task {
  id: string;
  agent_id: string;
  status: "processing" | "completed" | "failed";
  escrow_state: "HELD" | "RELEASED" | "REFUNDED";
  created_at: string;
  output?: string;
}

interface DisputeModal {
  taskId: string;
  reason: string;
}

export default function ClientDashboardPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [disputeModal, setDisputeModal] = useState<DisputeModal | null>(null);
  const [disputeSubmitting, setDisputeSubmitting] = useState(false);
  const [disputeError, setDisputeError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  useEffect(() => {
    async function fetchTasks() {
      try {
        const res = await fetch("/api/tasks/my", {
          headers: { Authorization: `Bearer ${localStorage.getItem("token") ?? ""}` },
        });
        if (res.ok) {
          const data: Task[] = await res.json();
          setTasks(data);
        }
      } finally {
        setLoading(false);
      }
    }
    fetchTasks();
  }, []);

  async function handleDisputeSubmit() {
    if (!disputeModal) return;
    setDisputeSubmitting(true);
    setDisputeError(null);
    try {
      const res = await fetch(`/api/tasks/${disputeModal.taskId}/dispute`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${localStorage.getItem("token") ?? ""}`,
        },
        body: JSON.stringify({ reason: disputeModal.reason }),
      });
      if (!res.ok) {
        const err = await res.json();
        setDisputeError(err.detail ?? "Failed to open dispute");
        return;
      }
      setSuccessMsg("Dispute opened. Escrow held for 72 h pending review.");
      setDisputeModal(null);
      setTasks((prev) =>
        prev.map((t) =>
          t.id === disputeModal.taskId ? { ...t, escrow_state: "HELD" } : t
        )
      );
    } finally {
      setDisputeSubmitting(false);
    }
  }

  const statusBadge = (status: Task["status"]) => {
    const map: Record<Task["status"], string> = {
      processing: "bg-yellow-100 text-yellow-800",
      completed: "bg-green-100 text-green-800",
      failed: "bg-red-100 text-red-800",
    };
    return (
      <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${map[status]}`}>
        {status}
      </span>
    );
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">My Tasks</h1>

      {successMsg && (
        <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded text-green-800 text-sm">
          {successMsg}
        </div>
      )}

      {loading ? (
        <p className="text-gray-500">Loading tasks…</p>
      ) : tasks.length === 0 ? (
        <p className="text-gray-500">No tasks yet. Browse agents to get started.</p>
      ) : (
        <div className="space-y-3">
          {tasks.map((task) => (
            <div
              key={task.id}
              className="border border-gray-200 rounded-lg p-4 flex items-center justify-between gap-4"
            >
              <div className="flex-1 min-w-0">
                <p className="text-sm text-gray-500 font-mono truncate">Task {task.id}</p>
                <div className="mt-1 flex items-center gap-2">
                  {statusBadge(task.status)}
                  <span className="text-xs text-gray-400">Escrow: {task.escrow_state}</span>
                </div>
                {task.output && (
                  <p className="mt-2 text-sm text-gray-700 line-clamp-2">{task.output}</p>
                )}
              </div>
              <div className="flex items-center gap-2 shrink-0">
                {task.status === "completed" && task.escrow_state !== "HELD" && (
                  <button
                    onClick={() => setDisputeModal({ taskId: task.id, reason: "" })}
                    className="px-3 py-1.5 text-xs font-medium bg-red-50 text-red-700 border border-red-200 rounded-md hover:bg-red-100 transition-colors"
                  >
                    Dispute
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {disputeModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="bg-white rounded-xl shadow-xl p-6 w-full max-w-md mx-4">
            <h2 className="text-lg font-semibold mb-1">Open Dispute</h2>
            <p className="text-sm text-gray-500 mb-4">
              Describe the issue. Escrow will be held for 72 h while the AI Admin reviews your dispute.
            </p>
            <textarea
              className="w-full border border-gray-300 rounded-md p-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-red-400"
              rows={4}
              placeholder="What went wrong?"
              value={disputeModal.reason}
              onChange={(e) =>
                setDisputeModal((prev) => prev && { ...prev, reason: e.target.value })
              }
            />
            {disputeError && <p className="mt-2 text-sm text-red-600">{disputeError}</p>}
            <div className="mt-4 flex justify-end gap-2">
              <button
                onClick={() => setDisputeModal(null)}
                className="px-4 py-2 text-sm rounded-md border border-gray-300 hover:bg-gray-50 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleDisputeSubmit}
                disabled={disputeSubmitting || !disputeModal.reason.trim()}
                className="px-4 py-2 text-sm font-medium rounded-md bg-red-600 text-white hover:bg-red-700 disabled:opacity-50 transition-colors"
              >
                {disputeSubmitting ? "Submitting…" : "Submit Dispute"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
