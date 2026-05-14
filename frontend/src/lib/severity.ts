import type { Severity } from "@/types/scan";

export function severityDotClass(severity: Severity): string {
  switch (severity) {
    case "CRITICAL":
      return "bg-rose-500";
    case "HIGH":
      return "bg-orange-400";
    case "MEDIUM":
      return "bg-amber-300";
    default:
      return "bg-slate-400";
  }
}
