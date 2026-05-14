import type { Finding } from "@/types/scan";
import { severityDotClass } from "@/lib/severity";

interface Props {
  findings: Finding[];
}

export default function FindingsTable({ findings }: Props) {
  if (!findings.length) {
    return <p className="text-sm text-slate-500">No rows to display.</p>;
  }

  return (
    <div className="card-surface overflow-hidden">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-white/[0.06] text-left text-sm">
          <thead className="bg-surface-900/80">
            <tr>
              <th className="px-4 py-3 text-2xs font-semibold uppercase tracking-wider text-slate-500 sm:px-6">
                Severity
              </th>
              <th className="px-4 py-3 text-2xs font-semibold uppercase tracking-wider text-slate-500 sm:px-6">Tool</th>
              <th className="px-4 py-3 text-2xs font-semibold uppercase tracking-wider text-slate-500 sm:px-6">Title</th>
              <th className="px-4 py-3 text-2xs font-semibold uppercase tracking-wider text-slate-500 sm:px-6">File</th>
              <th className="px-4 py-3 text-2xs font-semibold uppercase tracking-wider text-slate-500 sm:px-6">Line</th>
              <th className="px-4 py-3 text-2xs font-semibold uppercase tracking-wider text-slate-500 sm:px-6">
                Recommendation
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[0.04]">
            {findings.map((f) => (
              <tr key={f.id} className="align-top hover:bg-white/[0.02]">
                <td className="whitespace-nowrap px-4 py-4 sm:px-6">
                  <span className="inline-flex items-center gap-2 text-xs font-medium text-slate-200">
                    <span className={`h-2 w-2 rounded-full ${severityDotClass(f.severity)}`} />
                    {f.severity}
                  </span>
                </td>
                <td className="whitespace-nowrap px-4 py-4 text-slate-300 sm:px-6">{f.tool}</td>
                <td className="max-w-xs px-4 py-4 text-slate-200 sm:px-6">
                  <p className="font-medium">{f.title}</p>
                  <p className="mt-1 text-xs text-slate-500">{f.description}</p>
                </td>
                <td className="max-w-[200px] truncate px-4 py-4 font-mono text-2xs text-slate-400 sm:px-6">
                  {f.file_path || "—"}
                </td>
                <td className="whitespace-nowrap px-4 py-4 tabular-nums text-slate-400 sm:px-6">
                  {f.line_number ?? "—"}
                </td>
                <td className="max-w-md px-4 py-4 text-xs text-slate-400 sm:px-6">{f.recommendation}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
