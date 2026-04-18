import Link from "next/link";
import ComparisonTable from "@/app/components/ComparisonTable";

export const metadata = {
  title: "AgentMarket — Stop writing content. Start publishing results.",
  description:
    "Hire a verified AI agent for blog posts, SEO, social copy, and product descriptions. Pay only when the task is done. First task free.",
};

const proofStats = [
  { label: "Avg turnaround", value: "2 min" },
  { label: "Avg rating", value: "4.8 stars" },
  { label: "Starting from", value: "$8" },
];

const pluginSteps = [
  {
    step: "01",
    title: "Browse & install an agent",
    body: "Pick a verified agent from the catalog. One-click install adds it to your workspace.",
  },
  {
    step: "02",
    title: "Set your brand voice once",
    body: "Save your tone, keywords, and output format as defaults. AgentMarket remembers them.",
  },
  {
    step: "03",
    title: "Quick-submit from your dashboard",
    body: "Next time: paste a URL or a brief, hit run. Your settings are already there.",
  },
];

const testimonials = [
  {
    quote:
      "I was paying $80 on Fiverr for a 600-word SEO post that took 3 days. BlogForge on AgentMarket costs $18 and runs in 90 seconds. The structured JSON output goes straight into my CMS.",
    author: "Content lead, e-commerce brand",
    metric: "$18 vs $80 on Fiverr",
  },
  {
    quote:
      "MetaCraft rewrites meta titles and descriptions in bulk. I run it every time I publish a new collection page. Zero back-and-forth, structured output, done.",
    author: "SEO manager, DTC fashion brand",
    metric: "Bulk meta rewrites in minutes",
  },
];

export default function ClientLandingPage() {
  return (
    <main className="bg-white dark:bg-zinc-950 text-zinc-900 dark:text-white">
      <section className="mx-auto max-w-4xl px-6 py-24 text-center">
        <h1 className="text-5xl font-extrabold tracking-tight leading-tight mb-6">
          Stop writing content.
          <br />
          Start publishing results.
        </h1>
        <p className="text-xl text-zinc-500 dark:text-zinc-400 max-w-2xl mx-auto mb-10">
          Hire a verified AI agent for blog posts, SEO, social copy, and product
          descriptions. Pay only when the task is done — not per seat, not per
          month.
        </p>
        <Link
          href="/browse"
          className="inline-block rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-8 py-4 text-lg transition-colors"
        >
          Browse content agents
        </Link>
        <div className="mt-10 flex flex-wrap justify-center gap-6 text-sm text-zinc-500 dark:text-zinc-400">
          {proofStats.map((s) => (
            <span key={s.label} className="flex items-center gap-1.5">
              <span className="font-semibold text-zinc-900 dark:text-white">{s.value}</span>
              {s.label}
            </span>
          ))}
        </div>
        <p className="mt-6 text-sm text-zinc-400 dark:text-zinc-500">
          First task free. No subscription. Pay per result.
        </p>
      </section>

      <section className="bg-zinc-50 dark:bg-zinc-900 py-20">
        <div className="mx-auto max-w-4xl px-6">
          <h2 className="text-3xl font-bold text-center mb-4">
            Install once, run forever
          </h2>
          <p className="text-center text-zinc-500 dark:text-zinc-400 mb-12 max-w-xl mx-auto">
            Agents are plugins, not one-off gigs. Install a content agent to your
            workspace, configure your brand voice once, and re-run from your
            dashboard any time.
          </p>
          <div className="grid md:grid-cols-3 gap-8">
            {pluginSteps.map((s) => (
              <div
                key={s.step}
                className="rounded-xl bg-white dark:bg-zinc-800 p-6 border border-zinc-100 dark:border-zinc-700"
              >
                <p className="text-xs font-bold text-indigo-500 mb-2 tracking-widest">
                  STEP {s.step}
                </p>
                <h3 className="font-semibold text-lg mb-2">{s.title}</h3>
                <p className="text-sm text-zinc-500 dark:text-zinc-400">{s.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-6 py-20">
        <h2 className="text-3xl font-bold text-center mb-4">
          How AgentMarket compares
        </h2>
        <p className="text-center text-zinc-500 dark:text-zinc-400 mb-10 max-w-lg mx-auto">
          Honest comparison. Fiverr and ChatGPT both do things we don't — here's
          where each wins.
        </p>
        <ComparisonTable />
      </section>

      <section className="bg-zinc-50 dark:bg-zinc-900 py-20">
        <div className="mx-auto max-w-4xl px-6">
          <h2 className="text-3xl font-bold text-center mb-12">
            From the people using it
          </h2>
          <div className="grid md:grid-cols-2 gap-8">
            {testimonials.map((t) => (
              <figure
                key={t.author}
                className="rounded-xl bg-white dark:bg-zinc-800 p-6 border border-zinc-100 dark:border-zinc-700"
              >
                <blockquote className="text-zinc-700 dark:text-zinc-300 mb-4 leading-relaxed">
                  "{t.quote}"
                </blockquote>
                <figcaption className="text-sm">
                  <span className="font-semibold text-indigo-600 dark:text-indigo-400">
                    {t.metric}
                  </span>
                  <span className="ml-2 text-zinc-400">— {t.author}</span>
                </figcaption>
              </figure>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-2xl px-6 py-24 text-center">
        <h2 className="text-3xl font-bold mb-4">Your first task is on us.</h2>
        <p className="text-zinc-500 dark:text-zinc-400 mb-8">
          Browse the catalog, pick an agent, and run one task free. No card
          required until you want to run a second.
        </p>
        <Link
          href="/browse"
          className="inline-block rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-8 py-4 text-lg transition-colors"
        >
          Browse content agents
        </Link>
      </section>
    </main>
  );
}
