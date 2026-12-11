"use client";

import { useMemo, useState } from 'react';
import { Check, Loader2, Save, Trash2 } from 'lucide-react';
import type { PvpCandidate, PvpFormat, PvpPreset } from '@/lib/apiClient';
import { PokeSprite, TypeChips } from '@/components/pvp/PokeSprite';

const btn = 'border border-retro-green/60 px-3 py-1.5 text-xs uppercase tracking-wide hover:bg-retro-green hover:text-retro-bg disabled:opacity-40';
const pretty = (s: string) => s.replace(/-/g, ' ');

interface Props {
  format: PvpFormat;
  pokemon: PvpCandidate[];
  presets: PvpPreset[];
  confirmLabel: string;
  busy: boolean;
  error?: string;
  onConfirm: (ids: string[]) => void;
  onSave: (name: string, ids: string[]) => Promise<void>;
  onDelete: (name: string) => Promise<void>;
  onBack: () => void;
}

/** Choose the Pokémon to bring from the whole collection. The server decides what is legal; this only shows its verdict. */
export function TeamBuilder({ format, pokemon, presets, confirmLabel, busy, error, onConfirm, onSave, onDelete, onBack }: Props) {
  const [ids, setIds] = useState<string[]>([]);
  const [name, setName] = useState('');
  const [note, setNote] = useState('');
  const byId = useMemo(() => new Map(pokemon.map((p) => [p.id, p])), [pokemon]);
  const exact = format.bring === format.pick;
  const valid = ids.length >= format.pick && ids.length <= format.bring && (!exact || ids.length === format.pick);
  const mine = presets.filter((t) => t.format_id === format.id || format.id === 'friendly');

  function toggle(p: PvpCandidate) {
    if (!p.eligible) return;
    setNote('');
    setIds((cur) => (cur.includes(p.id) ? cur.filter((x) => x !== p.id) : cur.length < format.bring ? [...cur, p.id] : cur));
  }

  function load(t: PvpPreset) {
    const usable = t.ids.filter((i) => byId.get(i)?.eligible).slice(0, format.bring);
    setIds(usable);
    setNote(usable.length < t.ids.length ? `${t.ids.length - usable.length} Pokémon from "${t.name}" can't be used here and were left out.` : '');
  }

  const rule = exact ? `exactly ${format.pick}` : `${format.pick} to ${format.bring}${format.bring > format.pick ? `, then choose ${format.pick}` : ''}`;

  const slots = Math.max(format.bring, ids.length);

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between gap-2">
        <button className={btn} onClick={onBack}>Back</button>
        <p className="text-xs uppercase tracking-wide opacity-70 text-right">{format.name} · bring {rule}{format.level_cap ? ` · max Lv.${format.level_cap}` : ''}</p>
      </div>

      <section aria-label="Your team" className="border-2 border-retro-green/60 bg-retro-dark p-2 space-y-2 z-10 [@media(min-height:600px)]:sticky [@media(min-height:600px)]:top-0">
        <p className="text-[11px] uppercase tracking-wide opacity-70">Your team {ids.length}/{format.bring}</p>
        <ol className="grid grid-cols-6 gap-1.5" aria-label="Team slots">
          {Array.from({ length: slots }).map((_, i) => {
            const p = ids[i] ? byId.get(ids[i]) : undefined;
            return (
              <li key={i}>
                {p ? (
                  <button className="relative w-full aspect-square border border-retro-green bg-retro-bg p-0.5" onClick={() => setIds((c) => c.filter((x) => x !== ids[i]))} aria-label={`Remove ${p.nickname}`}>
                    <PokeSprite dexId={p.dex_id} species={p.species} size="fill" />
                    <span className="absolute top-0 left-0 bg-retro-green text-retro-bg text-[10px] leading-none px-1 py-0.5">{i + 1}</span>
                  </button>
                ) : (
                  <div className="w-full aspect-square border border-dashed border-retro-green/30 flex items-center justify-center text-[10px] opacity-40">{i + 1}</div>
                )}
              </li>
            );
          })}
        </ol>
        {ids.length === 0 && <p className="text-xs opacity-60">Tap Pokémon below to add them. Tap a slot to remove one.</p>}
        {note && <p className="text-xs text-retro-alert">{note}</p>}
        {error && <p className="text-xs text-retro-alert" role="alert">{error}</p>}
        <button className="w-full bg-retro-green text-retro-bg py-2.5 uppercase tracking-widest text-sm flex items-center justify-center gap-2 hover:opacity-90 disabled:opacity-30 disabled:pointer-events-none" disabled={!valid || busy} onClick={() => onConfirm(ids)}>
          {busy ? <Loader2 size={14} className="animate-spin" /> : <Check size={14} />} {confirmLabel}
        </button>
      </section>

      <section aria-label="Saved teams" className="border border-retro-green/40 p-2 space-y-2">
        <p className="text-[11px] uppercase tracking-wide opacity-60">Saved teams</p>
        {mine.length === 0 && <p className="text-xs opacity-60">None yet. Build a team and save it below.</p>}
        <ul className="space-y-1">
          {mine.map((t) => (
            <li key={t.name} className="flex items-center gap-2 text-xs">
              <button className={`${btn} flex-1 text-left`} onClick={() => load(t)}>{t.name} <span className="opacity-60">· {t.ids.length}{t.stale ? ' · some gone' : ''}</span></button>
              <button className={btn} aria-label={`Delete ${t.name}`} onClick={() => void onDelete(t.name)}><Trash2 size={12} /></button>
            </li>
          ))}
        </ul>
        <div className="flex gap-2">
          <input value={name} maxLength={24} onChange={(e) => setName(e.target.value)} placeholder="Team name" aria-label="Team name"
            className="flex-1 min-w-0 bg-retro-bg border border-retro-green/40 px-2 py-1 text-sm" />
          <button className={`${btn} flex items-center gap-1`} disabled={!name.trim() || ids.length === 0 || busy}
            onClick={async () => { await onSave(name.trim(), ids); setName(''); }}><Save size={12} /> Save</button>
        </div>
      </section>

      <ul className="grid grid-cols-2 sm:grid-cols-3 gap-2" aria-label="Your Pokémon">
        {pokemon.map((p) => {
          const picked = ids.indexOf(p.id);
          const pct = Math.max(0, Math.min(100, (p.hp / Math.max(1, p.max_hp)) * 100));
          return (
            <li key={p.id}>
              <button
                onClick={() => toggle(p)}
                disabled={!p.eligible}
                aria-pressed={picked >= 0}
                className={`relative w-full h-full text-left border p-2 space-y-1.5 ${picked >= 0 ? 'border-2 border-retro-green bg-retro-green/10' : 'border-retro-green/30'} ${p.eligible ? '' : 'opacity-60'}`}
              >
                {picked >= 0 && <span className="absolute top-1 right-1 bg-retro-green text-retro-bg text-[11px] leading-none px-1.5 py-1">#{picked + 1}</span>}
                <div className="w-16 h-16 mx-auto"><PokeSprite dexId={p.dex_id} species={p.species} size="fill" /></div>
                <p className="text-sm uppercase truncate">{p.nickname} <span className="opacity-60 text-xs">Lv.{p.level}</span></p>
                <TypeChips types={p.types} />
                <div className="h-1.5 bg-retro-green/15"><div className={`h-full ${pct < 25 ? 'bg-retro-alert' : 'bg-retro-green'}`} style={{ width: `${pct}%` }} /></div>
                <p className="text-[10px] uppercase opacity-75 leading-snug">
                  {p.ability ? `${pretty(p.ability)} · ` : ''}{p.held_item ? `${pretty(p.held_item)}` : 'no item'}
                </p>
                <p className="text-[10px] uppercase opacity-60 leading-snug">{p.moves.map(pretty).join(' · ')}</p>
                {!p.eligible && <p className="text-[11px] text-retro-alert">{p.reasons[0]}</p>}
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
