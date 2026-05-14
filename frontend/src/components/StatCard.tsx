interface Props {
  title: string;
  value: number;
  accent: "neutral" | "critical" | "high" | "medium" | "low";
}

const accentRing: Record<Props["accent"], string> = {
  neutral: "ring-slate-500/25",
  critical: "ring-rose-500/30",
  high: "ring-orange-400/30",
  medium: "ring-amber-300/30",
  low: "ring-slate-400/30",
};

export default function StatCard({ title, value, accent }: Props) {
  return (
    <div className={`card-surface rounded-xl px-4 py-3 ring-1 ${accentRing[accent]} sm:px-5 sm:py-4`}>
      <p className="text-2xs font-semibold uppercase tracking-wider text-slate-500">{title}</p>
      <p className="mt-1 font-display text-2xl font-bold tabular-nums text-white sm:text-3xl">{value}</p>
    </div>
  );
}
