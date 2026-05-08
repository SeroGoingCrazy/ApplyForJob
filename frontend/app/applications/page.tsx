"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Application, ReorderItem } from "@/lib/types";
import { STATUS_OPTIONS, STATUS_COLORS } from "@/lib/constants";
import KanbanBoard from "@/components/KanbanBoard";

type View = "board" | "table";

export default function ApplicationsPage() {
  const [applications, setApplications] = useState<Application[]>([]);
  const [filter, setFilter] = useState<string>("");
  const [view, setView] = useState<View>(() => {
    if (typeof window !== "undefined") {
      return (localStorage.getItem("app-view") as View) || "board";
    }
    return "board";
  });

  const load = () => {
    api
      .listApplications(view === "table" ? filter || undefined : undefined)
      .then(setApplications)
      .catch(console.error);
  };

  useEffect(() => {
    load();
  }, [filter, view]);

  useEffect(() => {
    localStorage.setItem("app-view", view);
  }, [view]);

  const handleStatusChange = async (jobId: string, newStatus: string) => {
    try {
      await api.updateApplication(jobId, { status: newStatus });
      load();
    } catch (err) {
      console.error("Failed to update status:", err);
    }
  };

  const handleReorder = async (updates: ReorderItem[]) => {
    try {
      await api.reorderApplications(updates);
    } catch (err) {
      console.error("Failed to reorder:", err);
      load(); // revert optimistic update on failure
    }
  };

  const handleNotesUpdate = async (jobId: string, notes: string) => {
    try {
      await api.updateApplication(jobId, { notes });
      // Update local state without full reload
      setApplications((prev) =>
        prev.map((a) => (a.job_id === jobId ? { ...a, notes } : a))
      );
    } catch (err) {
      console.error("Failed to update notes:", err);
    }
  };

  return (
    <div className="max-w-full mx-auto space-y-6">
      <header className="flex items-end justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
            Applications
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            Track every application and update its status.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {view === "table" && (
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="bg-white border border-gray-300 rounded-md px-3 py-1.5 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="">All statuses</option>
              {STATUS_OPTIONS.map((s) => (
                <option key={s} value={s}>
                  {s.charAt(0).toUpperCase() + s.slice(1)}
                </option>
              ))}
            </select>
          )}

          <div className="flex rounded-md shadow-sm border border-gray-300 overflow-hidden">
            <button
              onClick={() => setView("board")}
              className={`px-3 py-1.5 text-sm font-medium ${
                view === "board"
                  ? "bg-blue-600 text-white"
                  : "bg-white text-gray-600 hover:bg-gray-50"
              }`}
            >
              Board
            </button>
            <button
              onClick={() => setView("table")}
              className={`px-3 py-1.5 text-sm font-medium border-l border-gray-300 ${
                view === "table"
                  ? "bg-blue-600 text-white"
                  : "bg-white text-gray-600 hover:bg-gray-50"
              }`}
            >
              Table
            </button>
          </div>
        </div>
      </header>

      {view === "board" ? (
        <KanbanBoard
          applications={applications}
          onReorder={handleReorder}
          onNotesUpdate={handleNotesUpdate}
          onOptimisticUpdate={setApplications}
        />
      ) : applications.length === 0 ? (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-10 text-center">
          <p className="text-sm text-gray-600">No applications found.</p>
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50 text-left text-xs font-semibold uppercase tracking-wide text-gray-500">
                  <th className="px-4 py-3">Job Title</th>
                  <th className="px-4 py-3">Company</th>
                  <th className="px-4 py-3">Method</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Link</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {applications.map((app) => (
                  <tr
                    key={app.job_id}
                    className="hover:bg-gray-50/70 transition-colors"
                  >
                    <td className="px-4 py-3 font-medium text-gray-900 max-w-xs truncate">
                      {app.job_title}
                    </td>
                    <td className="px-4 py-3 text-gray-700">{app.company}</td>
                    <td className="px-4 py-3 text-gray-500">{app.method}</td>
                    <td className="px-4 py-3">
                      <select
                        value={app.status}
                        onChange={(e) =>
                          handleStatusChange(app.job_id, e.target.value)
                        }
                        className={`rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset cursor-pointer focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                          STATUS_COLORS[app.status] ??
                          "bg-gray-50 text-gray-700 ring-gray-500/20"
                        }`}
                      >
                        {STATUS_OPTIONS.map((s) => (
                          <option key={s} value={s}>
                            {s.charAt(0).toUpperCase() + s.slice(1)}
                          </option>
                        ))}
                      </select>
                    </td>
                    <td className="px-4 py-3 text-gray-500 tabular-nums">
                      {new Date(app.applied_at).toLocaleDateString()}
                    </td>
                    <td className="px-4 py-3">
                      {app.url && (
                        <a
                          href={app.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-600 hover:text-blue-700 hover:underline text-xs font-medium"
                        >
                          View
                        </a>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
