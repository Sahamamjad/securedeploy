import type { ReactNode } from "react";

interface Props {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
}

export default function PageHeader({ eyebrow, title, description, actions }: Props) {
  return (
    <div className="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
      <div className="max-w-3xl">
        {eyebrow ? (
          <p className="text-2xs font-semibold uppercase tracking-[0.2em] text-indigo-400/90">{eyebrow}</p>
        ) : null}
        <h1 className="mt-2 font-display text-3xl font-bold tracking-tight text-white sm:text-4xl">{title}</h1>
        {description ? <p className="mt-3 text-sm text-slate-500 sm:text-base">{description}</p> : null}
      </div>
      {actions ? <div className="flex flex-wrap items-center gap-3">{actions}</div> : null}
    </div>
  );
}
