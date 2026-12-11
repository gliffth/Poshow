"use client";

import Image from 'next/image';
import { useEffect, useMemo, useState } from 'react';
import { getPokedexCatalogue, type PokedexCatalogueEntry } from '@/lib/apiClient';
import { useGame } from '@/store/GameContext';
import { SPECIES_DB, getTypeAccent } from '@/lib/gameData';
import { PokeSprite, TypeChips } from '@/components/pvp/PokeSprite';
import { HelpCircle } from 'lucide-react';
import { Hint } from '@/components/Hint';

type Filter = 'all' | 'caught' | 'seen';

interface DexEntry {
  id: string;
  dexId: number | null;
  name: string;
  types: string[];
  spriteUrl: string;
  seen: boolean;
  caught: boolean;
}

const FILTERS: { id: Filter; label: string }[] = [
  { id: 'all', label: 'All' },
  { id: 'caught', label: 'Caught' },
  { id: 'seen', label: 'Seen' },
];

function DexSprite({ entry, dim }: { entry: DexEntry; dim: boolean }) {
  if (entry.dexId) {
    return <PokeSprite dexId={entry.dexId} species={entry.name} size="fill" className={dim ? 'grayscale brightness-[0.6]' : ''} />;
  }
  return (
    <Image
      src={entry.spriteUrl}
      alt={entry.name}
      fill
      unoptimized
      referrerPolicy="no-referrer"
      className={`object-contain [image-rendering:pixelated] p-1 ${dim ? 'grayscale brightness-[0.6]' : ''}`}
    />
  );
}

export function PokedexScreen() {
  const { state } = useGame();
  // The server knows every species; the local SPECIES_DB is only a fallback (offline / guest) so nothing shows "???".
  const [catalogue, setCatalogue] = useState<PokedexCatalogueEntry[] | null>(null);
  const [catalogueFailed, setCatalogueFailed] = useState(false);
  const [retry, setRetry] = useState(0);
  const [filter, setFilter] = useState<Filter>('all');
  const [openId, setOpenId] = useState<string | null>(null);

  useEffect(() => {
    if (!state.guestUserId) return;
    setCatalogueFailed(false);
    getPokedexCatalogue(state.guestUserId)
      .then((r) => setCatalogue(r.species))
      .catch(() => setCatalogueFailed(true));         // keep the local list, but SAY it is incomplete
  }, [state.guestUserId, retry]);

  const allSpecies: DexEntry[] = useMemo(() => (
    catalogue
      ? catalogue.map((c) => ({
          id: c.name,
          dexId: c.id,
          name: c.name,
          types: c.types,
          spriteUrl: '',
          seen: c.seen,
          caught: c.caught,
        }))
      : Object.values(SPECIES_DB).map((s) => ({
          id: s.id,
          dexId: null,
          name: s.name,
          types: s.types,
          spriteUrl: s.spriteUrl,
          seen: state.pokedex[s.id]?.seen ?? false,
          caught: state.pokedex[s.id]?.caught ?? false,
        }))
  ), [catalogue, state.pokedex]);

  const caughtCount = allSpecies.filter((s) => s.caught).length;
  const seenCount = allSpecies.filter((s) => s.seen || s.caught).length;
  const pct = allSpecies.length ? (caughtCount / allSpecies.length) * 100 : 0;
  const shown = allSpecies.filter((s) => filter === 'all' || (filter === 'caught' ? s.caught : s.seen || s.caught));
  const open = allSpecies.find((s) => s.id === openId && (s.seen || s.caught));

  return (
    <div className="w-full max-w-5xl mx-auto p-3 sm:p-6 lg:p-10">
      <div className="mb-4 border-b-2 border-retro-green pb-3">
        <h1 className="font-pixel text-base sm:text-lg leading-relaxed mb-2">Pokédex</h1>
        <p className="text-retro-green/70 text-sm">
          {caughtCount} CAUGHT · {seenCount} SEEN · {allSpecies.length} SPECIES{!catalogue && state.guestUserId ? ' (LOCAL LIST)' : ''} <Hint term="dex-seen" />
        </p>
        <div className="h-2 bg-retro-green/15 mt-2" role="progressbar" aria-valuenow={Math.round(pct)} aria-valuemin={0} aria-valuemax={100}>
          <div className="h-full bg-retro-green" style={{ width: `${pct}%` }} />
        </div>
        {catalogueFailed && (
          <p className="mt-2 text-xs text-retro-alert">
            The full Pokédex couldn&apos;t be loaded, so this is the short offline list and the totals are not your real
            progress.{' '}
            <button className="underline" onClick={() => setRetry((n) => n + 1)}>Retry</button>
          </p>
        )}
      </div>

      <div role="tablist" aria-label="Filter" className="flex border-b-2 border-retro-green/40 mb-4">
        {FILTERS.map((f) => (
          <button
            key={f.id}
            role="tab"
            aria-selected={filter === f.id}
            onClick={() => setFilter(f.id)}
            className={`flex-1 py-2 uppercase text-xs tracking-widest transition-colors ${
              filter === f.id ? 'bg-retro-green text-retro-bg' : 'text-retro-green/70 hover:bg-retro-green/10'
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {open && (
        <section aria-label={open.name} className="border-2 border-retro-green bg-retro-dark box-glow mb-4 flex items-center gap-3 p-3">
          <div className="relative w-24 h-24 sm:w-32 sm:h-32 shrink-0 bg-retro-bg" style={{ backgroundImage: `linear-gradient(180deg, ${getTypeAccent(open.types[0])}33, transparent)` }}>
            <DexSprite entry={open} dim={!open.caught} />
          </div>
          <div className="min-w-0 space-y-1.5">
            {open.dexId != null && <p className="text-xs opacity-60">#{String(open.dexId).padStart(4, '0')}</p>}
            <p className="font-pixel text-xs sm:text-sm leading-relaxed truncate uppercase">{open.name}</p>
            <TypeChips types={open.types} />
            <p className="text-xs uppercase tracking-widest opacity-70">{open.caught ? 'Caught' : 'Seen'}</p>
          </div>
        </section>
      )}

      {shown.length === 0 && <p className="opacity-60 text-sm">Nothing here yet.</p>}

      <div className="grid grid-cols-3 sm:grid-cols-4 md:grid-cols-5 lg:grid-cols-6 gap-2 sm:gap-3">
        {shown.map((species) => {
          const seen = species.seen || species.caught;
          const caught = species.caught;
          const accent = getTypeAccent(species.types[0]);

          return (
            <button
              key={species.id}
              disabled={!seen}
              onClick={() => setOpenId(species.id === openId ? null : species.id)}
              aria-pressed={species.id === openId}
              className={`relative border p-1.5 bg-retro-dark text-left disabled:cursor-default ${
                species.id === openId ? 'border-2 border-retro-green' : caught ? 'border-retro-green/70' : 'border-retro-green/30'
              }`}
            >
              <div className="relative w-full aspect-square bg-retro-bg overflow-hidden" style={seen ? { backgroundImage: `linear-gradient(180deg, ${accent}22, transparent)` } : undefined}>
                {seen ? (
                  <DexSprite entry={species} dim={!caught} />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-retro-green/30">
                    <HelpCircle size={28} />
                  </div>
                )}
                {caught && <span className="absolute top-0.5 right-0.5 w-2 h-2 rounded-full bg-retro-green" aria-label="Caught" />}
              </div>
              <p className="uppercase tracking-wide text-[11px] sm:text-xs truncate mt-1">{seen ? species.name : '???'}</p>
              {species.dexId != null && <p className="text-[10px] opacity-50">#{String(species.dexId).padStart(4, '0')}</p>}
            </button>
          );
        })}
      </div>
    </div>
  );
}
