import type {
  Application,
  ApplicationStats,
  JobSearchParams,
  JobSearchResponse,
  ReorderItem,
  Resume,
  ScrapedJd,
  Suggestions,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {};
  if (options?.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  const res = await fetch(`${API_BASE}${path}`, {
    headers,
    ...options,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  return res.json();
}

export const api = {
  getResume: () => request<Resume>("/api/v1/resume"),

  listApplications: (status?: string) => {
    const qs = status ? `?status=${status}` : "";
    return request<Application[]>(`/api/v1/applications${qs}`);
  },

  createApplication: (data: Omit<Application, "applied_at" | "status">) =>
    request<{ message: string }>("/api/v1/applications", { method: "POST", body: JSON.stringify(data) }),

  updateApplication: (jobId: string, data: { status?: string; notes?: string; board_order?: number }) =>
    request<{ message: string }>(`/api/v1/applications/${jobId}`, { method: "PATCH", body: JSON.stringify(data) }),

  reorderApplications: (updates: ReorderItem[]) =>
    request<{ message: string }>("/api/v1/applications/reorder", { method: "PATCH", body: JSON.stringify(updates) }),

  deleteApplication: (jobId: string) =>
    request<{ message: string }>(`/api/v1/applications/${jobId}`, { method: "DELETE" }),

  getStats: () => request<ApplicationStats>("/api/v1/applications/stats"),

  uploadResume: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<Resume>("/api/v1/resume/upload", {
      method: "POST",
      body: form,
    });
  },

  updateResume: (data: Resume) =>
    request<Resume>("/api/v1/resume", {
      method: "PUT",
      body: JSON.stringify(data),
    }),

  searchJobs: (params: JobSearchParams) =>
    request<JobSearchResponse>("/api/v1/jobs/search", {
      method: "POST",
      body: JSON.stringify(params),
    }),

  generateSuggestions: (params: {
    job_title: string;
    job_company?: string;
    job_description: string;
    resume_language?: string;
  }) =>
    request<Suggestions>("/api/v1/suggestions/generate", {
      method: "POST",
      body: JSON.stringify(params),
    }),

  scrapeJd: (url: string) =>
    request<ScrapedJd>("/api/v1/jobs/scrape-jd", {
      method: "POST",
      body: JSON.stringify({ url }),
    }),

  downloadResumePdf: async () => {
    const res = await fetch(`${API_BASE}/api/v1/resume/pdf`);
    if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`);
    return res.blob();
  },
};
