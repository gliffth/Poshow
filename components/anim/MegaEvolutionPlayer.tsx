"use client";

import { useEffect, useRef, useState } from 'react';
import { sfx } from '@/lib/sound';

const sprite = (name: string) =>
  `https://play.pokemonshowdown.com/sprites/ani/${name.toLowerCase().replace(/[^a-z0-9]/g, '')}.gif`;

type Phase = 'ask' | 'charge' | 'flash' | 'reveal';

/**
 * A preview of Mega Evolution: the game has no Mega Evolution yet, so this exists to design and judge the moment
 * before it is built. The base form glows, rings of energy pulse out, a white flash, then the Mega form appears.
 * `megaSprite` is the sprite name to show afterwards (defaults to the base species with a colour shift).
 */
export function MegaEvolutionPlayer({ species, megaSprite, nickname, strobe, resetKey, onClose, autoStart = false }:
  { species: string; megaSprite?: string; nickname: string; strobe: boolean; resetKey: string | number; onClose: () => void; autoStart?: boolean }) {
  const [phase, setPhase] = useState<Phase>('ask');
  const timers = useRef<ReturnType<typeof setTimeout>[]>([]);
  const later = (ms: number, fn: () => void) => { timers.current.push(setTimeout(fn, ms)); };

  function start() {
    sfx.menuSelect();
    setPhase('charge');
    later(strobe ? 2200 : 1000, () => {
      setPhase('flash'); sfx.coin();
      later(strobe ? 700 : 300, () => setPhase('reveal'));
    });
  }

  useEffect(() => {
    setPhase('ask');
    if (autoStart) later(50, start);
    return () => { timers.current.forEach(clearTimeout); timers.current = []; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [resetKey]);

  const name = species.charAt(0).toUpperCase() + species.slice(1);
  const btn = 'border-2 border-retro-green px-5 py-2 uppercase tracking-widest text-sm hover:bg-retro-green hover:text-retro-bg';
  return (
    <div className="relative w-full h-full min-h-[24rem] bg-black/90 overflow-hidden flex flex-col items-center justify-center p-4 text-retro-green">
      {phase === 'flash' && <div className="absolute inset-0 bg-white evo-flash pointer-events-none" />}
      <div className="relative w-56 h-56 flex items-center justify-center">
        {phase === 'charge' && strobe && [0, 0.37, 0.74].map((d) => (
          <span key={d} className="mega-ring absolute w-40 h-40" style={{ animationDelay: `${d}s` }} />
        ))}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={sprite(phase === 'reveal' && megaSprite ? megaSprite : species)}
          alt=""
          className={phase === 'charge' ? 'evo-glow' : phase === 'reveal' && !megaSprite ? 'mega-hue' : ''}
          style={{ imageRendering: 'pixelated', maxWidth: '100%', maxHeight: '100%', filter: phase === 'flash' ? 'brightness(0) invert(1)' : undefined }}
        />
      </div>
      <div className="mt-6 text-center max-w-sm min-h-[5rem] space-y-3">
        {phase === 'ask' && (
          <>
            <p className="font-pixel text-sm leading-relaxed">{nickname}&apos;s Mega Stone is reacting!</p>
            <button onClick={start} className={btn}>Mega Evolve</button>
          </>
        )}
        {(phase === 'charge' || phase === 'flash') && <p className="font-pixel text-sm leading-relaxed">{nickname} is Mega Evolving…</p>}
        {phase === 'reveal' && (
          <>
            <p className="font-pixel text-sm leading-relaxed">{nickname} Mega Evolved into Mega {name}!</p>
            <button onClick={onClose} className={btn}>Continue</button>
          </>
        )}
      </div>
    </div>
  );
}
