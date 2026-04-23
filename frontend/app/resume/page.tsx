"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { Resume } from "@/lib/types";

export default function ResumePage() {
  const [resume, setResume] = useState<Resume | null>(null);
  const [lang, setLang] = useState("en");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api.getResume(lang)
      .then(setResume)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [lang]);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <header className="flex items-end justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
            Resume
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            Source of truth is your YAML resume in <code>data/</code>.
          </p>
        </div>
        <div className="inline-flex rounded-md border border-gray-200 bg-white p-0.5 shadow-sm">
          {[
            { id: "en", label: "English" },
            { id: "zh", label: "中文" },
          ].map((opt) => (
            <button
              key={opt.id}
              onClick={() => setLang(opt.id)}
              className={`px-3 py-1 rounded-[5px] text-sm font-medium transition-colors ${
                lang === opt.id
                  ? "bg-blue-600 text-white"
                  : "text-gray-600 hover:text-gray-900"
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </header>

      <div className="rounded-md border border-dashed border-gray-300 bg-white/60 px-4 py-3 text-sm text-gray-500">
        PDF upload will be available in Phase 2.
      </div>

      {loading ? (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 text-center text-sm text-gray-500">
          Loading…
        </div>
      ) : resume && (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 space-y-6">
          <div className="border-b border-gray-100 pb-4">
            <h2 className="text-xl font-semibold text-gray-900">
              {resume.name}
            </h2>
            <p className="text-sm text-gray-500 mt-1">
              {[resume.email, resume.phone, resume.linkedin]
                .filter(Boolean)
                .join("  •  ")}
            </p>
          </div>

          {resume.summary && (
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-2">
                Summary
              </h3>
              <p className="text-sm text-gray-700 leading-relaxed">
                {resume.summary}
              </p>
            </div>
          )}

          {resume.sections.map((section) => (
            <div key={section.section_name}>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-3 capitalize">
                {section.section_name}
              </h3>
              {section.items.map((item, i) => (
                <div key={i} className="mb-4 last:mb-0">
                  <div className="flex justify-between items-baseline gap-4">
                    <span className="font-medium text-sm text-gray-900">
                      {item.title}
                    </span>
                    <span className="text-xs text-gray-400 tabular-nums shrink-0">
                      {item.date_range}
                    </span>
                  </div>
                  {item.organization && (
                    <div className="text-sm text-gray-600">
                      {item.organization}
                    </div>
                  )}
                  {item.details.length > 0 && (
                    <ul className="list-disc list-outside ml-5 text-sm text-gray-700 mt-2 space-y-1">
                      {item.details.map((d, j) => (
                        <li key={j}>{d}</li>
                      ))}
                    </ul>
                  )}
                </div>
              ))}
              {section.raw_items.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {section.raw_items.map((item, i) => (
                    <span
                      key={i}
                      className="bg-gray-100 text-gray-700 px-2 py-0.5 rounded text-xs"
                    >
                      {item}
                    </span>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
