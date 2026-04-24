"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { api } from "@/lib/api";
import type { ScrapedJd } from "@/lib/types";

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

  useEffect(() => {
    if (!jobUrl) return;
    let cancelled = false;
    api
      .scrapeJd(jobUrl)
      .then((data) => {
        if (!cancelled) setJd(data);
      })
      .catch((err: unknown) => {
        if (!cancelled)
          setError(err instanceof Error ? err.message : "Failed to scrape JD");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [jobUrl]);

  const displayTitle = jd?.title || jobTitle || "Job Detail";
  const displayCompany = jd?.company || jobCompany;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Back link */}
      <Link
        href="/jobs"
        className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 transition-colors"
      >
        <span>&larr;</span> Back to search
      </Link>

      {/* Header */}
      <header className="space-y-2">
        <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
          {displayTitle}
        </h1>
        <div className="flex flex-wrap items-center gap-3 text-sm text-gray-600">
          {displayCompany && (
            <span className="font-medium">{displayCompany}</span>
          )}
          {jobLocation && <span>{jobLocation}</span>}
          {jobPlatform && (
            <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-600">
              {jobPlatform}
            </span>
          )}
          {jobSalary && <span>{jobSalary}</span>}
        </div>
        {jobUrl && (
          <a
            href={jobUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-block text-sm text-blue-600 hover:text-blue-800 transition-colors"
          >
            View original posting &rarr;
          </a>
        )}
      </header>

      {/* Error */}
      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* JD Content */}
      {loading ? (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 text-center text-sm text-gray-500">
          Scraping job description...
        </div>
      ) : jd?.description ? (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8">
          <h2 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-4">
            Job Description
          </h2>
          <div className="prose prose-sm prose-gray max-w-none whitespace-pre-line text-sm text-gray-700 leading-relaxed">
            {jd.description}
          </div>
        </div>
      ) : !loading && !error ? (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 text-center text-sm text-gray-500">
          {jobUrl
            ? "No job description available."
            : "No job URL provided. Go back and select a job from search results."}
        </div>
      ) : null}
    </div>
  );
}
