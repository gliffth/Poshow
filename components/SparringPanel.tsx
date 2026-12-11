"use client";

import { useCallback, useEffect, useState } from 'react';
import { Bot } from 'lucide-react';
import { sparRename, sparStart, sparState, type SparState } from '@/lib/apiClient';
import { useGame } from '@/store/GameContext';

const GENS = [1, 2, 3, 4, 5, 6, 7, 8, 9];
const field = 'bg-retro-bg border border-retro-green/40 px-2 py-1.5 text-sm min-w-0';
const primary = 'w-full bg-retro-green text-retro-bg py-2.5 uppercase tracking-widest text-sm hover:opacity-90 disabled:opacity-30 disabled:pointer-events-none';
const chip = (on: boolean) => `px-2 py-1 text-xs uppercase border ${on ? 'bg-retro-green text-retro-bg border-retro-green' : 'border-retro-green/40'}`;

/** Practice against the Battle AI with your own team, or in a custom fight with a Pokémon pool you choose. */
export function SparringPanel({ onStarted }: { onStarted: () => void }) {
  const { state } = useGame();
  const uid = state.guestUserId;
  const [ai, setAi] = useState<SparState | null>(null);
  const [mode, setMode] = useState<'own' | 'custom'>('own');
  const [ids, setIds] = useState<string[]>([]);
  const [gens, setGens] = useState<number[]>([]);
  const [species, setSpecies] = useState('');
  const [level, setLevel] = useState(50);
  const [name, setName] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    try { setAi(await sparState(uid)); } catch { setAi(null); }
  }, [uid]);
  useEffect(() => { void load(); }, [load]);
  useEffect(() => { setIds(state.party.filter((m) => m.hp > 0).map((m) => m.uid).slice(0, 3)); }, [state.party]);

  async function start() {
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      await sparStart(uid, mode === 'own'
        ? { mode, ids }
        : { mode, gens, level, species: species.split(',').map((s) => s.trim().toLowerCase()).filter(Boolean) });
      onStarted();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not start the battle.');
    } finally {
      setBusy(false);
    }
  }

  async function rename() {
    try { setAi(await sparRename(name)); setName(''); setError(''); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not rename.'); }
  }

  if (!ai) return null;
  const toggle = (id: string) => setIds((c) => (c.includes(id) ? c.filter((x) => x !== id) : c.length < 6 ? [...c, id] : c));
  const canStart = mode === 'own' ? ids.length > 0 : species.trim().length > 0;

  return (
    <section aria-label={ai.name} className="border-2 border-retro-green/60 bg-retro-dark p-3 space-y-3">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="flex items-center gap-2 uppercase tracking-widest text-sm"><Bot size={16} className="shrink-0" /> <span className="truncate">{ai.name}</span></p>
          <p className="text-xs opacity-70">{ai.title} · mastery {ai.mastery} · {ai.wins}W {ai.losses}L against players</p>
        </div>
      </div>
      {ai.holding_back && <p className="text-xs opacity-70">It plays at level {ai.effective} against your team — held back to your level, not going easy.</p>}

      <div role="tablist" aria-label="Sparring mode" className="flex border-b-2 border-retro-green/40">
        {([['own', 'My team'], ['custom', 'Custom fight']] as const).map(([id, label]) => (
          <button key={id} role="tab" aria-selected={mode === id} onClick={() => setMode(id)}
            className={`flex-1 py-2 uppercase text-xs tracking-widest ${mode === id ? 'bg-retro-green text-retro-bg' : 'text-retro-green/70 hover:bg-retro-green/10'}`}>{label}</button>
        ))}
      </div>

      {mode === 'own' ? (
        <div className="space-y-2">
          <p className="text-xs opacity-70">Bring your own Pokémon. Nothing is lost or gained: it&apos;s practice.</p>
          <div className="flex flex-wrap gap-1.5">
            {state.party.map((m) => (
              <button key={m.uid} className={chip(ids.includes(m.uid))} aria-pressed={ids.includes(m.uid)} onClick={() => toggle(m.uid)}>{m.name} Lv.{m.level}</button>
            ))}
          </div>
        </div>
      ) : (
        <div className="space-y-2">
          <p className="text-xs opacity-70">Fight with Pokémon you choose, at one level. The Battle AI picks its team from the generations you allow.</p>
          <input className={`${field} w-full`} value={species} onChange={(e) => setSpecies(e.target.value)} placeholder="Your Pokémon: pikachu, charizard, ..." aria-label="Your Pokémon" />
          <div className="flex flex-wrap gap-1.5" aria-label="Generations the AI may use">
            {GENS.map((g) => (
              <button key={g} className={chip(gens.includes(g))} aria-pressed={gens.includes(g)}
                onClick={() => setGens((c) => (c.includes(g) ? c.filter((x) => x !== g) : [...c, g]))}>Gen {g}</button>
            ))}
          </div>
          <p className="text-[11px] opacity-60">{gens.length ? `The AI uses Generation ${gens.join(', ')} only.` : 'No generation chosen: the AI may use any.'}</p>
          <label className="flex items-center gap-2 text-xs uppercase">Level
            <input type="number" min={5} max={100} value={level} onChange={(e) => setLevel(Number(e.target.value))} className={`${field} w-20`} />
          </label>
        </div>
      )}

      {error && <p className="text-xs text-retro-alert" role="alert">{error}</p>}
      <button className={primary} disabled={busy || !canStart} onClick={() => void start()}>{busy ? 'Starting...' : `Spar with ${ai.name}`}</button>

      {ai.can_rename && (
        <div className="flex gap-2 pt-2 border-t border-retro-green/20">
          <input className={`${field} flex-1`} value={name} maxLength={20} onChange={(e) => setName(e.target.value)} placeholder="Rename the Battle AI" aria-label="New name" />
          <button className="border border-retro-green/50 px-3 text-xs uppercase disabled:opacity-30" disabled={!name.trim()} onClick={() => void rename()}>Save</button>
        </div>
      )}
    </section>
  );
}
