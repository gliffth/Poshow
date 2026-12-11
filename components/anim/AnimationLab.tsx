"use client";

import { useEffect, useMemo, useState } from 'react';
import { Play, Repeat, X } from 'lucide-react';
import { ANIMATIONS, type AnimationEntry, type ParamDef } from '@/components/anim/registry';

const field = 'bg-retro-bg border-2 border-retro-green/40 px-2 py-1.5 text-sm focus:border-retro-green outline-none min-w-0';
const btn = 'border-2 border-retro-green/60 px-3 py-1.5 text-xs uppercase tracking-widest hover:bg-retro-green hover:text-retro-bg disabled:opacity-40';
const SAMPLES = ['charmander', 'charmeleon', 'charizard', 'bulbasaur', 'squirtle', 'pikachu', 'raichu', 'eevee', 'gengar', 'gardevoir', 'lucario',
  'garchomp', 'rowlet', 'mimikyu', 'dragonite', 'snorlax', 'abra', 'kadabra', 'alakazam'];

const defaults = (e: AnimationEntry) => Object.fromEntries(e.params.map((p) => [p.id, p.default]));

function Control({ def, value, onChange }: { def: ParamDef; value: string; onChange: (v: string) => void }) {
  const id = `lab-${def.id}`;
  return (
    <label htmlFor={id} className="space-y-1 text-[11px] uppercase tracking-wide opacity-90 block">
      <span className="opacity-70">{def.label}</span>
      {def.kind === 'choice' ? (
        <select id={id} className={`${field} w-full`} value={value} onChange={(e) => onChange(e.target.value)}>{def.choices!.map((c) => <option key={c}>{c}</option>)}</select>
      ) : def.kind === 'toggle' ? (
        <span className="flex items-center gap-2 normal-case text-sm"><input id={id} type="checkbox" checked={value === 'on'} onChange={(e) => onChange(e.target.checked ? 'on' : 'off')} /> {value === 'on' ? 'On' : 'Off'}</span>
      ) : (
        <input id={id} className={`${field} w-full`} type={def.kind === 'number' ? 'number' : 'text'} value={value} list={def.kind === 'species' ? 'lab-species' : undefined}
          onChange={(e) => onChange(e.target.value.toLowerCase() === e.target.value || def.kind !== 'species' ? e.target.value : e.target.value.toLowerCase())} autoCapitalize="none" />
      )}
    </label>
  );
}

/** The developer's animation lab: pick any animation the game has, set its inputs, and play it as often as you like. */
export function AnimationLab({ onClose }: { onClose: () => void }) {
  const [id, setId] = useState(ANIMATIONS[0].id);
  const entry = useMemo(() => ANIMATIONS.find((a) => a.id === id)!, [id]);
  const [params, setParams] = useState<Record<string, string>>(() => defaults(ANIMATIONS[0]));
  const [runId, setRunId] = useState(1);
  const [loop, setLoop] = useState(false);

  useEffect(() => { setParams(defaults(entry)); setRunId((n) => n + 1); }, [entry]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  // right after switching animation the stored params still belong to the previous one for a render
  const live = useMemo(() => ({ ...defaults(entry), ...params }), [entry, params]);
  const groups = Array.from(new Set(ANIMATIONS.map((a) => a.group)));
  const Player = entry.Player;
  const replay = () => setRunId((n) => n + 1);
  const finished = () => { if (loop) setTimeout(replay, 700); };

  return (
    <div role="dialog" aria-modal="true" aria-label="Animation lab" className="fixed inset-0 z-[70] bg-retro-bg text-retro-green flex flex-col pt-[env(safe-area-inset-top,0px)] pb-[env(safe-area-inset-bottom,0px)]">
      <datalist id="lab-species">{SAMPLES.map((s) => <option key={s} value={s} />)}</datalist>
      <div className="flex items-center justify-between gap-2 px-3 py-2 border-b border-retro-green/40">
        <p className="uppercase tracking-widest text-sm">Animation lab</p>
        <button className="p-1 opacity-80 hover:opacity-100" onClick={onClose} aria-label="Close"><X size={18} /></button>
      </div>

      <div className="flex-1 min-h-0 overflow-y-auto p-3 space-y-3">
        <label className="block space-y-1 text-[11px] uppercase tracking-wide">
          <span className="opacity-70">Animation</span>
          <select className={`${field} w-full`} value={id} onChange={(e) => setId(e.target.value)}>
            {groups.map((g) => (
              <optgroup key={g} label={g}>{ANIMATIONS.filter((a) => a.group === g).map((a) => <option key={a.id} value={a.id}>{a.name}{a.status === 'prototype' ? ' (prototype)' : ''}</option>)}</optgroup>
            ))}
          </select>
        </label>
        <p className="text-xs opacity-70">{entry.blurb}</p>
        <p className="text-[11px] uppercase tracking-wide"><span className={`border px-1.5 py-0.5 ${entry.status === 'prototype' ? 'border-amber-500 text-amber-500' : 'border-retro-green/60'}`}>{entry.status}</span></p>

        <div className="grid grid-cols-2 gap-2">
          {entry.params.map((p) => <Control key={p.id} def={p} value={live[p.id] ?? p.default} onChange={(v) => setParams((cur) => ({ ...cur, [p.id]: v }))} />)}
        </div>

        <div className="flex gap-2 flex-wrap">
          <button className={`${btn} flex items-center gap-1`} onClick={replay}><Play size={12} /> Play</button>
          <button className={`${btn} flex items-center gap-1 ${loop ? 'bg-retro-green/20' : ''}`} aria-pressed={loop} onClick={() => setLoop((l) => !l)}><Repeat size={12} /> Loop</button>
        </div>

        <div className="border-2 border-retro-green/40 overflow-hidden" aria-live="polite">
          <Player params={live} runId={runId} onFinished={finished} />
        </div>
      </div>
    </div>
  );
}
