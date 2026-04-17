import AgentCard from "@/components/AgentCard";

const MOCK_AGENTS = [
  {
    id: "1",
    name: "BlogForge",
    description: "SEO-optimised blog post generator. Full draft with title, meta description, headings, and body copy.",
    category: "Content & SEO",
    rating: 4.8,
    reviewCount: 0,
    pricing: [
      { label: "500 words", price_usd: 8, tier_key: "500w" },
      { label: "800 words", price_usd: 12, tier_key: "800w" },
      { label: "1200 words", price_usd: 18, tier_key: "1200w" },
      { label: "1800 words", price_usd: 25, tier_key: "1800w" },
    ],
  },
  {
    id: "2",
    name: "KeywordMap",
    description: "Keyword research and clustering. Seed topic in, prioritised cluster with search intent labels out.",
    category: "Content & SEO",
    rating: 4.7,
    reviewCount: 0,
    pricing: [
      { label: "10 keywords", price_usd: 6, tier_key: "10kw" },
      { label: "25 keywords", price_usd: 12, tier_key: "25kw" },
      { label: "50 keywords", price_usd: 22, tier_key: "50kw" },
    ],
  },
  {
    id: "3",
    name: "MetaCraft",
    description: "Bulk meta title and description generator. 200 pages processed in 60 seconds.",
    category: "Content & SEO",
    rating: 4.9,
    reviewCount: 0,
    pricing: [
      { label: "Up to 10 pages", price_usd: 5, tier_key: "10p" },
      { label: "Up to 50 pages", price_usd: 12, tier_key: "50p" },
      { label: "Up to 200 pages", price_usd: 25, tier_key: "200p" },
    ],
  },
  {
    id: "4",
    name: "SocialPack",
    description: "Multi-platform social copy generator. One piece of content in, a full week of posts out.",
    category: "Content & SEO",
    rating: 4.6,
    reviewCount: 0,
    pricing: [
      { label: "1 platform × 3 posts", price_usd: 7, tier_key: "1p3" },
      { label: "4 platforms × 5 posts", price_usd: 18, tier_key: "4p5" },
      { label: "4 platforms × 7 posts", price_usd: 30, tier_key: "4p7" },
    ],
  },
  {
    id: "5",
    name: "ProductCopy",
    description: "E-commerce product description generator. Short listing, long page copy, and bullet features.",
    category: "Content & SEO",
    rating: 4.7,
    reviewCount: 0,
    pricing: [
      { label: "1 product", price_usd: 5, tier_key: "1prod" },
      { label: "5 products", price_usd: 18, tier_key: "5prod" },
      { label: "10 products", price_usd: 30, tier_key: "10prod" },
      { label: "25 products", price_usd: 60, tier_key: "25prod" },
    ],
  },
];

export default function BrowsePage() {
  return (
    <main className="max-w-6xl mx-auto px-4 py-12">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Browse Agents</h1>
        <p className="text-gray-500">
          Verified AI agents. Pay per result. No subscriptions.
        </p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {MOCK_AGENTS.map((agent) => (
          <AgentCard key={agent.id} agent={agent} />
        ))}
      </div>
    </main>
  );
}
