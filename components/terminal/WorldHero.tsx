"use client";

import { Radar } from 'lucide-react';
import { SceneImage } from '@/components/SceneImage';
import type { JourneyState } from '@/lib/types';

interface Props {
  journey: JourneyState | null;
  onJourney: boolean;
  scanning: boolean;
  canScan: boolean;
  scanHint?: string;
  onScan: () => void;
}

/** The current place as a picture, with where you are and the main action underneath. */
export function WorldHero({ journey, onJourney, scanning, canScan, scanHint, onScan }: Props) {
  const loc = onJourney ? journey?.location : null;
  const kind = loc?.kind ?? 'route';
  const region = journey?.region ?? 'kanto';
  const badges = journey?.badge_count ?? journey?.badges.length ?? 0;

  return (
    <section aria-label="Current location" className="border-2 border-retro-green bg-retro-dark box-glow">
      <div className="relative w-full aspect-[16/9] max-h-[38dvh] overflow-hidden bg-retro-bg">
        <SceneImage kind={kind} region={region} alt={loc?.name ?? 'Current area'} />
        <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 to-transparent px-3 pt-8 pb-2">
          <p className="font-pixel text-xs sm:text-sm leading-relaxed text-white truncate">{loc?.name ?? 'Free roam'}</p>
          <p className="text-[11px] sm:text-xs uppercase tracking-widest text-white/80 truncate">
            {loc ? (loc.kind === 'town' ? 'Town' : 'Route') : 'Wild'} · {region}
          </p>
        </div>
        {onJourney && (
          <span className="absolute top-2 right-2 bg-black/70 text-white text-[11px] sm:text-xs uppercase tracking-widest px-2 py-1">
            Badges {badges}/8{journey?.complete ? ' · Champion' : ''}
          </span>
        )}
      </div>
      <div className="p-2 sm:p-3 space-y-2">
        {onJourney && journey?.objective && <p className="text-xs sm:text-sm opacity-80">🎯 {journey.objective}</p>}
        <button
          onClick={onScan}
          disabled={!canScan || scanning}
          title={scanHint}
          className="w-full bg-retro-green text-retro-bg py-3 uppercase tracking-widest text-sm sm:text-base flex items-center justify-center gap-2 hover:opacity-90 disabled:opacity-30 disabled:pointer-events-none"
        >
          <Radar size={18} className={scanning ? 'animate-spin' : ''} />
          {scanning ? 'Scanning...' : 'Explore'}
        </button>
      </div>
    </section>
  );
}
