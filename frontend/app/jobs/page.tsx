"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { Job, JobSearchParams } from "@/lib/types";

const CACHE_KEY = "jobs-search-cache";

type CacheEntry = {
  paramsKey: string;
  form: JobSearchParams;
  jobs: Job[];
  total: number;
};

function readCache(): CacheEntry | null {
  if (typeof window === "undefined") return null;
  const raw = sessionStorage.getItem(CACHE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw) as CacheEntry;
  } catch {
    return null;
  }
}

function writeCache(entry: CacheEntry) {
  sessionStorage.setItem(CACHE_KEY, JSON.stringify(entry));
}

function formatSalary(s: string): string {
  if (!s) return s;
  return s.replace(/\d+(\.\d+)?/g, (n) => {
    const v = Number(n);
    return v >= 1000 ? `$${Math.round(v / 1000)}k` : `$${v}`;
  });
}

const DEFAULT_PLATFORMS = ["linkedin", "indeed", "google", "glassdoor", "zip_recruiter"];
const JOB_TYPES = [
  { label: "Any", value: "" },
  { label: "Full Time", value: "fulltime" },
  { label: "Part Time", value: "parttime" },
  { label: "Internship", value: "internship" },
  { label: "Contract", value: "contract" },
];
const POSTED_OPTIONS = [
  { label: "Past 24 hours", value: 24 },
  { label: "Past 3 days", value: 72 },
  { label: "Past 7 days", value: 168 },
  { label: "Past 30 days", value: 720 },
  { label: "Any time", value: 0 },
];

export default function JobsPage() {
  const [form, setForm] = useState<JobSearchParams>({
    search_term: "",
    location: "",
    site_name: DEFAULT_PLATFORMS,
    results_wanted: 15,
    job_type: "",
    is_remote: false,
    hours_old: 72,
    country_indeed: "usa",
  });
  const [jobs, setJobs] = useState<Job[]>([]);
  const [total, setTotal] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showFilters, setShowFilters] = useState(false);

  useEffect(() => {
    const cached = readCache();
    if (cached) {
      setForm(cached.form);
      setJobs(cached.jobs);
      setTotal(cached.total);
    }
  }, []);

  const handleSearch = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!form.search_term.trim()) return;

    const params: JobSearchParams = {
      ...form,
      job_type: form.job_type || undefined,
      hours_old: form.hours_old || undefined,
    };
    const paramsKey = JSON.stringify(params);

    const cached = readCache();
    if (cached && cached.paramsKey === paramsKey) {
      setJobs(cached.jobs);
      setTotal(cached.total);
      setError(null);
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const res = await api.searchJobs(params);
      setJobs(res.jobs);
      setTotal(res.total);
      writeCache({ paramsKey, form, jobs: res.jobs, total: res.total });
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Search failed");
      setJobs([]);
      setTotal(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header>
        <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
          Job Search
        </h1>
        <p className="text-sm text-gray-500 mt-1">
          Multi-platform job search powered by JobSpy.
        </p>
      </header>

      {/* Search form */}
      <form
        onSubmit={handleSearch}
        className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 space-y-4"
      >
        {/* Primary: search term + location + button */}
        <div className="flex gap-3 items-end">
          <div className="flex-[2]">
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Search term
            </label>
            <div className="relative">
              <svg
                className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                />
              </svg>
              <input
                type="text"
                value={form.search_term}
                onChange={(e) =>
                  setForm({ ...form, search_term: e.target.value })
                }
                placeholder="e.g. Python Backend Engineer"
                className="w-full rounded-lg border border-gray-300 pl-10 pr-3 py-2.5 text-base focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>

          <div className="flex-1">
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Location
            </label>
            <input
              type="text"
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              placeholder="e.g. San Francisco"
              className="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-base focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="px-6 py-2.5 rounded-lg text-sm font-medium bg-blue-600 text-white hover:bg-blue-700 disabled:bg-blue-400 disabled:cursor-wait transition-colors shrink-0"
          >
            {loading ? "Searching..." : "Search"}
          </button>
        </div>

        {/* Toggle for advanced filters */}
        <button
          type="button"
          onClick={() => setShowFilters((v) => !v)}
          className="flex items-center gap-1.5 text-xs font-medium text-gray-500 hover:text-gray-700 transition-colors"
        >
          <svg
            className={`w-3.5 h-3.5 transition-transform ${showFilters ? "rotate-90" : ""}`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9 5l7 7-7 7"
            />
          </svg>
          {showFilters ? "Hide filters" : "More filters"}
        </button>

        {/* Advanced filters (collapsed by default) */}
        {showFilters && (
          <div className="space-y-4 pt-2 border-t border-gray-100">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">
                  Job type
                </label>
                <select
                  value={form.job_type || ""}
                  onChange={(e) =>
                    setForm({ ...form, job_type: e.target.value })
                  }
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  {JOB_TYPES.map((jt) => (
                    <option key={jt.value} value={jt.value}>
                      {jt.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">
                  Posted within
                </label>
                <select
                  value={form.hours_old ?? 72}
                  onChange={(e) =>
                    setForm({ ...form, hours_old: Number(e.target.value) })
                  }
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  {POSTED_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">
                  Results per platform
                </label>
                <input
                  type="number"
                  min={1}
                  max={100}
                  value={form.results_wanted}
                  onChange={(e) =>
                    setForm({
                      ...form,
                      results_wanted: Number(e.target.value),
                    })
                  }
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>

            <label className="flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
              <input
                type="checkbox"
                checked={form.is_remote}
                onChange={(e) =>
                  setForm({ ...form, is_remote: e.target.checked })
                }
                className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              Remote only
            </label>
          </div>
        )}
      </form>

      {/* Error */}
      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Results */}
      {total !== null && (
        <div className="text-sm text-gray-500">
          Found {total} job{total !== 1 ? "s" : ""}
        </div>
      )}

      {jobs.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {jobs.map((job) => (
            <JobCard key={job.job_id} job={job} />
          ))}
        </div>
      )}

      {total === 0 && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-10 text-center text-sm text-gray-500">
          No jobs found. Try broader search terms or different platforms.
        </div>
      )}
    </div>
  );
}

/* ── Job Card ───────────────────────────────────────────── */

const PLATFORM_COLORS: Record<string, string> = {
  linkedin: "bg-blue-100 text-blue-700",
  indeed: "bg-purple-100 text-purple-700",
  google: "bg-green-100 text-green-700",
  glassdoor: "bg-teal-100 text-teal-700",
  zip_recruiter: "bg-orange-100 text-orange-700",
};

function JobCard({ job }: { job: Job }) {
  return (
    <Link
      href={`/jobs/${job.job_id}?${new URLSearchParams({
        url: job.url,
        title: job.title,
        company: job.company,
        location: job.location,
        platform: job.platform,
        salary: job.salary_range,
      }).toString()}`}
      className="block bg-white rounded-xl border border-gray-200 shadow-sm p-5 hover:shadow-md hover:border-gray-300 transition-all group"
    >
      <div className="flex items-start justify-between gap-2 mb-2">
        <h3 className="text-sm font-semibold text-gray-900 group-hover:text-blue-600 transition-colors line-clamp-2">
          {job.title}
        </h3>
        {job.platform && (
          <span
            className={`shrink-0 px-2 py-0.5 rounded-full text-[10px] font-medium ${
              PLATFORM_COLORS[job.platform] || "bg-gray-100 text-gray-600"
            }`}
          >
            {job.platform}
          </span>
        )}
      </div>

      <p className="text-sm text-gray-700 font-medium">{job.company}</p>

      <div className="flex flex-wrap gap-x-3 gap-y-1 mt-2 text-xs text-gray-500">
        {job.location && <span>{job.location}</span>}
        {job.salary_range && <span>{formatSalary(job.salary_range)}</span>}
        {job.is_remote && (
          <span className="text-green-600 font-medium">Remote</span>
        )}
        {job.date_posted && job.date_posted !== "None" && (
          <span>{job.date_posted}</span>
        )}
      </div>

      {job.description && (
        <p className="text-xs text-gray-500 mt-3 line-clamp-3">
          {job.description.slice(0, 200)}
        </p>
      )}
    </Link>
  );
}
