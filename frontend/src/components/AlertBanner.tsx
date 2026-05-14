import type { ReactNode } from "react";

interface Props {
  title: string;
  children: ReactNode;
  variant?: "default" | "warning";
  onDismiss?: () => void;
}

export default function AlertBanner({ title, children, variant = "default", onDismiss }: Props) {
  const border =
    variant === "warning"
      ? "border-amber-500/25 bg-amber-500/[0.06]"
      : "border-rose-500/20 bg-rose-500/[0.05]";

  return (
    <div className={`rounded-xl border px-4 py-3 sm:px-5 sm:py-4 ${border}`}>
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-sm font-semibold text-white">{title}</p>
          <div className="mt-1 text-sm leading-relaxed text-slate-400">{children}</div>
        </div>
        {onDismiss ? (
          <button
            type="button"
            onClick={onDismiss}
            className="shrink-0 rounded-lg px-2 py-1 text-xs font-medium text-slate-400 transition hover:bg-white/[0.06] hover:text-white"
          >
            Dismiss
          </button>
        ) : null}
      </div>
    </div>
  );
}
