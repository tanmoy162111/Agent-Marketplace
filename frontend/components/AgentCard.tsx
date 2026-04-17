interface Tier {
  label: string;
  price_usd: number;
  tier_key: string;
}

interface AgentCardProps {
  agent: {
    id: string;
    name: string;
    description: string;
    category: string;
    rating: number;
    reviewCount: number;
    pricing: Tier[];
  };
}

export default function AgentCard({ agent }: AgentCardProps) {
  const lowestPrice = Math.min(...agent.pricing.map((p) => p.price_usd));

  return (
    <div className="border border-gray-200 rounded-xl p-5 hover:shadow-md transition-shadow bg-white">
      <span className="text-xs font-medium text-blue-600 bg-blue-50 px-2 py-1 rounded-full">
        {agent.category}
      </span>
      <h2 className="text-lg font-semibold mt-3 mb-1">{agent.name}</h2>
      <p className="text-sm text-gray-500 mb-4 line-clamp-2">{agent.description}</p>
      <div className="flex items-center justify-between">
        <span className="text-sm text-gray-400">
          ★ {agent.rating} ({agent.reviewCount} reviews)
        </span>
        <span className="font-semibold text-gray-900">From ${lowestPrice}</span>
      </div>
      <button className="mt-4 w-full bg-gray-900 text-white py-2 rounded-lg text-sm hover:bg-gray-700 transition-colors">
        View Agent
      </button>
    </div>
  );
}
