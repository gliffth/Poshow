"use client";

import type { ServerPokemon } from '@/lib/apiClient';
import { PokeSprite } from '@/components/pvp/PokeSprite';
import { getTypeAccent } from '@/lib/gameData';

interface Props {
  mon: ServerPokemon;
  selected?: boolean;
  showName?: boolean;
  onSelect: (id: string) => void;
}

/** One Pokémon as a square card: sprite, HP bar, level and a KO / status marker. */
export function MonTile({ mon, selected = false, showName = false, onSelect }: Props) {
  const pct = Math.max(0, Math.min(100, (mon.current_hp / Math.max(1, mon.max_hp)) * 100));
  const accent = getTypeAccent(mon.types[0]);
  const status = mon.status && mon.status !== 'none' ? mon.status : null;
  const name = mon.nickname || mon.species_name;

  return (
    <button
      role="listitem"
      onClick={() => onSelect(mon.id)}
      title={`${name} Lv.${mon.level} — ${mon.current_hp}/${mon.max_hp} HP`}
      className={`relative min-w-0 bg-retro-dark text-left transition-colors ${
        selected ? 'border-2 border-retro-green' : 'border border-retro-green/30 hover:border-retro-green/70'
      }`}
    >
      <div className="relative w-full aspect-square bg-retro-bg p-0.5" style={{ backgroundImage: `linear-gradient(180deg, ${accent}22, transparent)` }}>
        <PokeSprite dexId={mon.pokedex_id} species={mon.species_name} size="fill" fainted={mon.is_fainted} />
        {mon.is_shiny && <span className="absolute top-0.5 left-0.5 text-[10px] leading-none" aria-label="Shiny">★</span>}
        {mon.held_item && <span className="absolute bottom-0.5 right-0.5 w-1.5 h-1.5 bg-retro-green" aria-label="Holding an item" />}
      </div>
      <div className="h-1.5 bg-retro-green/15">
        <div className={`h-full ${pct < 25 ? 'bg-retro-alert' : 'bg-retro-green'}`} style={{ width: `${pct}%` }} />
      </div>
      <p className="flex justify-between gap-1 text-[9px] sm:text-[10px] leading-tight px-0.5 py-0.5 opacity-90">
        <span className="truncate">{showName ? name : `Lv.${mon.level}`}</span>
        {mon.is_fainted
          ? <span className="text-retro-alert shrink-0">KO</span>
          : status && <span className="uppercase shrink-0">{status}</span>}
      </p>
    </button>
  );
}
