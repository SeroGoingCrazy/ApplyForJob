export const STATUS_OPTIONS = ["applied", "interview", "offer", "rejected"] as const;

export const STATUS_COLORS: Record<string, string> = {
  applied: "bg-amber-50 text-amber-700 ring-amber-600/20",
  interview: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  offer: "bg-violet-50 text-violet-700 ring-violet-600/20",
  rejected: "bg-rose-50 text-rose-700 ring-rose-600/20",
};
