"use client";

import { useEffect, useState } from 'react';
import { HELD_ITEM_LABELS, type ServerPokemon } from '@/lib/apiClient';
import { PokeSprite, TypeChips } from '@/components/pvp/PokeSprite';
import { SegmentedBar } from '@/components/terminal/SegmentedBar';
import { HeldItemControl } from '@/components/HeldItemControl';
import { getTypeAccent } from '@/lib/gameData';

type PanelTab = 'stats' | 'moves' | 'ability' | 'info';

const TABS: { id: PanelTab; label: string }[] = [
  { id: 'stats', label: 'Stats' },
  { id: 'moves', label: 'Moves' },
  { id: 'ability', label: 'Ability' },
  { id: 'info', label: 'Info' },
];

const STATUS_LABEL: Record<string, string> = {
  psn: 'Poisoned', brn: 'Burned', slp: 'Asleep', par: 'Paralyzed', frz: 'Frozen',
};

interface Props {
  mon: ServerPokemon;
  /** the main thing to do with this Pokémon, e.g. Store / To team */
  action?: { label: string; onClick: () => void; disabled?: boolean };
  /** show the held-item controls (only for Pokémon you can edit right now) */
  canHold?: boolean;
  onChanged: () => void;
}

function Chip({ children, alert = false }: { children: React.ReactNode; alert?: boolean }) {
  return (
    <span className={`px-2 py-0.5 text-[11px] sm:text-xs uppercase tracking-wide border ${
      alert ? 'border-retro-alert text-retro-alert bg-retro-alert/10' : 'border-retro-green/50'
    }`}>
      {children}
    </span>
  );
}

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex justify-between gap-3 py-1.5 border-b border-retro-green/15 text-sm">
      <span className="opacity-60 uppercase tracking-widest text-xs">{label}</span>
      <span className="text-right min-w-0">{children}</span>
    </div>
  );
}

/** A Pokémon up close: large sprite, clear health and condition, and tabs for stats, moves, ability and info. */
export function MonPanel({ mon, action, canHold = false, onChanged }: Props) {
  const [tab, setTab] = useState<PanelTab>('stats');
  useEffect(() => { setTab('stats'); }, [mon.id]);

  const accent = getTypeAccent(mon.types[0]);
  const name = mon.nickname || mon.species_name;
  const hurt = !mon.is_fainted && mon.current_hp < mon.max_hp;
  const status = mon.status && mon.status !== 'none' ? mon.status : null;
  const cond = mon.condition && mon.condition.state !== 'healthy' ? mon.condition : null;
  const held = mon.held_item ? HELD_ITEM_LABELS[mon.held_item] ?? mon.held_item : null;

  return (
    <section aria-label={name} className="border-2 border-retro-green bg-retro-dark box-glow">
      <div className="relative" style={{ backgroundImage: `linear-gradient(180deg, ${accent}33, transparent)` }}>
        <div className="flex items-center justify-center py-3 h-[min(30dvh,220px)]">
          <PokeSprite dexId={mon.pokedex_id} species={mon.species_name} size="fill" fainted={mon.is_fainted} className="max-w-[60%] max-h-full" />
        </div>
        <div className="absolute top-2 left-2 right-2 flex justify-between items-start gap-2 pointer-events-none">
          <div className="min-w-0">
            <p className="font-pixel text-xs sm:text-sm leading-relaxed truncate">{name}</p>
            <TypeChips types={mon.types} />
          </div>
          <span className="text-lg sm:text-xl shrink-0">LV.{mon.level}{mon.is_shiny ? ' ★' : ''}</span>
        </div>
      </div>

      <div className="p-3 space-y-3">
        <div className="flex flex-wrap gap-1.5">
          {mon.is_fainted ? <Chip alert>Fainted</Chip> : hurt ? <Chip>Hurt</Chip> : <Chip>Healthy</Chip>}
          {status && <Chip alert>{STATUS_LABEL[status] ?? status}</Chip>}
          {cond && <Chip alert>{cond.label}</Chip>}
        </div>

        <SegmentedBar value={mon.current_hp} max={mon.max_hp} segments={20} label="HP" accentColor={accent} />
        <SegmentedBar value={mon.experience} max={mon.xp_to_next} segments={20} height="sm" alertBelow={-1} label={<span className="text-xs opacity-70">EXP</span>} />

        <div role="tablist" aria-label="Details" className="flex border-b-2 border-retro-green/40">
          {TABS.map((t) => (
            <button
              key={t.id}
              role="tab"
              aria-selected={tab === t.id}
              onClick={() => setTab(t.id)}
              className={`flex-1 py-2 uppercase text-[11px] sm:text-xs tracking-widest transition-colors ${
                tab === t.id ? 'bg-retro-green text-retro-bg' : 'text-retro-green/70 hover:bg-retro-green/10'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        {tab === 'stats' && (
          <div>
            <Row label="Level">{mon.level}</Row>
            <Row label="HP">{mon.current_hp} / {mon.max_hp}</Row>
            <Row label="EXP">{mon.experience} / {mon.xp_to_next}</Row>
            {mon.condition && (
              <Row label="Condition">
                <span className="inline-flex items-center gap-2">
                  <span className="flex gap-[2px]">
                    {Array.from({ length: mon.condition.vit_max }).map((_, i) => (
                      <span key={i} className={`inline-block w-1.5 h-3 ${i < mon.condition!.vit ? (mon.condition!.vit <= 1 ? 'bg-retro-alert' : 'bg-retro-green') : 'bg-retro-green/15'}`} />
                    ))}
                  </span>
                  <span className={mon.condition.state === 'healthy' ? 'opacity-70' : 'text-retro-alert'}>{mon.condition.label}</span>
                </span>
              </Row>
            )}
            {mon.condition && <p className="text-[11px] opacity-60 pt-2">{mon.condition.ko_left} knockouts before it is in critical danger.</p>}
          </div>
        )}

        {tab === 'moves' && (
          <ul className="space-y-2">
            {mon.moves.length === 0 && <li className="text-sm opacity-60">No moves learned.</li>}
            {mon.moves.map((m) => (
              <li key={m.id} className="border border-retro-green/30 p-2">
                <div className="flex justify-between items-center gap-2">
                  <span className="uppercase tracking-wide truncate">{m.name}</span>
                  <TypeChips types={[m.type]} />
                </div>
                <p className="text-xs opacity-75 mt-1 flex flex-wrap gap-x-3">
                  {m.category && <span className="uppercase">{m.category}</span>}
                  <span>Power {m.power > 0 ? m.power : '—'}</span>
                  <span>Acc {m.accuracy}</span>
                  <span className={m.pp === 0 ? 'text-retro-alert' : ''}>PP {m.pp}/{m.max_pp}</span>
                </p>
              </li>
            ))}
          </ul>
        )}

        {tab === 'ability' && (
          mon.ability ? (
            <div className="space-y-1">
              <p className="uppercase tracking-widest">{mon.ability}</p>
              <p className="text-sm opacity-75">{mon.ability_desc || 'No description available.'}</p>
            </div>
          ) : <p className="text-sm opacity-60">No ability.</p>
        )}

        {tab === 'info' && (
          <div>
            <Row label="Species">{mon.species_name}</Row>
            {mon.pokedex_id != null && <Row label="Dex No.">#{String(mon.pokedex_id).padStart(4, '0')}</Row>}
            <Row label="Shiny">{mon.is_shiny ? 'Yes ★' : 'No'}</Row>
            {!canHold && <Row label="Holding">{held ?? 'Nothing'}</Row>}
            {mon.evolutions && mon.evolutions.length > 0 && (
              <Row label="Evolves">
                <span className="flex flex-col items-end">
                  {mon.evolutions.map((e) => (
                    <span key={e.to} className={e.ready ? '' : 'opacity-60'}>{e.to} · {e.label}{e.ready ? ' ✓' : ''}</span>
                  ))}
                </span>
              </Row>
            )}
            {canHold && <HeldItemControl mon={mon} onChanged={onChanged} />}
          </div>
        )}

        {action && (
          <button
            onClick={action.onClick}
            disabled={action.disabled}
            className="w-full border-2 border-retro-green py-2.5 uppercase tracking-widest text-sm hover:bg-retro-green hover:text-retro-bg disabled:opacity-40 disabled:pointer-events-none"
          >
            {action.label}
          </button>
        )}
      </div>
    </section>
  );
}
