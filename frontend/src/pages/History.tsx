import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, getErrorMessage } from "@/api/client";
import AlertBanner from "@/components/AlertBanner";
import EmptyState from "@/components/EmptyState";
import LoadingState from "@/components/LoadingState";
import PageHeader from "@/components/PageHeader";
import type { ScanSummary } from "@/types/scan";
import { severityDotClass } from "@/lib/severity";

function scoreTone(score: number): string {
  if (score >= 90) return "text-emerald-400";
  if (score >= 70) return "text-sky-400";
  if (score >= 50) return "text-amber-400";
  return "text-rose-400";
}

function severitySummary(s: ScanSummary): { label: string; cls: string } | null {
  if (s.critical_count > 0) return { label: "Critical issues", cls: severityDotClass("CRITICAL") };
  if (s.high_count > 0) return { label: "High severity", cls: severityDotClass("HIGH") };
  if (s.medium_count > 0) return { label: "Medium risk", cls: severityDotClass("MEDIUM") };
  if (s.low_count > 0) return { label: "Low only", cls: severityDotClass("LOW") };
  return null;
}

export default function History() {
  const [items, setItems] = useState<ScanSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const { data } = await api.get<ScanSummary[]>("/api/scans");
        if (!cancelled) setItems(data);
      } catch (e) {
        if (!cancelled) setError(getErrorMessage(e));
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <LoadingState
        variant="page"
        title="Loading scan history"
        subtitle="Retrieving your previous repository scans from the API."
      />
    );
  }

  if (error) {
    return (
      <div className="mx-auto max-w-2xl space-y-6">
        <PageHeader title="Scan history" description="Review and reopen past security assessments." />
        <AlertBanner title="Could not load history">{error}</AlertBanner>
      </div>
    );
  }

  if (!items.length) {
    return (
      <div className="space-y-10">
        <PageHeader title="Scan history" description="Every completed scan appears here with score and severity mix." />
        <EmptyState
          title="No scans yet"
          description="Start your first repository scan."
          action={
            <Link to="/" className="btn-primary">
              Start Security Scan
            </Link>
          }
        />
      </div>
    );
  }

  return (
    <div className="space-y-10">
      <PageHeader
        title="Scan history"
        description={`${items.length} saved scan${items.length === 1 ? "" : "s"}. Open any row for charts, findings, and exports.`}
      />

      <div className="space-y-4 md:hidden">
        {items.map((s) => {
          const sev = severitySummary(s);
          return (
            <div key={s.id} className="card-surface p-5">
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <p className="font-display font-semibold text-white">{s.repo_name}</p>
                  <p className="mt-1 truncate font-mono text-2xs text-slate-500">{s.repo_url}</p>
                </div>
                <span className={`shrink-0 font-display text-2xl font-bold tabular-nums ${scoreTone(s.security_score)}`}>
                  {s.security_score}
                </span>
              </div>
              <div className="mt-4 flex flex-wrap items-center gap-3 text-sm text-slate-400">
                <span>
                  <span className="text-slate-500">Findings</span>{" "}
                  <span className="font-medium text-slate-200">{s.total_findings}</span>
                </span>
                {sev ? (
                  <span className="inline-flex items-center gap-1.5 text-2xs uppercase tracking-wide text-slate-500">
                    <span className={`h-2 w-2 rounded-full ${sev.cls}`} />
                    {sev.label}
                  </span>
                ) : null}
              </div>
              <p className="mt-3 text-2xs text-slate-600">{new Date(s.created_at).toLocaleString()}</p>
              <Link to={`/dashboard/${s.id}`} className="btn-primary mt-5 w-full justify-center">
                View dashboard
              </Link>
            </div>
          );
        })}
      </div>

      <div className="card-surface hidden overflow-hidden md:block">
        <div className="border-b border-white/[0.06] px-6 py-4">
          <h2 className="font-display text-sm font-semibold text-white">All scans</h2>
          <p className="mt-0.5 text-xs text-slate-500">Sorted by most recent first.</p>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-white/[0.06] text-left text-sm">
            <thead className="bg-surface-900/80">
              <tr>
                <th className="px-6 py-3.5 text-2xs font-semibold uppercase tracking-wider text-slate-500">
                  Repository
                </th>
                <th className="px-6 py-3.5 text-2xs font-semibold uppercase tracking-wider text-slate-500">Score</th>
                <th className="px-6 py-3.5 text-2xs font-semibold uppercase tracking-wider text-slate-500">Findings</th>
                <th className="px-6 py-3.5 text-2xs font-semibold uppercase tracking-wider text-slate-500">Top severity</th>
                <th className="px-6 py-3.5 text-2xs font-semibold uppercase tracking-wider text-slate-500">Date</th>
                <th className="px-6 py-3.5 text-2xs font-semibold uppercase tracking-wider text-slate-500" />
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.04]">
              {items.map((s) => {
                const sev = severitySummary(s);
                return (
                  <tr key={s.id} className="transition-colors hover:bg-white/[0.02]">
                    <td className="px-6 py-4">
                      <p className="font-medium text-white">{s.repo_name}</p>
                      <p className="mt-0.5 max-w-md truncate font-mono text-2xs text-slate-500">{s.repo_url}</p>
                    </td>
                    <td className="px-6 py-4">
                      <span
                        className={`font-display text-2xl font-bold tabular-nums ${scoreTone(s.security_score)}`}
                      >
                        {s.security_score}
                      </span>
                    </td>
                    <td className="px-6 py-4 tabular-nums text-slate-300">{s.total_findings}</td>
                    <td className="px-6 py-4">
                      {sev ? (
                        <span className="inline-flex items-center gap-2 text-xs text-slate-400">
                          <span className={`h-2 w-2 shrink-0 rounded-full ${sev.cls}`} />
                          {sev.label}
                        </span>
                      ) : (
                        <span className="text-xs text-slate-500">—</span>
                      )}
                    </td>
                    <td className="whitespace-nowrap px-6 py-4 text-xs text-slate-500">
                      {new Date(s.created_at).toLocaleString()}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <Link
                        to={`/dashboard/${s.id}`}
                        className="inline-flex rounded-lg bg-indigo-600 px-4 py-2 text-xs font-semibold text-white transition hover:bg-indigo-500"
                      >
                        View details
                      </Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
