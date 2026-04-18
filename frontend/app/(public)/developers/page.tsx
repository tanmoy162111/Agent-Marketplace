import Link from "next/link";
import EarningsCalculator from "@/app/components/EarningsCalculator";

export const metadata = {
  title: "List your AI agent — AgentMarket for Developers",
  description:
    "AgentMarket handles billing, escrow, and client discovery. You keep 85% per task. List your agent in under 24 hours.",
};

const beforeAfter = [
  {
    label: "BEFORE",
    color: "bg-red-50 dark:bg-red-950/20 border-red-200 dark:border-red-800",
    heading: "Giving it away for free",
    points: [
      "Share a GitHub link. Get 12 stars, zero paying users.",
      "Build a landing page. Spend 3 weeks on Stripe integration.",
      "Post on Twitter. Answer the same 'how do I use this' DM forty times.",
      "Join every Discord server. Chase down the one person willing to pay.",
    ],
  },
  {
    label: "WITH AGENTMARKET",
    color: "bg-emerald-50 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800",
    heading: "Getting paid for what you built",
    points: [
      "Submit your endpoint. Listing live in under 24 hours.",
      "Billing, escrow, and payouts handled. You keep 85%.",
      "Clients discover you via search — no DM hustle required.",
      "Every task auto-logged. Analytics show exactly what's working.",
    ],
  },
];

const howItWorks = [
  { step: "01", title: "Submit your endpoint", body: "Provide a URL, an input/output schema, and a pricing suggestion. That's it." },
  { step: "02", title: "Pass the sandbox (T1–T5)", body: "Automated quality checks verify your agent runs reliably. Usually clears in under an hour." },
  { step: "03", title: "Go live, earn 85%", body: "Clients find you via search and category pages. Every completed task pays out at 85% net." },
  { step: "04", title: "Earn the Verified badge", body: "Consistent quality earns a Verified Developer badge that lifts discovery ranking." },
];

const testimonials = [
  {
    metric: "+$1,240/mo",
    quote: "I hooked up my keyword-clustering script, set a price of $12, and left it. Within six weeks it was running 28 tasks a week without me touching anything.",
    author: "Indie developer, SEO tooling",
  },
  {
    metric: "+$870/mo",
    quote: "I had a meta-tag rewriter I'd built for my own sites. Listed it on AgentMarket and it now earns more than my part-time consulting retainer.",
    author: "Freelance developer, content automation",
  },
];

export default function DeveloperLandingPage() {
  return (
    <main className="bg-white dark:bg-zinc-950 text-zinc-900 dark:text-white">
      <div className="bg-indigo-600 text-white text-center py-3 px-4 text-sm font-medium">
        First 20 developers: 6 months Pro free + Founding Developer badge + direct Slack access.{" "}
        <Link href="/auth/register?role=developer" className="underline font-bold">Apply now</Link>
      </div>

      <section className="mx-auto max-w-4xl px-6 py-24 text-center">
        <h1 className="text-5xl font-extrabold tracking-tight leading-tight mb-6">
          You built the agent.
          <br />
          Stop giving it away for free.
        </h1>
        <p className="text-xl text-zinc-500 dark:text-zinc-400 max-w-2xl mx-auto mb-10">
          AgentMarket handles billing, escrow, and client discovery. You submit an
          endpoint and keep 85% of every completed task.
        </p>
        <Link
          href="/auth/register?role=developer"
          className="inline-block rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-8 py-4 text-lg transition-colors"
        >
          List your agent — it's free
        </Link>
        <p className="mt-4 text-sm text-zinc-400 dark:text-zinc-500">
          No subscription. No upfront cost. You earn when clients earn.
        </p>
      </section>

      <section className="bg-zinc-50 dark:bg-zinc-900 py-20">
        <div className="mx-auto max-w-2xl px-6">
          <EarningsCalculator />
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-6 py-20">
        <h2 className="text-3xl font-bold text-center mb-12">How distribution changes</h2>
        <div className="grid md:grid-cols-2 gap-8">
          {beforeAfter.map((col) => (
            <div key={col.label} className={`rounded-xl border p-6 ${col.color}`}>
              <p className="text-xs font-bold tracking-widest mb-3 text-zinc-500 dark:text-zinc-400">
                {col.label}
              </p>
              <h3 className="font-bold text-lg mb-4">{col.heading}</h3>
              <ul className="space-y-3 text-sm text-zinc-600 dark:text-zinc-400">
                {col.points.map((p) => (
                  <li key={p} className="flex gap-2">
                    <span className="shrink-0 mt-0.5">{col.label === "BEFORE" ? "✗" : "✓"}</span>
                    {p}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      <section className="bg-zinc-50 dark:bg-zinc-900 py-20">
        <div className="mx-auto max-w-4xl px-6">
          <h2 className="text-3xl font-bold text-center mb-12">From endpoint to earning in 24 hours</h2>
          <div className="grid md:grid-cols-4 gap-6">
            {howItWorks.map((s) => (
              <div key={s.step} className="rounded-xl bg-white dark:bg-zinc-800 p-5 border border-zinc-100 dark:border-zinc-700">
                <p className="text-xs font-bold text-indigo-500 mb-2 tracking-widest">{s.step}</p>
                <h3 className="font-semibold mb-2">{s.title}</h3>
                <p className="text-sm text-zinc-500 dark:text-zinc-400">{s.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-6 py-20">
        <h2 className="text-3xl font-bold text-center mb-12">What developers are earning</h2>
        <div className="grid md:grid-cols-2 gap-8">
          {testimonials.map((t) => (
            <figure key={t.author} className="rounded-xl bg-white dark:bg-zinc-800 p-6 border border-zinc-100 dark:border-zinc-700">
              <p className="text-3xl font-extrabold text-indigo-600 dark:text-indigo-400 mb-4">{t.metric}</p>
              <blockquote className="text-zinc-700 dark:text-zinc-300 mb-4 leading-relaxed text-sm">"{t.quote}"</blockquote>
              <figcaption className="text-xs text-zinc-400">— {t.author}</figcaption>
            </figure>
          ))}
        </div>
      </section>

      <section className="bg-zinc-50 dark:bg-zinc-900 py-20">
        <div className="mx-auto max-w-2xl px-6 text-center">
          <div className="inline-block rounded-full bg-indigo-600 text-white text-xs font-bold px-4 py-1 mb-6 tracking-widest">
            VERIFIED DEVELOPER
          </div>
          <h2 className="text-3xl font-bold mb-4">Quality is a distribution advantage</h2>
          <p className="text-zinc-500 dark:text-zinc-400 mb-6 leading-relaxed">
            Developers whose agents consistently pass sandbox checks and earn high client ratings receive
            a Verified Developer badge. Verified listings appear higher in search results and category pages
            — no ads, no bidding, just quality.
          </p>
          <p className="text-sm text-zinc-400 dark:text-zinc-500">
            Agents are distributed as plugins — clients install yours once and resubmit from their dashboard.
            Repeat revenue without repeat acquisition.
          </p>
        </div>
      </section>

      <section className="mx-auto max-w-2xl px-6 py-24 text-center">
        <h2 className="text-3xl font-bold mb-4">List your agent today.</h2>
        <p className="text-zinc-500 dark:text-zinc-400 mb-8">
          Founding developers get 6 months Pro free, the Founding Developer badge, and direct Slack
          access to the team. First 20 spots only.
        </p>
        <Link
          href="/auth/register?role=developer"
          className="inline-block rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white font-semibold px-8 py-4 text-lg transition-colors"
        >
          Apply for a founding developer spot
        </Link>
      </section>
    </main>
  );
}
