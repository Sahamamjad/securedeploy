import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

interface Props {
  critical: number;
  high: number;
  medium: number;
  low: number;
}

export default function SeverityChart({ critical, high, medium, low }: Props) {
  const data = [
    { name: "Critical", count: critical, fill: "#f43f5e" },
    { name: "High", count: high, fill: "#fb923c" },
    { name: "Medium", count: medium, fill: "#facc15" },
    { name: "Low", count: low, fill: "#94a3b8" },
  ];

  return (
    <div className="card-surface p-5 sm:p-6">
      <h3 className="font-display text-lg font-semibold text-white">Findings by severity</h3>
      <p className="mt-1 text-sm text-slate-500">Distribution across severity levels for this scan.</p>
      <div className="mt-6 h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" vertical={false} />
            <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 12 }} axisLine={{ stroke: "rgba(148,163,184,0.2)" }} />
            <YAxis allowDecimals={false} tick={{ fill: "#94a3b8", fontSize: 12 }} axisLine={false} />
            <Tooltip
              cursor={{ fill: "rgba(99,102,241,0.08)" }}
              contentStyle={{
                background: "#0c0f18",
                border: "1px solid rgba(255,255,255,0.08)",
                borderRadius: "12px",
                color: "#e2e8f0",
              }}
            />
            <Bar dataKey="count" radius={[6, 6, 0, 0]}>
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.fill} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
