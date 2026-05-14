import ScanForm from "@/components/ScanForm";
import AlertBanner from "@/components/AlertBanner";

const features = [
  {
    title: "Secret Detection",
    body: "Gitleaks when available, plus a hardened regex fallback. Values are never shown in clear text.",
  },
  {
    title: "Static Code Analysis",
    body: "Python review with Bandit when `.py` files exist — your code is never executed by SecureDeploy.",
  },
  {
    title: "Dependency Checks",
    body: "Requirements hygiene and pip-audit integration when installed to flag known vulnerable packages.",
  },
  {
    title: "Dockerfile Security",
    body: "Static checks for root users, floating tags, broad COPY patterns, sensitive ports, and more.",
  },
  {
    title: "Security Score",
    body: "A single 0–100 score with severity-weighted deductions so stakeholders can compare repositories quickly.",
  },
  {
    title: "Exportable Reports",
    body: "Download JSON for pipelines or PDF summaries for security reviews and compliance evidence.",
  },
];

export default function Home() {
  return (
    <div className="space-y-20 lg:space-y-28">
      <section className="mx-auto max-w-4xl text-center">
        <p className="text-xs font-semibold uppercase tracking-[0.28em] text-indigo-400/90">DevSecOps platform</p>
        <h1 className="mt-5 font-display text-4xl font-bold tracking-tight text-white sm:text-5xl lg:text-6xl">
          SecureDeploy
        </h1>
        <p className="mx-auto mt-5 max-w-2xl text-lg font-medium text-slate-300 sm:text-xl">
          DevSecOps Security Scanner for GitHub Repositories
        </p>
        <p className="mx-auto mt-6 max-w-2xl text-base leading-relaxed text-slate-500">
          Scan public GitHub repositories for secrets, insecure code patterns, dependency risks, and Dockerfile
          misconfigurations before deployment.
        </p>

        <div className="mx-auto mt-10 max-w-2xl text-left">
          <AlertBanner variant="warning" title="Authorized use only">
            Only scan repositories you own or have permission to analyze.
          </AlertBanner>
        </div>
      </section>

      <ScanForm />

      <section>
        <div className="mx-auto mb-10 max-w-2xl text-center">
          <h2 className="font-display text-2xl font-bold tracking-tight text-white sm:text-3xl">Platform capabilities</h2>
          <p className="mt-3 text-sm text-slate-500 sm:text-base">
            Everything you need for a quick pre-deployment security snapshot — in one dashboard.
          </p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <article
              key={f.title}
              className="card-surface group p-6 transition duration-300 hover:border-indigo-500/25 hover:shadow-glow-sm sm:p-7"
            >
              <div className="mb-4 h-px w-10 rounded-full bg-gradient-to-r from-indigo-500 to-blue-500 opacity-80 transition group-hover:w-14" />
              <h3 className="font-display text-lg font-semibold text-white">{f.title}</h3>
              <p className="mt-3 text-sm leading-relaxed text-slate-500">{f.body}</p>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
