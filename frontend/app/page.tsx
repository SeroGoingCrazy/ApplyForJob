"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { ApplicationStats, Application } from "@/lib/types";
import { STATUS_COLORS } from "@/lib/constants";

type StatTone = "blue" | "amber" | "emerald" | "violet" | "rose";

const TONE: Record<
  StatTone,
  { bar: string; num: string; label: string }
> = {
  blue: {
    bar: "bg-blue-500",
    num: "text-blue-700",
    label: "text-blue-900/70",
  },
  amber: {
    bar: "bg-amber-500",
    num: "text-amber-700",
    label: "text-amber-900/70",
  },
  emerald: {
    bar: "bg-emerald-500",
    num: "text-emerald-700",
    label: "text-emerald-900/70",
  },
  violet: {
    bar: "bg-violet-500",
    num: "text-violet-700",
    label: "text-violet-900/70",
  },
  rose: {
    bar: "bg-rose-500",
    num: "text-rose-700",
    label: "text-rose-900/70",
  },
};

export default function Dashboard() {
  const [stats, setStats] = useState<ApplicationStats | null>(null);
  const [recent, setRecent] = useState<Application[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.getStats().then(setStats),
      api.listApplications().then((apps) => setRecent(apps.slice(0, 5))),
    ])
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const statCards: {
    label: string;
    value: number;
    tone: StatTone;
  }[] = [
    { label: "Total", value: stats?.total ?? 0, tone: "blue" },
    { label: "Applied", value: stats?.applied ?? 0, tone: "amber" },
    { label: "Interview", value: stats?.interview ?? 0, tone: "emerald" },
    { label: "Offer", value: stats?.offer ?? 0, tone: "violet" },
    { label: "Rejected", value: stats?.rejected ?? 0, tone: "rose" },
  ];

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <header className="flex items-end justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
            Dashboard
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            An overview of your job-hunt pipeline.
          </p>
        </div>
        <Link
          href="/applications"
          className="text-sm font-medium text-blue-600 hover:text-blue-700"
        >
          View all applications →
        </Link>
      </header>

      <section
        aria-label="Application stats"
        className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4"
      >
        {statCards.map((card) => {
          const tone = TONE[card.tone];
          return (
            <div
              key={card.label}
              className="relative overflow-hidden rounded-xl bg-white border border-gray-200 shadow-sm p-4 hover:shadow-md transition-shadow"
            >
              <span
                aria-hidden
                className={`absolute left-0 top-0 h-full w-1 ${tone.bar}`}
              />
              <div className="pl-2">
                <div
                  className={`text-3xl font-semibold tabular-nums ${tone.num}`}
                >
                  {card.value}
                </div>
                <div
                  className={`mt-1 text-xs font-medium uppercase tracking-wide ${tone.label}`}
                >
                  {card.label}
                </div>
              </div>
            </div>
          );
        })}
      </section>

      <section>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-base font-semibold text-gray-900">
            Recent Applications
          </h2>
          <span className="text-xs text-gray-500">Last 5</span>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
          {loading ? (
            <div className="p-8 text-center text-sm text-gray-500">
              Loading…
            </div>
          ) : recent.length === 0 ? (
            <div className="p-10 text-center">
              <p className="text-sm text-gray-600">No applications yet.</p>
              <Link
                href="/jobs"
                className="mt-3 inline-block text-sm font-medium text-blue-600 hover:text-blue-700"
              >
                Search for jobs →
              </Link>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 text-left text-xs font-semibold uppercase tracking-wide text-gray-500">
                    <th className="px-4 py-3">Job Title</th>
                    <th className="px-4 py-3">Company</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {recent.map((app) => (
                    <tr
                      key={app.job_id}
                      className="hover:bg-gray-50/70 transition-colors"
                    >
                      <td className="px-4 py-3 font-medium text-gray-900 max-w-md truncate">
                        {app.url ? (
                          <a
                            href={app.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="hover:text-blue-700"
                          >
                            {app.job_title}
                          </a>
                        ) : (
                          app.job_title
                        )}
                      </td>
                      <td className="px-4 py-3 text-gray-700">{app.company}</td>
                      <td className="px-4 py-3">
                        <span
                          className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${
                            STATUS_COLORS[app.status] ??
                            "bg-gray-50 text-gray-700 ring-gray-500/20"
                          }`}
                        >
                          {app.status}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-500 tabular-nums">
                        {new Date(app.applied_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
