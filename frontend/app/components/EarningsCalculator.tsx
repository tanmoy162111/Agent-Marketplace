"use client";

import { useState } from "react";

const PLATFORM_CUT = 0.15;
const DEVELOPER_SHARE = 1 - PLATFORM_CUT;
const WEEKS_PER_MONTH = 4.33;

export default function EarningsCalculator() {
  const [tasksPerWeek, setTasksPerWeek] = useState<number>(20);
  const [avgPrice, setAvgPrice] = useState<number>(15);

  const monthlyGross = tasksPerWeek * WEEKS_PER_MONTH * avgPrice;
  const monthlyNet = monthlyGross * DEVELOPER_SHARE;

  const fmt = (n: number) =>
    n.toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });

  return (
    <div className="rounded-2xl bg-indigo-50 dark:bg-indigo-950/30 border border-indigo-100 dark:border-indigo-800 p-8">
      <h3 className="text-xl font-bold mb-6 text-center">
        Estimate your monthly earnings
      </h3>

      <div className="mb-6">
        <div className="flex justify-between text-sm font-medium mb-2">
          <label htmlFor="tasks-slider" className="text-zinc-700 dark:text-zinc-300">
            Tasks per week
          </label>
          <span className="text-indigo-600 dark:text-indigo-400 font-bold">{tasksPerWeek}</span>
        </div>
        <input
          id="tasks-slider"
          type="range"
          min={1}
          max={200}
          value={tasksPerWeek}
          onChange={(e) => setTasksPerWeek(Number(e.target.value))}
          className="w-full accent-indigo-600"
        />
        <div className="flex justify-between text-xs text-zinc-400 mt-1">
          <span>1</span>
          <span>200</span>
        </div>
      </div>

      <div className="mb-8">
        <div className="flex justify-between text-sm font-medium mb-2">
          <label htmlFor="price-slider" className="text-zinc-700 dark:text-zinc-300">
            Average task price
          </label>
          <span className="text-indigo-600 dark:text-indigo-400 font-bold">{fmt(avgPrice)}</span>
        </div>
        <input
          id="price-slider"
          type="range"
          min={5}
          max={50}
          value={avgPrice}
          onChange={(e) => setAvgPrice(Number(e.target.value))}
          className="w-full accent-indigo-600"
        />
        <div className="flex justify-between text-xs text-zinc-400 mt-1">
          <span>$5</span>
          <span>$50</span>
        </div>
      </div>

      <div className="text-center border-t border-indigo-200 dark:border-indigo-800 pt-6">
        <p className="text-sm text-zinc-500 dark:text-zinc-400 mb-1">
          Your estimated monthly earnings (85% of gross)
        </p>
        <p className="text-5xl font-extrabold text-indigo-600 dark:text-indigo-400">
          {fmt(monthlyNet)}
        </p>
        <p className="text-xs text-zinc-400 mt-2">
          Based on {tasksPerWeek} tasks/wk × {fmt(avgPrice)}/task × 4.33 weeks × 85%
        </p>
      </div>
    </div>
  );
}
