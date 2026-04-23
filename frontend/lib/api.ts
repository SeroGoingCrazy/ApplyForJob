const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {};
  if (options?.body) {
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
  getResume: (lang: string) => request<import("./types").Resume>(`/api/v1/resume/${lang}`),

  listApplications: (status?: string) => {
    const qs = status ? `?status=${status}` : "";
    return request<import("./types").Application[]>(`/api/v1/applications${qs}`);
  },

  createApplication: (data: Omit<import("./types").Application, "applied_at" | "status">) =>
    request<{ message: string }>("/api/v1/applications", { method: "POST", body: JSON.stringify(data) }),

  updateApplication: (jobId: string, data: { status?: string; notes?: string }) =>
    request<{ message: string }>(`/api/v1/applications/${jobId}`, { method: "PATCH", body: JSON.stringify(data) }),

  deleteApplication: (jobId: string) =>
    request<{ message: string }>(`/api/v1/applications/${jobId}`, { method: "DELETE" }),

  getStats: () => request<import("./types").ApplicationStats>("/api/v1/applications/stats"),
};
