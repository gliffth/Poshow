"use client";

import { useEffect, useRef, useState } from 'react';
import { Check, Flag, Loader2 } from 'lucide-react';
import type { PvpAction, PvpMatch, PvpSlotAction } from '@/lib/apiClient';
import { PokeSprite } from '@/components/pvp/PokeSprite';
import { HpBar, Panel, btn, clock, pretty, useCountdown, useCues } from '@/components/pvp/BattleArena';

const SPREAD = new Set(['earthquake', 'surf', 'rock-slide', 'heat-wave', 'blizzard', 'discharge', 'dazzling-gleam', 'icy-wind', 'muddy-water',
  'razor-leaf', 'bulldoze', 'hyper-voice', 'sludge-wave', 'petal-blizzard', 'eruption', 'water-spout', 'snarl', 'lava-plume',
  'parabolic-charge', 'electroweb', 'struggle-bug', 'air-cutter', 'swift', 'glaciate', 'boomburst']);

interface Props {
  match: PvpMatch;
  busy: boolean;
  error: string;
  onAction: (action: PvpAction) => void;
  onForfeit: () => void;
  onLeave: () => void;
  onRematch?: () => void;
}

/** Doubles: two Pokémon a side. Choose a move (and a target) or a switch for each of yours, then confirm the turn. */
export function DoublesArena({ match, busy, error, onAction, onForfeit, onLeave, onRematch }: Props) {
  const me = match.me!, foe = match.foe!;
  const mine = me.active as number[];
  const theirs = foe.active as number[];
  const key = `${match.id}:${match.seq}`;
  const left = useCountdown(match.deadline, key);
  const [plan, setPlan] = useState<Record<string, PvpSlotAction | undefined>>({});
  const [picking, setPicking] = useState<string | null>(null);
  const [repl, setRepl] = useState<number[]>([]);
  const logRef = useRef<HTMLDivElement>(null);
  useEffect(() => { setPlan({}); setPicking(null); setRepl([]); }, [match.turn, match.phase, match.id]);
  useEffect(() => { logRef.current?.scrollTo({ top: logRef.current.scrollHeight }); }, [key]);

  const finished = match.status !== 'active';
  const won = match.winner === match.you;
  const myElo = match.elo?.[match.you];
  const alive = (i: number) => (me.team[i].hp ?? 0) > 0;
  const liveSlots = (match.slots ?? []).map(String);
  const foeAlive = theirs.map((i, s) => ({ s, i })).filter(({ i }) => (foe.team[i].hp ?? 0) > 0);
  const bench = me.team.map((m, i) => ({ m, i })).filter(({ m, i }) => (m.hp ?? 0) > 0 && !mine.includes(i));
  const usedSwitch = new Set(Object.values(plan).flatMap((p) => (p && p.type === 'switch' ? [p.to] : [])));
  const complete = liveSlots.length > 0 && liveSlots.every((s) => plan[s] !== undefined);

  const setMove = (slot: string, move: string) => {
    const spread = SPREAD.has(move);
    const target = foeAlive.length === 1 || spread ? foeAlive[0]?.s ?? 0 : (plan[slot] && plan[slot]!.type === 'move' ? (plan[slot] as { target: number }).target : -1);
    setPlan((p) => ({ ...p, [slot]: target >= 0 ? { type: 'move', move, target } : undefined }));
    setPicking(target >= 0 ? null : `${slot}:${move}`);
  };
  const setTarget = (slot: string, move: string, target: number) => {
    setPlan((p) => ({ ...p, [slot]: { type: 'move', move, target } }));
    setPicking(null);
  };

  const spots = [
    { side: foe, i: theirs[0], cls: 'right-[28%] top-[6%] w-[22%]', back: false },
    { side: foe, i: theirs[1], cls: 'right-[4%] top-[22%] w-[22%]', back: false },
    { side: me, i: mine[0], cls: 'left-[4%] bottom-[26%] w-[26%]', back: true },
    { side: me, i: mine[1], cls: 'left-[32%] bottom-[8%] w-[26%]', back: true },
  ];
  const cues = [useCues(foe.team[theirs[0]], key + 'f0'), useCues(foe.team[theirs[1]], key + 'f1'), useCues(me.team[mine[0]], key + 'm0'), useCues(me.team[mine[1]], key + 'm1')];

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-[11px] uppercase tracking-wide opacity-70">
        <span>{match.format?.name} · turn {match.turn}{match.weather ? ` · ${match.weather}` : ''}</span>
        {!finished && left !== null && <span aria-label="Time left this turn">⏱ {clock(left)}</span>}
      </div>

      <div className="pvp-stage pvp-field relative border-2 border-retro-green/50 bg-retro-bg overflow-hidden">
        <div className="absolute left-2 top-2 w-[40%] space-y-1">{theirs.map((i, n) => foe.team[i] && <Panel key={n} side={foe} mon={foe.team[i]} compact />)}</div>
        <div className="absolute right-2 bottom-2 w-[40%] space-y-1">{mine.map((i, n) => me.team[i] && <Panel key={n} side={me} mon={me.team[i]} you compact />)}</div>
        {spots.map((sp, n) => sp.side.team[sp.i] && (
          <div key={n} className={`absolute aspect-square ${sp.cls}`}>
            <div className="absolute inset-x-[-10%] bottom-[2%] h-[14%] rounded-[50%] bg-retro-green/15" />
            <PokeSprite dexId={sp.side.team[sp.i].dex_id} species={sp.side.team[sp.i].species} side={sp.back ? 'back' : 'front'} size="fill"
              fainted={(sp.side.team[sp.i].hp ?? 1) <= 0} className={cues[n]} />
          </div>
        ))}
      </div>

      <div ref={logRef} className="text-[11px] bg-retro-bg border border-retro-green/20 p-2 h-24 overflow-y-auto space-y-0.5" role="log" aria-live="polite">
        {match.log.map((l, i) => <p key={i} className={i === match.log.length - 1 ? '' : 'opacity-70'}>{l}</p>)}
      </div>
      {error && <p className="text-xs text-retro-alert" role="alert">{error}</p>}

      {finished ? (
        <div className="border border-retro-green/50 p-3 space-y-2 text-sm">
          <p className={`font-pixel text-sm sm:text-base leading-relaxed uppercase ${match.status !== 'abandoned' && !won ? 'text-retro-alert' : ''}`}>{match.status === 'abandoned' ? 'Battle ended without a winner' : won ? 'Victory!' : 'Defeat'}</p>
          {myElo && match.format?.rated && <p className="text-xs opacity-80">Rating {myElo.now} ({myElo.delta > 0 ? '+' : ''}{myElo.delta})</p>}
          <div className="flex gap-2 flex-wrap">
            {onRematch && <button className={btn} onClick={onRematch}>Rematch</button>}
            <button className={btn} onClick={onLeave}>Back to lobby</button>
          </div>
        </div>
      ) : match.needs_switch ? (
        <div className="space-y-2">
          <p className="text-[11px] uppercase tracking-wide opacity-60">Send in {match.replace} Pokémon ({repl.length}/{match.replace})</p>
          <div className="flex gap-2 overflow-x-auto pb-1">
            {bench.map(({ m, i }) => (
              <button key={i} aria-pressed={repl.includes(i)} disabled={busy}
                className={`shrink-0 w-24 border p-1 space-y-1 ${repl.includes(i) ? 'border-retro-green bg-retro-green/10' : 'border-retro-green/50'}`}
                onClick={() => setRepl((r) => (r.includes(i) ? r.filter((x) => x !== i) : r.length < (match.replace ?? 0) ? [...r, i] : r))}>
                <PokeSprite dexId={m.dex_id} species={m.species} size={40} className="mx-auto" />
                <span className="block text-[10px] uppercase truncate">{m.nickname ?? m.species}</span>
                <HpBar mon={m} />
              </button>
            ))}
          </div>
          <button className={`${btn} w-full flex items-center justify-center gap-2`} disabled={busy || repl.length !== match.replace} onClick={() => onAction({ type: 'replace', to: repl })}>
            <Check size={13} /> Send in
          </button>
        </div>
      ) : match.waiting || match.phase === 'switch' ? (
        <p className="text-xs opacity-80 flex items-center gap-2" role="status">
          <Loader2 size={12} className="animate-spin" />
          {match.phase === 'switch' ? `Waiting for ${foe.name} to send out Pokémon…` : `Moves sent. Waiting for ${foe.name}…`}
          {left !== null && <span className="opacity-60">({clock(left)} left)</span>}
        </p>
      ) : (
        <div className="space-y-3">
          {foe.chosen && <p className="text-xs opacity-80">{foe.name} has chosen. Your move.</p>}
          {liveSlots.map((slot) => {
            const idx = mine[Number(slot)];
            const mon = me.team[idx];
            const cur = plan[slot];
            return (
              <section key={slot} className="border border-retro-green/40 p-2 space-y-2" aria-label={`${mon.nickname ?? mon.species}'s action`}>
                <p className="text-[11px] uppercase tracking-wide opacity-70">{mon.nickname ?? mon.species} · {cur ? (cur.type === 'move' ? `${pretty(cur.move)} → ${foeAlive.length > 1 && !SPREAD.has(cur.move) ? foe.team[theirs[cur.target]].species : SPREAD.has(cur.move) ? 'all foes' : foe.team[theirs[cur.target]].species}` : `switch to ${me.team[cur.to].nickname ?? me.team[cur.to].species}`) : 'choose'}</p>
                <div className="grid grid-cols-2 gap-2">
                  {(mon.moves ?? []).map((mv) => (
                    <button key={mv.id} disabled={busy || mv.pp === 0} aria-pressed={cur?.type === 'move' && cur.move === mv.id}
                      className={`${btn} ${cur?.type === 'move' && cur.move === mv.id ? 'bg-retro-green/20' : ''}`} onClick={() => setMove(slot, mv.id)}>
                      {pretty(mv.id)}{mv.pp != null && <span className="opacity-60"> · {mv.pp}</span>}
                    </button>
                  ))}
                </div>
                {picking?.startsWith(`${slot}:`) && (
                  <div className="space-y-1">
                    <p className="text-[11px] uppercase tracking-wide opacity-60">Target</p>
                    <div className="flex gap-2">
                      {foeAlive.map(({ s, i }) => (
                        <button key={s} className={`${btn} py-3`} onClick={() => setTarget(slot, picking.split(':')[1], s)}>{foe.team[i].species}</button>
                      ))}
                    </div>
                  </div>
                )}
                {bench.length > 0 && (
                  <div className="flex gap-2 overflow-x-auto pb-1">
                    {bench.filter(({ i }) => !usedSwitch.has(i) || (cur?.type === 'switch' && cur.to === i)).map(({ m, i }) => (
                      <button key={i} disabled={busy} aria-pressed={cur?.type === 'switch' && cur.to === i}
                        className={`shrink-0 w-20 border p-1 space-y-1 ${cur?.type === 'switch' && cur.to === i ? 'border-retro-green bg-retro-green/10' : 'border-retro-green/40'}`}
                        onClick={() => { setPlan((p) => ({ ...p, [slot]: { type: 'switch', to: i } })); setPicking(null); }}>
                        <PokeSprite dexId={m.dex_id} species={m.species} size={32} className="mx-auto" />
                        <span className="block text-[10px] uppercase truncate">{m.nickname ?? m.species}</span>
                      </button>
                    ))}
                  </div>
                )}
              </section>
            );
          })}
          <button className={`${btn} w-full flex items-center justify-center gap-2`} disabled={busy || !complete}
            onClick={() => onAction({ type: 'turn', slots: Object.fromEntries(liveSlots.map((s) => [s, plan[s] as PvpSlotAction])) })}>
            <Check size={13} /> Confirm turn
          </button>
        </div>
      )}
      {!finished && <button className={`${btn} flex items-center gap-1`} onClick={onForfeit}><Flag size={12} /> Forfeit</button>}
    </div>
  );
}
