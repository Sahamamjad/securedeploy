import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, getErrorMessage } from "@/api/client";
import type { Scan } from "@/types/scan";
import AlertBanner from "@/components/AlertBanner";
import LoadingState from "@/components/LoadingState";

export default function ScanForm() {
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    const trimmed = url.trim();
    if (!trimmed) {
      setError("Enter a GitHub repository URL.");
      return;
    }
    setLoading(true);
    try {
      const { data } = await api.post<Scan>("/api/scans", { repo_url: trimmed });
      navigate(`/dashboard/${data.id}`);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <LoadingState
        variant="page"
        title="Scanning repository"
        subtitle="Scanning repository. This may take a few moments..."
      />
    );
  }

  return (
    <form
      onSubmit={onSubmit}
      className="card-surface-elevated mx-auto max-w-3xl p-6 sm:p-8"
      noValidate
    >
      <div className="mb-6">
        <h2 className="font-display text-lg font-semibold text-white sm:text-xl">New repository scan</h2>
        <p className="mt-1 text-sm text-slate-500">
          Paste a public <span className="text-slate-400">https://github.com/</span> URL. Only static analysis is
          performed.
        </p>
      </div>

      <label htmlFor="repo-url" className="sr-only">
        GitHub repository URL
      </label>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-stretch">
        <input
          id="repo-url"
          type="url"
          name="repo-url"
          autoComplete="url"
          placeholder="https://github.com/organization/repository"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          className="input-saas sm:min-w-0 sm:flex-1"
        />
        <button type="submit" className="btn-primary shrink-0 sm:w-auto">
          Start Security Scan
        </button>
      </div>

      {error ? (
        <div className="mt-5">
          <AlertBanner title="Scan could not be completed" onDismiss={() => setError(null)}>
            {error}
          </AlertBanner>
        </div>
      ) : null}
    </form>
  );
}
