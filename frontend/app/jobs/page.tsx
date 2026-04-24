"use client";

import { useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { Job, JobSearchParams } from "@/lib/types";

const PLATFORMS = ["indeed", "linkedin", "google", "glassdoor", "zip_recruiter"];
const JOB_TYPES = ["", "fulltime", "parttime", "internship", "contract"];

export default function JobsPage() {
  const [form, setForm] = useState<JobSearchParams>({
    search_term: "",
    location: "",
    site_name: ["indeed", "linkedin", "google"],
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

  const togglePlatform = (p: string) => {
    const current = form.site_name || [];
    const next = current.includes(p)
      ? current.filter((s) => s !== p)
      : [...current, p];
    setForm({ ...form, site_name: next });
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.search_term.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const params: JobSearchParams = {
        ...form,
        job_type: form.job_type || undefined,
      };
      const res = await api.searchJobs(params);
      setJobs(res.jobs);
      setTotal(res.total);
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
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Search term
            </label>
            <input
              type="text"
              value={form.search_term}
              onChange={(e) =>
                setForm({ ...form, search_term: e.target.value })
              }
              placeholder="e.g. Python Backend Engineer"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Location
            </label>
            <input
              type="text"
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              placeholder="e.g. San Francisco"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Country (Indeed/Glassdoor)
            </label>
            <input
              type="text"
              value={form.country_indeed}
              onChange={(e) =>
                setForm({ ...form, country_indeed: e.target.value })
              }
              placeholder="usa"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Job type
            </label>
            <select
              value={form.job_type || ""}
              onChange={(e) => setForm({ ...form, job_type: e.target.value })}
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {JOB_TYPES.map((jt) => (
                <option key={jt} value={jt}>
                  {jt || "Any"}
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
                setForm({ ...form, results_wanted: Number(e.target.value) })
              }
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">
              Posted within (hours)
            </label>
            <input
              type="number"
              min={1}
              value={form.hours_old ?? ""}
              onChange={(e) =>
                setForm({
                  ...form,
                  hours_old: e.target.value ? Number(e.target.value) : undefined,
                })
              }
              placeholder="72"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
          </div>

          <div className="flex items-end">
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
        </div>

        {/* Platforms */}
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-2">
            Platforms
          </label>
          <div className="flex flex-wrap gap-2">
            {PLATFORMS.map((p) => {
              const active = form.site_name?.includes(p);
              return (
                <button
                  key={p}
                  type="button"
                  onClick={() => togglePlatform(p)}
                  className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors ${
                    active
                      ? "bg-blue-50 border-blue-300 text-blue-700"
                      : "bg-white border-gray-200 text-gray-500 hover:border-gray-300"
                  }`}
                >
                  {p}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading || !form.search_term.trim()}
            className="px-5 py-2 rounded-md text-sm font-medium bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? "Searching..." : "Search Jobs"}
          </button>
        </div>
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
        {job.salary_range && <span>{job.salary_range}</span>}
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
