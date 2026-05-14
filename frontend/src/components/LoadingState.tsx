interface Props {
  variant?: "page" | "embedded" | "fullscreen";
  title?: string;
  subtitle?: string;
}

export default function LoadingState({
  variant = "embedded",
  title = "Loading",
  subtitle = "Scanning repository. This may take a few moments...",
}: Props) {
  const padding =
    variant === "fullscreen"
      ? "min-h-[60vh] py-24"
      : variant === "page"
        ? "min-h-[50vh] py-20"
        : "py-16";

  return (
    <div
      className={`card-surface-elevated flex flex-col items-center justify-center gap-8 px-8 ${padding}`}
      role="status"
      aria-live="polite"
      aria-busy="true"
    >
      <div className="relative">
        <div className="absolute inset-0 animate-pulse-ring rounded-full bg-indigo-500/20" />
        <div className="relative flex h-16 w-16 items-center justify-center rounded-2xl bg-surface-900/80 ring-1 ring-indigo-500/30">
          <div
            className="h-9 w-9 animate-spin-slow rounded-full border-2 border-indigo-500/20 border-t-indigo-400"
            aria-hidden
          />
        </div>
      </div>
      <div className="max-w-md text-center">
        <p className="font-display text-lg font-semibold text-white">{title}</p>
        <p className="mt-2 text-sm leading-relaxed text-slate-400">{subtitle}</p>
      </div>
      <div className="flex gap-1.5" aria-hidden>
        {[0, 1, 2, 3, 4].map((i) => (
          <span
            key={i}
            className="h-1.5 w-1.5 rounded-full bg-indigo-500/40"
            style={{ animationDelay: `${i * 120}ms` }}
          />
        ))}
      </div>
    </div>
  );
}
