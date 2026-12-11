'use client';

import { useEffect, useState } from 'react';
import Image from 'next/image';
import { Monster } from '@/lib/types';
import { getTypeAccent } from '@/lib/gameData';

interface RosterStripProps {
  party: Monster[];
  selectedUid?: string;
  onSelect: (uid: string) => void;
  /** fixed number of slots to draw (empty ones are dashed placeholders); omit to show only the Pokémon */
  slots?: number;
}

function StripSprite({ src, name }: { src: string; name: string }) {
  const [failed, setFailed] = useState(false);
  useEffect(() => { setFailed(false); }, [src]);
  if (!src || failed) {
    return (
      <span className="absolute inset-0 flex items-center justify-center text-retro-green/60 uppercase" role="img" aria-label={name}>
        {name.slice(0, 1)}
      </span>
    );
  }
  return (
    <Image
      src={src}
      alt={name}
      fill
      className="object-contain [image-rendering:pixelated] p-0.5"
      unoptimized
      referrerPolicy="no-referrer"
      onError={() => setFailed(true)}
    />
  );
}

// Your party at a glance: six slots in one row, each with a sprite, level and HP bar. Tap one to inspect it.
export function RosterStrip({ party, selectedUid, onSelect, slots }: RosterStripProps) {
  const empty = Math.max(0, (slots ?? party.length) - party.length);
  return (
    <div className="grid grid-cols-6 gap-1.5" role="list" aria-label="Party">
      {party.map((m) => {
        const accent = getTypeAccent(m.types[0]);
        const isFainted = m.hp <= 0;
        const isSelected = m.uid === selectedUid;
        const pct = Math.max(0, Math.min(100, (m.hp / Math.max(1, m.maxHp)) * 100));

        return (
          <button
            key={m.uid}
            role="listitem"
            onClick={() => onSelect(m.uid)}
            title={`${m.name} Lv.${m.level} — ${m.hp}/${m.maxHp} HP`}
            className={`relative min-w-0 bg-retro-dark text-left transition-colors ${
              isSelected ? 'border-2 border-retro-green' : 'border border-retro-green/30 hover:border-retro-green/70'
            } ${isFainted ? 'grayscale' : ''}`}
          >
            <div className={`relative w-full aspect-square bg-retro-bg ${isFainted ? 'opacity-40' : ''}`}>
              <StripSprite src={m.portraitUrl} name={m.name} />
              <span className="absolute top-0.5 right-0.5 w-1.5 h-1.5 rounded-full" style={{ backgroundColor: accent }} />
            </div>
            <div className="h-1.5 bg-retro-green/15">
              <div className={`h-full ${pct < 25 ? 'bg-retro-alert' : 'bg-retro-green'}`} style={{ width: `${pct}%` }} />
            </div>
            <p className="flex justify-between gap-1 text-[9px] leading-tight px-0.5 py-0.5 opacity-80">
              <span className="truncate">Lv.{m.level}</span>
              {isFainted
                ? <span className="text-retro-alert shrink-0">KO</span>
                : m.status && m.status !== 'none' && <span className="uppercase shrink-0">{m.status}</span>}
            </p>
          </button>
        );
      })}
      {Array.from({ length: empty }).map((_, i) => (
        <div key={`empty-${i}`} aria-hidden className="aspect-square border border-dashed border-retro-green/20" />
      ))}
    </div>
  );
}
