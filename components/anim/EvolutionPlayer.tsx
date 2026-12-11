"use client";

import { useEffect, useRef, useState } from 'react';
import { sfx } from '@/lib/sound';

const sprite = (name: string) =>
  `https://play.pokemonshowdown.com/sprites/ani/${name.toLowerCase().replace(/[^a-z0-9]/g, '')}.gif`;

export type EvoPhase = 'ask' | 'charge' | 'cycle' | 'flash' | 'reveal' | 'error';

export interface EvolutionPlayerProps {
  from: string;
  to: string;
  nickname: string;
  /** flashing and sparkles; off for players who asked for calm motion */
  strobe: boolean;
  /** changes whenever a new evolution starts, to reset the scene */
  resetKey: string | number;
  /** runs when the player agrees; return an error message to stop, or null to carry on */
  onEvolve?: () => Promise<string | null>;
  onRevealed?: () => void;
  onDecline?: () => void;
  onClose: () => void;
  /** start straight away, without asking (the animation lab) */
  autoStart?: boolean;
  fixed?: boolean;
}

/**
 * Evolution as a moment: message -> the Pokémon reacts -> sparkles gather -> the sprite cycles between old and new
 * forms faster and faster -> white flash -> the new form appears. Used by the real scene (which supplies the server
 * call) and by the animation lab (which supplies nothing).
 */
export function EvolutionPlayer({ from, to, nickname, strobe, resetKey, onEvolve, onRevealed, onDecline, onClose, autoStart = false, fixed = true }: EvolutionPlayerProps) {
  const [phase, setPhase] = useState<EvoPhase>('ask');
  const [showNew, setShowNew] = useState(false);
  const [msg, setMsg] = useState('');
  const timers = useRef<ReturnType<typeof setTimeout>[]>([]);
  const later = (ms: number, fn: () => void) => { timers.current.push(setTimeout(fn, ms)); };

  function start() {
    sfx.menuSelect();
    setPhase('charge');
    const call = (onEvolve ? onEvolve() : Promise.resolve(null)).then((e) => e, () => 'It could not evolve.');
    later(strobe ? 1500 : 600, async () => {
      const err = await call;
      if (err) { setMsg(err); setPhase('error'); return; }
      setPhase('cycle');
      let delay = strobe ? 420 : 900, n = 0, newShown = false;
      const tick = () => {
        newShown = !newShown; setShowNew(newShown); n += 1; delay = Math.max(70, delay * 0.82);
        if (n < (strobe ? 16 : 4)) later(delay, tick);
        else later(200, () => { setPhase('flash'); sfx.coin(); later(strobe ? 700 : 300, () => { setShowNew(true); setPhase('reveal'); onRevealed?.(); }); });
      };
      later(delay, tick);
    });
  }

  useEffect(() => {
    setPhase('ask'); setShowNew(false); setMsg('');
    if (autoStart) later(50, start);
    return () => { timers.current.forEach(clearTimeout); timers.current = []; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [resetKey]);

  const name = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
  const silhouette = phase === 'cycle' || phase === 'flash';
  const btn = 'border-2 border-retro-green px-5 py-2 uppercase tracking-widest text-sm hover:bg-retro-green hover:text-retro-bg';

  return (
    <div className={`${fixed ? 'fixed inset-0 z-[60] bg-black/90' : 'relative w-full h-full min-h-[24rem] bg-black/90 overflow-hidden'} flex flex-col items-center justify-center p-4 text-retro-green`}>
      {phase === 'flash' && <div className="absolute inset-0 bg-white evo-flash pointer-events-none" />}

      <div className="relative w-56 h-56 flex items-center justify-center">
        {(phase === 'charge' || phase === 'cycle') && strobe &&
          Array.from({ length: 10 }).map((_, i) => (
            <span key={i} className="evo-spark absolute text-retro-green" style={{ left: `${10 + (i * 37) % 80}%`, top: `${15 + (i * 53) % 70}%`, animationDelay: `${(i % 5) * 0.12}s` }}>✦</span>
          ))}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={sprite(showNew || phase === 'reveal' ? to : from)}
          alt=""
          className={phase === 'charge' ? 'evo-glow' : ''}
          style={{
            imageRendering: 'pixelated', maxWidth: '100%', maxHeight: '100%', transition: 'filter 0.15s',
            filter: silhouette ? 'brightness(0) invert(1) drop-shadow(0 0 10px #fff)' : phase === 'reveal' ? 'drop-shadow(0 0 12px #c9cec9)' : 'none',
          }}
        />
      </div>

      <div className="mt-6 text-center max-w-sm min-h-[5rem] space-y-3">
        {phase === 'ask' && (
          <>
            <p className="font-pixel text-sm leading-relaxed">What? {nickname} is ready to evolve!</p>
            <p className="text-xs opacity-60">{name(from)} → {name(to)}</p>
            <div className="flex gap-3 justify-center">
              <button onClick={start} className={btn}>Evolve</button>
              <button onClick={onDecline ?? onClose} className="border-2 border-retro-green/40 px-5 py-2 uppercase tracking-widest text-sm opacity-70 hover:opacity-100">{onDecline ? 'Not now' : 'Close'}</button>
            </div>
          </>
        )}
        {(phase === 'charge' || phase === 'cycle' || phase === 'flash') && <p className="font-pixel text-sm leading-relaxed">{nickname} is evolving…</p>}
        {phase === 'reveal' && (
          <>
            <p className="font-pixel text-sm leading-relaxed">Congratulations! {nickname} evolved into {name(to)}!</p>
            <button onClick={onClose} className={btn}>Continue</button>
          </>
        )}
        {phase === 'error' && (
          <>
            <p className="text-sm text-retro-alert">{msg}</p>
            <button onClick={onClose} className="border-2 border-retro-green/50 px-6 py-2 uppercase tracking-widest text-sm">Close</button>
          </>
        )}
      </div>
    </div>
  );
}
