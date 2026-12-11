"use client";

import { ShopScreen } from '@/components/ShopScreen';
import { MarketScreen } from '@/components/MarketScreen';

export type MarketTab = 'shop' | 'players';

const TABS: { id: MarketTab; label: string }[] = [
  { id: 'shop', label: 'Shop' },
  { id: 'players', label: 'Players' },
];

/** Poké Mart supplies and the player-to-player Pokémon market in one place. */
export function MarketHub({ tab, onTab }: { tab: MarketTab; onTab: (t: MarketTab) => void }) {
  return (
    <div className="h-full flex flex-col">
      <div role="tablist" aria-label="Market" className="flex border-b-2 border-retro-green/40 shrink-0">
        {TABS.map((t) => (
          <button
            key={t.id}
            role="tab"
            aria-selected={tab === t.id}
            onClick={() => onTab(t.id)}
            className={`flex-1 py-2.5 uppercase text-xs sm:text-sm tracking-widest transition-colors ${
              tab === t.id ? 'bg-retro-green text-retro-bg' : 'text-retro-green/70 hover:bg-retro-green/10'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div className="flex-1 min-h-0 overflow-y-auto custom-scrollbar">
        {tab === 'shop' ? <ShopScreen /> : <MarketScreen />}
      </div>
    </div>
  );
}
