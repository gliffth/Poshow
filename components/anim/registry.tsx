"use client";

import { useEffect, useState } from 'react';
import type { ComponentType } from 'react';
import { EvolutionPlayer } from '@/components/anim/EvolutionPlayer';
import { MegaEvolutionPlayer } from '@/components/anim/MegaEvolutionPlayer';
import { HpBar } from '@/components/pvp/BattleArena';
import { PokeSprite } from '@/components/pvp/PokeSprite';

/**
 * Every animation the animation lab can play. To add one: write a component that takes `{ params, runId }` and plays
 * itself again whenever `runId` changes, then add an entry below. Nothing else needs to know about it.
 */
export type ParamKind = 'species' | 'text' | 'choice' | 'toggle' | 'number';
export interface ParamDef { id: string; label: string; kind: ParamKind; default: string; choices?: string[] }
export interface PlayerProps { params: Record<string, string>; runId: number; onFinished: () => void }
export interface AnimationEntry {
  id: string;
  group: string;
  name: string;
  blurb: string;
  status: 'in game' | 'prototype';
  params: ParamDef[];
  Player: ComponentType<PlayerProps>;
}

const DEX: Record<string, number> = {
  charmander: 4, charmeleon: 5, charizard: 6, bulbasaur: 1, squirtle: 7, pikachu: 25, raichu: 26, eevee: 133, gengar: 94,
  gardevoir: 282, lucario: 448, garchomp: 445, rowlet: 722, mimikyu: 778, dragonite: 149, snorlax: 143, abra: 63, kadabra: 64, alakazam: 65,
};
const dexOf = (s: string) => DEX[s.toLowerCase()] ?? null;
const species = (id: string, label: string, def: string): ParamDef => ({ id, label, kind: 'species', default: def });
const strobeParam: ParamDef = { id: 'strobe', label: 'Flashing and sparkles', kind: 'toggle', default: 'on' };

function Evolution({ params, runId, onFinished }: PlayerProps) {
  return (
    <EvolutionPlayer from={params.from} to={params.to} nickname={params.nickname || params.from.toUpperCase()} strobe={params.strobe === 'on'}
      resetKey={runId} autoStart={params.autostart === 'on'} fixed={false} onClose={onFinished} />
  );
}

function Mega({ params, runId, onFinished }: PlayerProps) {
  return (
    <MegaEvolutionPlayer species={params.species} megaSprite={params.mega || undefined} nickname={params.nickname || params.species.toUpperCase()}
      strobe={params.strobe === 'on'} resetKey={runId} autoStart={params.autostart === 'on'} onClose={onFinished} />
  );
}

function Cues({ params, runId }: PlayerProps) {
  const [cls, setCls] = useState('');
  useEffect(() => {
    setCls('');
    const kick = setTimeout(() => setCls(`pvp-${params.cue}`), 50);
    const reset = params.cue === 'faint' ? null : setTimeout(() => setCls(''), 800);
    return () => { clearTimeout(kick); if (reset) clearTimeout(reset); };
  }, [runId, params.cue]);
  return (
    <div className="w-full min-h-[24rem] flex items-center justify-center bg-black/60">
      <PokeSprite dexId={dexOf(params.species)} species={params.species} side={params.side === 'back' ? 'back' : 'front'} size={140} className={cls} />
    </div>
  );
}

function Hp({ params, runId }: PlayerProps) {
  const [hp, setHp] = useState(100);
  useEffect(() => {
    setHp(100);
    const t = setTimeout(() => setHp(Math.max(0, Math.min(100, Number(params.to) || 0))), 150);
    return () => clearTimeout(t);
  }, [runId, params.to]);
  return (
    <div className="w-full min-h-[24rem] flex items-center justify-center bg-black/60 p-6">
      <div className="w-64 space-y-2">
        <p className="text-xs uppercase tracking-widest opacity-70">{params.species}</p>
        <HpBar mon={{ species: params.species, level: 50, hp, max_hp: 100 }} />
        <p className="text-xs opacity-60">{hp}/100</p>
      </div>
    </div>
  );
}

export const ANIMATIONS: AnimationEntry[] = [
  {
    id: 'evolution', group: 'Evolution', name: 'Evolution', status: 'in game',
    blurb: 'The real evolution scene: the Pokémon reacts, sparkles gather, the sprite flickers between forms, a white flash, then the new form.',
    params: [species('from', 'From', 'charmander'), species('to', 'To', 'charmeleon'), { id: 'nickname', label: 'Nickname', kind: 'text', default: '' },
      strobeParam, { id: 'autostart', label: 'Skip the question and start', kind: 'toggle', default: 'off' }],
    Player: Evolution,
  },
  {
    id: 'mega', group: 'Evolution', name: 'Mega Evolution', status: 'prototype',
    blurb: 'A design preview. The game has no Mega Evolution yet; this shows the moment so it can be judged before it is built.',
    params: [species('species', 'Pokémon', 'charizard'), { id: 'mega', label: 'Mega sprite name (optional)', kind: 'text', default: 'charizard-megax' },
      { id: 'nickname', label: 'Nickname', kind: 'text', default: '' }, strobeParam, { id: 'autostart', label: 'Skip the question and start', kind: 'toggle', default: 'off' }],
    Player: Mega,
  },
  {
    id: 'cues', group: 'Battle', name: 'Hit, faint and send-out', status: 'in game',
    blurb: 'The sprite effects used in battle: a hit shake, a faint and a Pokémon entering the field.',
    params: [species('species', 'Pokémon', 'pikachu'), { id: 'cue', label: 'Effect', kind: 'choice', default: 'hit', choices: ['hit', 'faint', 'enter'] },
      { id: 'side', label: 'Sprite', kind: 'choice', default: 'front', choices: ['front', 'back'] }],
    Player: Cues,
  },
  {
    id: 'hp', group: 'Battle', name: 'HP bar', status: 'in game',
    blurb: 'The HP bar draining, with its green, amber and red thresholds.',
    params: [species('species', 'Pokémon', 'snorlax'), { id: 'to', label: 'Drain to (0 to 100)', kind: 'number', default: '12' }],
    Player: Hp,
  },
];
