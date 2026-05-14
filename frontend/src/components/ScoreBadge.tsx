interface Props {
  score: number;
}

function tier(score: number): { label: string; ring: string; glow: string } {
  if (score >= 90)
    return {
      label: "Excellent",
      ring: "ring-emerald-500/40",
      glow: "shadow-[0_0_40px_-8px_rgba(52,211,153,0.35)]",
    };
  if (score >= 70)
    return {
      label: "Good",
      ring: "ring-indigo-400/45",
      glow: "shadow-[0_0_40px_-8px_rgba(99,102,241,0.35)]",
    };
  if (score >= 50)
    return {
      label: "Warning",
      ring: "ring-amber-400/40",
      glow: "shadow-[0_0_36px_-8px_rgba(251,191,36,0.25)]",
    };
  return {
    label: "Critical",
    ring: "ring-rose-500/45",
    glow: "shadow-[0_0_40px_-8px_rgba(244,63,94,0.35)]",
  };
}

export default function ScoreBadge({ score }: Props) {
  const t = tier(score);
  return (
    <div
      className={`relative overflow-hidden rounded-2xl bg-gradient-to-br from-surface-800/90 to-surface-900/95 px-8 py-7 ring-1 ${t.ring} ${t.glow} sm:px-10 sm:py-8`}
    >
      <div className="pointer-events-none absolute -right-8 -top-8 h-32 w-32 rounded-full bg-indigo-500/10 blur-2xl" />
      <div className="pointer-events-none absolute -bottom-6 -left-6 h-24 w-24 rounded-full bg-blue-500/10 blur-2xl" />
      <div className="relative text-center">
        <span className="text-2xs font-semibold uppercase tracking-[0.22em] text-slate-500">
          Security score
        </span>
        <span className="mt-1 block font-display text-5xl font-bold tabular-nums text-white sm:text-6xl">
          {score}
        </span>
        <span className="mt-2 inline-flex rounded-full bg-white/[0.06] px-3 py-1 text-xs font-medium text-slate-300 ring-1 ring-white/10">
          {t.label}
        </span>
      </div>
    </div>
  );
}
