"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useDropzone } from "react-dropzone";
import { api } from "@/lib/api";
import type { Resume, ResumeSection, ResumeItem } from "@/lib/types";

type Tab = "preview" | "edit";

export default function ResumePage() {
  const [resume, setResume] = useState<Resume | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [tab, setTab] = useState<Tab>("preview");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [showDownloadConfirm, setShowDownloadConfirm] = useState(false);

  // Auto-save refs: `loaded` skips the initial fetch; `saveTimer` debounces writes.
  const loaded = useRef(false);
  const saveTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .getResume()
      .then(setResume)
      .catch(() => setResume(null))
      .finally(() => {
        setLoading(false);
        loaded.current = true;
      });
  }, []);

  // Clear messages after 4s
  useEffect(() => {
    if (!success) return;
    const t = setTimeout(() => setSuccess(null), 4000);
    return () => clearTimeout(t);
  }, [success]);

  const onDrop = useCallback(async (accepted: File[]) => {
    const file = accepted[0];
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      const parsed = await api.uploadResume(file);
      setResume(parsed);
      setSuccess("Resume uploaded and parsed successfully.");
      setTab("preview");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "application/pdf": [".pdf"] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  });

  // Auto-save: debounce 1s after each edit
  useEffect(() => {
    // Skip auto-save on initial load
    if (!loaded.current) return;
    if (!resume) return;

    if (saveTimer.current) clearTimeout(saveTimer.current);
    saveTimer.current = setTimeout(async () => {
      setSaving(true);
      try {
        await api.updateResume(resume);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Auto-save failed");
      } finally {
        setSaving(false);
      }
    }, 1000);

    return () => {
      if (saveTimer.current) clearTimeout(saveTimer.current);
    };
  }, [resume]);

  const handleDownloadPdf = async () => {
    setShowDownloadConfirm(false);
    try {
      const blob = await api.downloadResumePdf();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "resume.pdf";
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Download failed");
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <header className="flex items-end justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-gray-900">
            Resume
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            Upload a PDF or edit your resume directly.
          </p>
        </div>
        {resume && (
          <button
            onClick={() => setShowDownloadConfirm(true)}
            className="px-3 py-1.5 rounded-md text-sm font-medium border border-gray-200 bg-white text-gray-700 hover:bg-gray-50 shadow-sm transition-colors"
          >
            Download PDF
          </button>
        )}
      </header>

      {/* Notifications */}
      {error && (
        <div className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}
      {success && (
        <div className="rounded-md bg-green-50 border border-green-200 px-4 py-3 text-sm text-green-700">
          {success}
        </div>
      )}

      {/* Upload zone */}
      <div
        {...getRootProps()}
        className={`rounded-xl border-2 border-dashed px-6 py-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? "border-blue-400 bg-blue-50"
            : "border-gray-300 bg-white/60 hover:border-gray-400"
        }`}
      >
        <input {...getInputProps()} />
        {uploading ? (
          <p className="text-sm text-gray-600">Parsing PDF with AI...</p>
        ) : isDragActive ? (
          <p className="text-sm text-blue-600 font-medium">
            Drop your PDF here
          </p>
        ) : (
          <div>
            <p className="text-sm text-gray-600">
              Drag & drop a PDF resume, or{" "}
              <span className="text-blue-600 font-medium">browse</span>
            </p>
            <p className="text-xs text-gray-400 mt-1">
              PDF only, max 10 MB. Will be parsed by AI into structured data.
            </p>
          </div>
        )}
      </div>

      {/* Tabs */}
      {resume && (
        <div className="flex gap-1 border-b border-gray-200">
          {(["preview", "edit"] as Tab[]).map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`px-4 py-2 text-sm font-medium border-b-2 transition-colors capitalize ${
                tab === t
                  ? "border-blue-600 text-blue-600"
                  : "border-transparent text-gray-500 hover:text-gray-700"
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      )}

      {/* Content */}
      {loading ? (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 text-center text-sm text-gray-500">
          Loading...
        </div>
      ) : resume ? (
        tab === "preview" ? (
          <ResumePreview resume={resume} />
        ) : (
          <ResumeEditor
            resume={resume}
            onChange={setResume}
            saving={saving}
          />
        )
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 text-center text-sm text-gray-500">
          No resume found. Upload a PDF above to get started.
        </div>
      )}

      {/* Download confirmation dialog */}
      {showDownloadConfirm && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40"
          onClick={() => setShowDownloadConfirm(false)}
        >
          <div
            className="bg-white rounded-xl shadow-lg p-6 max-w-sm w-full mx-4 space-y-4"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 className="text-lg font-semibold text-gray-900">
              Download Resume
            </h3>
            <p className="text-sm text-gray-600">
              Your resume will be rendered as a PDF and downloaded. Continue?
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setShowDownloadConfirm(false)}
                className="px-4 py-2 rounded-md text-sm font-medium border border-gray-200 text-gray-700 hover:bg-gray-50 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleDownloadPdf}
                className="px-4 py-2 rounded-md text-sm font-medium bg-blue-600 text-white hover:bg-blue-700 transition-colors"
              >
                Download
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

/* ── Preview ─────────────────────────────────────────── */

function ResumePreview({ resume }: { resume: Resume }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 space-y-6 max-h-[70vh] overflow-y-auto">
      <div className="border-b border-gray-100 pb-4">
        <h2 className="text-xl font-semibold text-gray-900">{resume.name}</h2>
        <p className="text-sm text-gray-500 mt-1">
          {[resume.email, resume.phone, resume.linkedin]
            .filter(Boolean)
            .join("  \u2022  ")}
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
                <div className="text-sm text-gray-600">{item.organization}</div>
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
  );
}

/* ── Editor ──────────────────────────────────────────── */

function ResumeEditor({
  resume,
  onChange,
  saving,
}: {
  resume: Resume;
  onChange: (r: Resume) => void;
  saving: boolean;
}) {
  const update = (patch: Partial<Resume>) =>
    onChange({ ...resume, ...patch });

  const updateSection = (idx: number, patch: Partial<ResumeSection>) => {
    const sections = resume.sections.map((s, i) =>
      i === idx ? { ...s, ...patch } : s
    );
    update({ sections });
  };

  const updateItem = (
    secIdx: number,
    itemIdx: number,
    patch: Partial<ResumeItem>
  ) => {
    const section = resume.sections[secIdx];
    const items = section.items.map((it, i) =>
      i === itemIdx ? { ...it, ...patch } : it
    );
    updateSection(secIdx, { items });
  };

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-8 space-y-6 max-h-[70vh] overflow-y-auto">
      {/* Basic info */}
      <fieldset className="grid grid-cols-2 gap-4">
        <Input
          label="Name"
          value={resume.name}
          onChange={(v) => update({ name: v })}
          className="col-span-2"
        />
        <Input
          label="Email"
          value={resume.email}
          onChange={(v) => update({ email: v })}
        />
        <Input
          label="Phone"
          value={resume.phone}
          onChange={(v) => update({ phone: v })}
        />
        <Input
          label="LinkedIn"
          value={resume.linkedin}
          onChange={(v) => update({ linkedin: v })}
        />
        <Input
          label="Website"
          value={resume.website}
          onChange={(v) => update({ website: v })}
        />
        <div className="col-span-2">
          <label className="block text-xs font-medium text-gray-600 mb-1">
            Summary
          </label>
          <textarea
            value={resume.summary}
            onChange={(e) => update({ summary: e.target.value })}
            rows={3}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
        </div>
      </fieldset>

      {/* Sections */}
      {resume.sections.map((section, secIdx) => (
        <div
          key={secIdx}
          className="border-t border-gray-100 pt-4 space-y-4"
        >
          <div className="flex items-center justify-between">
            <Input
              label="Section name"
              value={section.section_name}
              onChange={(v) => updateSection(secIdx, { section_name: v })}
            />
            <button
              onClick={() =>
                update({
                  sections: resume.sections.filter((_, i) => i !== secIdx),
                })
              }
              className="text-xs text-red-500 hover:text-red-700 ml-4 mt-4"
            >
              Remove section
            </button>
          </div>

          {/* Structured items */}
          {section.items.map((item, itemIdx) => (
            <div
              key={itemIdx}
              className="ml-4 border-l-2 border-gray-100 pl-4 space-y-2"
            >
              <div className="grid grid-cols-2 gap-3">
                <Input
                  label="Title"
                  value={item.title}
                  onChange={(v) => updateItem(secIdx, itemIdx, { title: v })}
                />
                <Input
                  label="Organization"
                  value={item.organization}
                  onChange={(v) =>
                    updateItem(secIdx, itemIdx, { organization: v })
                  }
                />
                <Input
                  label="Date range"
                  value={item.date_range}
                  onChange={(v) =>
                    updateItem(secIdx, itemIdx, { date_range: v })
                  }
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">
                  Details (one per line)
                </label>
                <textarea
                  value={item.details.join("\n")}
                  onChange={(e) =>
                    updateItem(secIdx, itemIdx, {
                      details: e.target.value.split("\n"),
                    })
                  }
                  rows={3}
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <button
                onClick={() =>
                  updateSection(secIdx, {
                    items: section.items.filter((_, i) => i !== itemIdx),
                  })
                }
                className="text-xs text-red-500 hover:text-red-700"
              >
                Remove item
              </button>
            </div>
          ))}

          <button
            onClick={() =>
              updateSection(secIdx, {
                items: [
                  ...section.items,
                  { title: "", organization: "", date_range: "", details: [] },
                ],
              })
            }
            className="text-xs text-blue-600 hover:text-blue-800 ml-4"
          >
            + Add item
          </button>

          {/* Raw items */}
          {section.raw_items.length > 0 && (
            <div className="ml-4">
              <label className="block text-xs font-medium text-gray-600 mb-1">
                Skills / raw items (one per line)
              </label>
              <textarea
                value={section.raw_items.join("\n")}
                onChange={(e) =>
                  updateSection(secIdx, {
                    raw_items: e.target.value.split("\n"),
                  })
                }
                rows={4}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          )}
        </div>
      ))}

      <button
        onClick={() =>
          update({
            sections: [
              ...resume.sections,
              { section_name: "", items: [], raw_items: [] },
            ],
          })
        }
        className="text-sm text-blue-600 hover:text-blue-800"
      >
        + Add section
      </button>

      {/* Auto-save status */}
      <div className="flex justify-end pt-4 border-t border-gray-100">
        <span className="text-xs text-gray-400">
          {saving ? "Saving..." : "All changes saved automatically"}
        </span>
      </div>
    </div>
  );
}

/* ── Shared input ────────────────────────────────────── */

function Input({
  label,
  value,
  onChange,
  className = "",
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  className?: string;
}) {
  return (
    <div className={className}>
      <label className="block text-xs font-medium text-gray-600 mb-1">
        {label}
      </label>
      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-md border border-gray-300 px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
      />
    </div>
  );
}
