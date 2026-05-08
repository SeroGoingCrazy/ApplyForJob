"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import ReactMarkdown from "react-markdown";
import { api } from "@/lib/api";
import type { ScrapedJd, Suggestions } from "@/lib/types";

function formatSalary(s: string): string {
  if (!s) return s;
  return s.replace(/\d+(\.\d+)?/g, (n) => {
    const v = Number(n);
    return v >= 1000 ? `$${Math.round(v / 1000)}k` : `$${v}`;
  });
}

function readCachedDescription(jobUrl: string): string | null {
  if (typeof window === "undefined") return null;
  const raw = sessionStorage.getItem("jobs-search-cache");
  if (!raw) return null;
  try {
    const cache = JSON.parse(raw) as { jobs?: { url: string; description?: string }[] };
    const hit = cache.jobs?.find((j) => j.url === jobUrl);
    return hit?.description || null;
  } catch {
    return null;
  }
}

export default function JobDetailPage() {
  const searchParams = useSearchParams();

  const jobUrl = searchParams.get("url") || "";
  const jobTitle = searchParams.get("title") || "";
  const jobCompany = searchParams.get("company") || "";
  const jobLocation = searchParams.get("location") || "";
  const jobPlatform = searchParams.get("platform") || "";
  const jobSalary = searchParams.get("salary") || "";

  const [jd, setJd] = useState<ScrapedJd | null>(null);
  const [loading, setLoading] = useState(!!jobUrl);
  const [error, setError] = useState<string | null>(null);

  const [suggestions, setSuggestions] = useState<Suggestions | null>(null);
  const [suggesting, setSuggesting] = useState(false);
  const [suggestError, setSuggestError] = useState<string | null>(null);
  const [language, setLanguage] = useState<"zh" | "en">("zh");

  useEffect(() => {
    if (!jobUrl) return;
    let cancelled = false;

    // Fallback: read description from the jobs-search cache
    const fallback = readCachedDescription(jobUrl);

    api
      .scrapeJd(jobUrl)
      .then((data) => {
        if (cancelled) return;
        if (data?.description) {
          setJd(data);
        } else if (fallback) {
          setJd({ title: jobTitle, company: jobCompany, description: fallback });
        }
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        if (fallback) {
          setJd({ title: jobTitle, company: jobCompany, description: fallback });
        } else {
          setError(err instanceof Error ? err.message : "Failed to scrape JD");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [jobUrl, jobTitle, jobCompany]);

  const displayTitle = jd?.title || jobTitle || "Job Detail";
  const displayCompany = jd?.company || jobCompany;

  async function handleGenerate() {
    if (!jd?.description) return;
    setSuggesting(true);
    setSuggestError(null);
    setSuggestions(null);
    try {
      const data = await api.generateSuggestions({
        job_title: displayTitle,
        job_company: displayCompany,
        job_description: jd.description,
        resume_language: language,
      });
      setSuggestions(data);
    } catch (err) {
      setSuggestError(
        err instanceof Error ? err.message : "Failed to generate suggestions"
      );
    } finally {
      setSuggesting(false);
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <Link
        href="/jobs"
        className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 transition-colors"
      >
        <span>&larr;</span> Back to search
      </Link>

      <header className="bg-white rounded-xl border border-gray-200 shadow-sm p-6 space-y-4">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div className="space-y-1">
            <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
              {displayTitle}
            </h1>
            {displayCompany && (
              <p className="text-base font-medium text-gray-700">
                {displayCompany}
              </p>
            )}
          </div>
          {jobUrl && (
            <a
              href={jobUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="shrink-0 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium border border-gray-300 text-gray-700 hover:bg-gray-50 transition-colors"
            >
              View original
              <span aria-hidden>↗</span>
            </a>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          {jobLocation && (
            <span className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-gray-50 text-gray-700">
              <span aria-hidden>📍</span> {jobLocation}
            </span>
          )}
          {jobPlatform && (
            <span className="inline-flex items-center px-2 py-1 rounded-md bg-gray-100 text-gray-600 font-medium uppercase tracking-wide">
              {jobPlatform}
            </span>
          )}
          {jobSalary && (
            <span className="inline-flex items-center gap-1 px-2 py-1 rounded-md bg-emerald-50 text-emerald-800 font-semibold">
              {formatSalary(jobSalary)}
            </span>
          )}
        </div>
      </header>

      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* JD Content */}
        {loading ? (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-10 flex flex-col items-center justify-center gap-3 text-sm text-gray-500">
            <div className="w-6 h-6 border-2 border-gray-200 border-t-blue-500 rounded-full animate-spin" />
            <span>Scraping job description…</span>
          </div>
        ) : jd?.description ? (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8">
            <h2 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-4">
              Job Description
            </h2>
            <div className="text-sm text-gray-700 leading-relaxed space-y-3
                            [&_h1]:text-base [&_h1]:font-semibold [&_h1]:text-gray-900 [&_h1]:mt-4
                            [&_h2]:text-sm  [&_h2]:font-semibold [&_h2]:text-gray-900 [&_h2]:mt-4
                            [&_h3]:text-sm  [&_h3]:font-semibold [&_h3]:text-gray-900 [&_h3]:mt-3
                            [&_strong]:font-semibold [&_strong]:text-gray-900
                            [&_ul]:list-disc [&_ul]:pl-5 [&_ul]:space-y-1
                            [&_ol]:list-decimal [&_ol]:pl-5 [&_ol]:space-y-1
                            [&_a]:text-blue-600 [&_a]:underline">
              <ReactMarkdown>{jd.description}</ReactMarkdown>
            </div>
          </div>
        ) : !loading && !error ? (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-10 flex flex-col items-center justify-center text-center gap-3">
            <div className="w-12 h-12 rounded-full bg-gray-100 flex items-center justify-center text-2xl">
              📄
            </div>
            <p className="text-sm font-medium text-gray-700">
              {jobUrl ? "JD not available" : "No job selected"}
            </p>
            <p className="text-xs text-gray-500 max-w-xs">
              {jobUrl
                ? "This site may block automated scraping. Open the original posting to view details."
                : "Go back and pick a job from search results."}
            </p>
          </div>
        ) : null}

        {/* Suggestion Panel */}
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 space-y-4">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-xs font-semibold uppercase tracking-wide text-gray-500">
              Resume Suggestions
            </h2>
            <div className="flex items-center gap-2">
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value as "zh" | "en")}
                className="text-xs border border-gray-300 rounded px-2 py-1"
                disabled={suggesting}
              >
                <option value="zh">中文</option>
                <option value="en">English</option>
              </select>
              <button
                onClick={handleGenerate}
                disabled={suggesting || !jd?.description}
                className="text-xs px-3 py-1.5 rounded-md bg-blue-600 text-white hover:bg-blue-700 disabled:bg-gray-300 transition-colors"
              >
                {suggesting ? "Analyzing..." : "Get Suggestions"}
              </button>
            </div>
          </div>

          {suggestError && (
            <div className="rounded-md bg-red-50 border border-red-200 px-3 py-2 text-xs text-red-700">
              {suggestError}
            </div>
          )}

          {!suggestions && !suggesting && !suggestError && (
            <div className="flex flex-col items-center justify-center text-center gap-3 py-8">
              <div className="w-12 h-12 rounded-full bg-blue-50 flex items-center justify-center text-2xl">
                ✨
              </div>
              <p className="text-sm font-medium text-gray-700">
                Tailor your resume
              </p>
              <p className="text-xs text-gray-500 max-w-xs">
                Compare your resume with this JD and get strengths, gaps, keywords, and rewrites.
              </p>
            </div>
          )}

          {suggesting && (
            <div className="flex flex-col items-center justify-center gap-3 py-8 text-sm text-gray-500">
              <div className="w-6 h-6 border-2 border-gray-200 border-t-blue-500 rounded-full animate-spin" />
              <span>Analyzing your resume…</span>
            </div>
          )}

          {suggestions && (
            <div className="space-y-5 text-sm">
              <Section title="Strengths" items={suggestions.strengths} color="green" />
              <Section title="Gaps" items={suggestions.gaps} color="red" />
              <Section title="Keywords to Add" items={suggestions.keywords} color="blue" />

              {suggestions.rewrites.length > 0 && (
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-2">
                    Bullet Rewrites
                  </h3>
                  <ul className="space-y-3">
                    {suggestions.rewrites.map((r, i) => (
                      <li key={i} className="border border-gray-200 rounded-md p-3">
                        <div className="text-xs text-gray-500 mb-1">{r.section}</div>
                        {r.before && (
                          <div className="text-xs text-gray-500 line-through mb-1">
                            {r.before}
                          </div>
                        )}
                        <div className="text-sm text-gray-800">{r.after}</div>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <Section title="ATS Tips" items={suggestions.ats_tips} color="gray" />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function Section({
  title,
  items,
  color,
}: {
  title: string;
  items: string[];
  color: "green" | "red" | "blue" | "gray";
}) {
  if (items.length === 0) return null;
  const colorMap: Record<string, string> = {
    green: "bg-green-50 text-green-800 border-green-200",
    red: "bg-red-50 text-red-800 border-red-200",
    blue: "bg-blue-50 text-blue-800 border-blue-200",
    gray: "bg-gray-50 text-gray-800 border-gray-200",
  };
  return (
    <div>
      <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-2">
        {title}
      </h3>
      <ul className="space-y-1.5">
        {items.map((item, i) => (
          <li
            key={i}
            className={`border rounded-md px-3 py-2 text-sm ${colorMap[color]}`}
          >
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}
