import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, getErrorMessage } from "@/api/client";
import AlertBanner from "@/components/AlertBanner";
import FindingsTable from "@/components/FindingsTable";
import LoadingState from "@/components/LoadingState";
import PageHeader from "@/components/PageHeader";
import ScoreBadge from "@/components/ScoreBadge";
import SeverityChart from "@/components/SeverityChart";
import StatCard from "@/components/StatCard";
import type { Scan } from "@/types/scan";

async function parseBlobError(data: Blob): Promise<string> {
  try {
    const text = await data.text();
    const parsed = JSON.parse(text) as { detail?: unknown };
    if (typeof parsed.detail === "string") return parsed.detail;
    if (Array.isArray(parsed.detail)) {
      return parsed.detail.map((d: { msg?: string }) => d.msg ?? "").join(" ") || "Download failed.";
    }
  } catch {
    /* not JSON */
  }
  return "Download failed.";
}

export default function Dashboard() {
  const { scanId } = useParams();
  const [scan, setScan] = useState<Scan | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      if (!scanId) return;
      setLoading(true);
      setLoadError(null);
      setActionError(null);
      try {
        const { data } = await api.get<Scan>(`/api/scans/${scanId}`);
        if (!cancelled) setScan(data);
      } catch (e) {
        if (!cancelled) setLoadError(getErrorMessage(e));
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [scanId]);

  async function downloadReport(kind: "json" | "pdf") {
    if (!scanId) return;
    setActionError(null);
    const path = `/api/scans/${scanId}/report/${kind}`;
    try {
      const res = await api.get<Blob>(path, {
        responseType: "blob",
        validateStatus: () => true,
      });
      const ctype = String(res.headers["content-type"] ?? "").toLowerCase();
      if (res.status >= 400) {
        setActionError(await parseBlobError(res.data));
        return;
      }
      if (kind === "pdf" && !ctype.includes("pdf")) {
        setActionError(await parseBlobError(res.data));
        return;
      }
      if (kind === "json" && !ctype.includes("json")) {
        setActionError(await parseBlobError(res.data));
        return;
      }
      const blob = new Blob([res.data], {
        type: kind === "json" ? "application/json" : "application/pdf",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `securedeploy-scan-${scanId}.${kind}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setActionError(getErrorMessage(e));
    }
  }

  if (loading) {
    return (
      <LoadingState
        variant="page"
        title="Loading scan report"
        subtitle="Fetching results and findings from the SecureDeploy API."
      />
    );
  }

  if (loadError || !scan) {
    return (
      <div className="mx-auto max-w-lg">
        <AlertBanner title="Unable to load this scan">
          {loadError ?? "This scan may have been removed or the link is invalid."}
        </AlertBanner>
        <div className="mt-8 text-center">
          <Link to="/" className="btn-primary inline-flex">
            Start a new scan
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-10 lg:space-y-12">
      <PageHeader
        eyebrow="Scan report"
        title={scan.repo_name}
        description={`Completed ${new Date(scan.created_at).toLocaleString()}`}
        actions={
          <>
            <button type="button" onClick={() => downloadReport("json")} className="btn-secondary">
              Download JSON
            </button>
            <button type="button" onClick={() => downloadReport("pdf")} className="btn-secondary">
              Download PDF
            </button>
            <Link to="/" className="btn-primary">
              New scan
            </Link>
          </>
        }
      />

      {actionError ? (
        <AlertBanner title="Export failed" onDismiss={() => setActionError(null)}>
          {actionError}
        </AlertBanner>
      ) : null}

      <div className="rounded-2xl border border-white/[0.06] bg-surface-900/30 p-5 sm:p-6 lg:p-8">
        <p className="text-2xs font-semibold uppercase tracking-wider text-slate-500">Source</p>
        <a
          href={scan.repo_url}
          target="_blank"
          rel="noreferrer"
          className="mt-2 block break-all text-sm font-medium text-indigo-300 transition hover:text-indigo-200"
        >
          {scan.repo_url}
        </a>
      </div>

      <div className="flex flex-col items-stretch gap-8 lg:flex-row lg:items-start lg:justify-between lg:gap-12">
        <div className="grid flex-1 grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5 lg:gap-4">
          <StatCard title="Total findings" value={scan.total_findings} accent="neutral" />
          <StatCard title="Critical" value={scan.critical_count} accent="critical" />
          <StatCard title="High" value={scan.high_count} accent="high" />
          <StatCard title="Medium" value={scan.medium_count} accent="medium" />
          <StatCard title="Low" value={scan.low_count} accent="low" />
        </div>
        <div className="flex justify-center lg:justify-end">
          <ScoreBadge score={scan.security_score} />
        </div>
      </div>

      <SeverityChart
        critical={scan.critical_count}
        high={scan.high_count}
        medium={scan.medium_count}
        low={scan.low_count}
      />

      {scan.total_findings === 0 ? (
        <AlertBanner variant="warning" title="No findings recorded">
          Static analysis did not produce any findings for this repository. That does not guarantee the project is
          risk-free — consider deeper reviews and running scanners locally in CI.
        </AlertBanner>
      ) : null}

      <section className="space-y-4">
        <div>
          <h2 className="font-display text-xl font-bold text-white sm:text-2xl">Findings</h2>
          <p className="mt-1 text-sm text-slate-500">Review each item and apply the recommended remediation.</p>
        </div>
        <FindingsTable findings={scan.findings} />
      </section>
    </div>
  );
}
