"use client";

import { useEffect, useState } from 'react';
import { StatCard } from './StatCard';
import { TerminalLog } from './terminal/TerminalLog';
import { useGame } from '@/store/GameContext';
import { Backpack, Footprints, Swords, Repeat, Target, ChevronLeft, Skull, Sparkles, Landmark } from 'lucide-react';
import { ItemType, BallType } from '@/lib/types';
import { sfx } from '@/lib/sound';
import { Tip } from '@/components/Tip';

interface BattleScreenProps {
  onExit: () => void;
}

type MenuState = 'main' | 'fight' | 'bag' | 'switch';

const BALL_ITEMS: ItemType[] = ['pokeball', 'greatball', 'ultraball'];
const HEAL_ITEMS: ItemType[] = ['potion', 'superpotion'];

function BackRow({ onBack }: { onBack: () => void }) {
  // Inline in the normal flow: an absolutely positioned button would overlap
  // the content above it on short viewports (landscape phones).
  return (
    <button
      onClick={onBack}
      className="mb-2 flex items-center gap-1 border border-retro-green/50 px-3 py-1 text-xs hover:bg-retro-green hover:text-retro-bg uppercase"
    >
      <ChevronLeft size={14} /> Back
    </button>
  );
}

const STAGE_W = 960;
const WIDE_MIN = 720;

/** Measures the available area and the stage's natural height; returns the scale that makes the stage fit. */
function useStage(host: HTMLDivElement | null, inner: HTMLDivElement | null) {
  const [box, setBox] = useState({ w: 0, h: 0 });
  const [natural, setNatural] = useState(0);
  useEffect(() => {
    if (!host) return;
    const read = () => setBox({ w: host.clientWidth, h: host.clientHeight });
    read();
    const ro = new ResizeObserver(read);
    ro.observe(host);
    return () => ro.disconnect();
  }, [host]);
  useEffect(() => {
    if (!inner) return;
    const read = () => setNatural(inner.offsetHeight);
    read();
    const ro = new ResizeObserver(read);
    ro.observe(inner);
    return () => ro.disconnect();
  }, [inner]);
  const wide = box.w >= WIDE_MIN;
  const fit = natural > 0 ? Math.min(box.w / STAGE_W, box.h / natural) : box.w / STAGE_W;
  return { wide, natural: natural || 360, scale: Math.max(0.55, Math.min(1.4, fit)) };
}

export function BattleScreen({ onExit }: BattleScreenProps) {
  const { state, dispatch, actions } = useGame();
  const [menuState, setMenuState] = useState<MenuState>('main');
  const [pending, setPending] = useState(false);
  const [megaArmed, setMegaArmed] = useState(false);
  const [host, setHost] = useState<HTMLDivElement | null>(null);
  const [inner, setInner] = useState<HTMLDivElement | null>(null);
  const stage = useStage(host, inner);
  const battle = state.battle;
  const active = battle ? state.party.find((m) => m.uid === battle.playerUid) : undefined;
  const isServerBattle = !!battle?.serverBattleId;
  const isBoss = !!battle?.isBoss;
  const isGym = !!battle?.gym;
  const isStory = !!battle?.story;

  // local-only pacing beat, no-op for server battles (backend resolves both turns at once)
  useEffect(() => {
    if (!battle || isServerBattle) return;
    if (battle.phase === 'resolving' && battle.awaitingEnemyMove) {
      const t = setTimeout(() => dispatch({ type: 'ENEMY_MOVE' }), 1300);
      return () => clearTimeout(t);
    }
    return undefined;
  }, [battle?.phase, battle?.awaitingEnemyMove, isServerBattle, dispatch]);

  useEffect(() => {
    if (battle?.phase === 'player_choice') setMenuState('main');
  }, [battle?.phase]);

  if (!battle || !active) {
    return (
      <div className="w-full max-w-2xl mx-auto h-full flex flex-col items-center justify-center gap-4 p-6">
        <p className="text-xl opacity-70">NO ACTIVE ENCOUNTER</p>
        <button onClick={onExit} className="border-2 border-retro-green/50 px-6 py-2 hover:bg-retro-green hover:text-retro-bg uppercase tracking-widest">
          Back to Roster
        </button>
      </div>
    );
  }

  const isLocked = pending || battle.phase === 'resolving' || battle.phase === 'victory' || battle.phase === 'defeat' || battle.phase === 'caught' || battle.phase === 'fled';
  const benchable = state.party.filter((m) => m.uid !== battle.playerUid && m.hp > 0);
  const endPhase = ['victory', 'defeat', 'caught', 'fled'].includes(battle.phase);

  async function handleMove(moveId: string) {
    if (isLocked) return;
    sfx.menuSelect();
    setMenuState('main');
    setPending(true);
    try {
      await actions.playerMove(moveId, megaArmed && !!active.megaReady);
    } finally {
      setMegaArmed(false);
      setPending(false);
    }
  }

  async function handleCatch(ball: ItemType) {
    if (isLocked) return;
    sfx.menuSelect();
    setMenuState('main');
    setPending(true);
    try {
      await actions.catchAttempt(ball as BallType);
    } finally {
      setPending(false);
    }
  }

  async function handleHeal(item: ItemType) {
    if (isLocked) return;
    sfx.menuSelect();
    setMenuState('main');
    setPending(true);
    try {
      await actions.useItem(item as 'potion' | 'superpotion');
    } finally {
      setPending(false);
    }
  }

  async function handleSwitch(uid: string, free: boolean) {
    setMenuState('main');
    setPending(true);
    try {
      await actions.switchActive(uid, free);
    } finally {
      setPending(false);
    }
  }

  async function handleFlee() {
    if (isLocked) return;
    sfx.menuBack();
    setPending(true);
    try {
      await actions.flee();
    } finally {
      setPending(false);
    }
  }

  function handleContinue() {
    dispatch({ type: 'END_BATTLE' });
    onExit();
  }

  // Story trainer: after a faint with Pokémon left, "send the next one" restarts the same trainer (progress is kept)
  async function handleTrainerRetry() {
    if (pending || !battle?.story) return;
    setPending(true);
    try {
      const res = await actions.startTrainer(battle.story.trainer);
      if (!res.success) handleContinue();
    } finally {
      setPending(false);
    }
  }

  // Battle Gym: next floor / next Pokémon replaces this battle in place (no trip back to the roster)
  async function handleGymNext() {
    if (pending) return;
    setPending(true);
    try {
      const res = await actions.startGym();
      if (!res.success) {
        // run is still saved server-side — drop back to the roster where Resume lives
        handleContinue();
      }
    } finally {
      setPending(false);
    }
  }

  const menuMax = stage.wide ? 'max-h-56' : 'max-h-[34vh]';
  const showMenus = !endPhase && battle.phase !== 'force_switch';
  const menus = (
    <>
          {menuState === 'main' && battle.phase === 'player_choice' && !pending && (
            <div className="absolute -top-5 right-2 bg-retro-dark px-1">
              <Tip id="first-battle" title="Your turn">
                <p>Fight uses a move. Bag, Switch and a failed Run each cost your turn.</p>
              </Tip>
            </div>
          )}
          {menuState === 'main' && (
            <div className="grid grid-cols-4 gap-2 sm:gap-4">
              <button
                disabled={isLocked}
                onClick={() => { sfx.menuMove(); setMenuState('fight'); }}
                className="border border-retro-green/50 active:bg-retro-green active:text-retro-bg hover:bg-retro-green hover:text-retro-bg transition-colors flex flex-col items-center justify-center gap-0.5 py-2 uppercase tracking-tight sm:tracking-wide text-xs sm:text-base group disabled:opacity-30 disabled:pointer-events-none"
              >
                <Swords size={18} className="group-hover:animate-bounce" />
                <span className="truncate w-full text-center">{pending ? '...' : 'Fight'}</span>
              </button>
              <button
                disabled={isLocked}
                onClick={() => { sfx.menuMove(); setMenuState('bag'); }}
                className="border border-retro-green/50 active:bg-retro-green active:text-retro-bg hover:bg-retro-green hover:text-retro-bg transition-colors flex flex-col items-center justify-center gap-0.5 py-2 uppercase tracking-tight sm:tracking-wide text-xs sm:text-base group disabled:opacity-30 disabled:pointer-events-none"
              >
                <Backpack size={18} />
                <span className="truncate w-full text-center">Bag</span>
              </button>
              <button
                disabled={isLocked || benchable.length === 0}
                onClick={() => { sfx.menuMove(); setMenuState('switch'); }}
                className="border border-retro-green/50 active:bg-retro-green active:text-retro-bg hover:bg-retro-green hover:text-retro-bg transition-colors flex flex-col items-center justify-center gap-0.5 py-2 uppercase tracking-tight sm:tracking-wide text-xs sm:text-base group disabled:opacity-30 disabled:pointer-events-none"
              >
                <Repeat size={18} />
                <span className="truncate w-full text-center">Switch</span>
              </button>
              <button
                disabled={isLocked}
                onClick={handleFlee}
                className="border border-retro-green/50 active:bg-retro-green active:text-retro-bg hover:bg-retro-green hover:text-retro-bg transition-colors flex flex-col items-center justify-center gap-0.5 py-2 uppercase tracking-tight sm:tracking-wide text-xs sm:text-base group disabled:opacity-30 disabled:pointer-events-none"
              >
                <Footprints size={18} />
                <span className="truncate w-full text-center">{isGym ? 'Forfeit' : isStory ? 'No escape' : 'Run'}</span>
              </button>
            </div>
          )}

          {menuState === 'fight' && (
            <div className={`${menuMax} overflow-y-auto custom-scrollbar`}>
              <BackRow onBack={() => { sfx.menuBack(); setMenuState('main'); }} />
              {isServerBattle && active.megaReady && (
                <button
                  aria-pressed={megaArmed}
                  disabled={pending}
                  onClick={() => { sfx.menuSelect(); setMegaArmed((v) => !v); }}
                  className={`w-full mb-1.5 sm:mb-3 border-2 py-2 uppercase tracking-widest text-xs sm:text-base ${megaArmed ? 'bg-retro-green text-retro-bg border-retro-green' : 'border-retro-green/70'}`}
                >
                  {megaArmed ? `★ ${active.megaReady} on your next move` : `Mega Evolve: ${active.megaReady}`}
                </button>
              )}
              <div className="grid grid-cols-2 gap-1.5 sm:gap-3">
                {active.moves.map((move) => (
                  <button
                    key={move.id}
                    disabled={move.pp <= 0 || pending}
                    onClick={() => handleMove(move.id)}
                    className="border border-retro-green/50 hover:bg-retro-green hover:text-retro-bg transition-colors flex flex-col sm:flex-row sm:justify-between items-start sm:items-center gap-0 sm:gap-2 px-2 sm:px-6 py-1.5 sm:py-3 uppercase tracking-tight sm:tracking-wide text-xs sm:text-lg group disabled:opacity-30 disabled:pointer-events-none min-w-0 text-left"
                  >
                    <span className="truncate w-full">{move.name}</span>
                    <span className="text-[10px] sm:text-sm opacity-70 group-hover:text-retro-bg group-hover:opacity-100 shrink-0">
                      {isServerBattle ? move.type.toUpperCase() : `${move.pp}/${move.maxPp}`}
                    </span>
                  </button>
                ))}
                {Array.from({ length: Math.max(0, 4 - active.moves.length) }).map((_, idx) => (
                  <button
                    key={`empty-${idx}`}
                    disabled
                    className="hidden sm:flex border border-retro-green/20 text-retro-green/30 uppercase tracking-wide text-sm sm:text-lg items-center px-3 sm:px-6 py-3"
                  >
                    ---
                  </button>
                ))}
              </div>
            </div>
          )}

          {menuState === 'bag' && (
            <div className={`${menuMax} overflow-y-auto custom-scrollbar`}>
              <BackRow onBack={() => { sfx.menuBack(); setMenuState('main'); }} />
              <div className="grid grid-cols-2 gap-2 sm:gap-3">
                <div className="space-y-1.5">
                  <p className="text-xs uppercase opacity-60 flex items-center gap-1"><Target size={12} /> Capture</p>
                  {BALL_ITEMS.map((item) => (
                    <button
                      key={item}
                      disabled={state.inventory[item] <= 0 || pending || isBoss || isGym || isStory}
                      onClick={() => handleCatch(item)}
                      className="w-full border border-retro-green/50 px-2 sm:px-3 py-1.5 flex justify-between items-center gap-2 hover:bg-retro-green hover:text-retro-bg uppercase text-[11px] sm:text-sm disabled:opacity-30 disabled:pointer-events-none min-w-0"
                    >
                      <span className="truncate">{item}</span>
                      <span className="opacity-70 shrink-0">x{state.inventory[item]}</span>
                    </button>
                  ))}
                </div>
                <div className="space-y-1.5">
                  <p className="text-xs uppercase opacity-60">Restore</p>
                  {HEAL_ITEMS.map((item) => (
                    <button
                      key={item}
                      disabled={state.inventory[item] <= 0 || pending}
                      onClick={() => handleHeal(item)}
                      className="w-full border border-retro-green/50 px-2 sm:px-3 py-1.5 flex justify-between items-center gap-2 hover:bg-retro-green hover:text-retro-bg uppercase text-[11px] sm:text-sm disabled:opacity-30 disabled:pointer-events-none min-w-0"
                    >
                      <span className="truncate">{item}</span>
                      <span className="opacity-70 shrink-0">x{state.inventory[item]}</span>
                    </button>
                  ))}
                  {isServerBattle && (state.extras?.exp_all ?? 0) > 0 && (
                    <>
                      <p className="text-xs uppercase opacity-60 flex items-center gap-1 pt-1"><Sparkles size={12} /> Gear</p>
                      <button
                        disabled={pending}
                        onClick={() => actions.toggleExpAll()}
                        className={`w-full border-2 px-3 py-2 flex justify-between items-center gap-2 uppercase text-xs sm:text-sm disabled:opacity-30 min-w-0 ${
                          battle.useExpAll ? 'bg-retro-green text-retro-bg border-retro-green' : 'border-retro-green/50 hover:bg-retro-green hover:text-retro-bg'
                        }`}
                      >
                        <span className="truncate">EXP ALL {battle.useExpAll ? 'ON' : 'OFF'}</span>
                        <span className="opacity-70 shrink-0">x{state.extras.exp_all}</span>
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          )}

          {menuState === 'switch' && (
            <div className={`${menuMax} overflow-y-auto custom-scrollbar`}>
              <BackRow onBack={() => { sfx.menuBack(); setMenuState('main'); }} />
              <div className="grid grid-cols-2 gap-2 sm:gap-3">
                {benchable.map((m) => (
                  <button
                    key={m.uid}
                    onClick={() => handleSwitch(m.uid, false)}
                    className="border border-retro-green/50 px-2 sm:px-4 py-2 hover:bg-retro-green hover:text-retro-bg uppercase tracking-wide text-left text-xs sm:text-sm min-w-0"
                  >
                    <span className="truncate block">{m.name}</span>
                    <span className="opacity-70 text-xs">Lv.{m.level} — {m.hp}/{m.maxHp} HP</span>
                  </button>
                ))}
              </div>
            </div>
          )}
    </>
  );
  const enemyCard = (
    <>
          <div className="flex justify-end w-full">
            <div className="w-full max-w-md">
              <StatCard monster={battle.enemy} isOpponent compact />
            </div>
          </div>

    </>
  );
  const ourCard = (
    <>
          <div className="flex justify-start w-full">
            <div className="w-full max-w-md">
              <StatCard monster={active} showXp compact />
            </div>
          </div>

    </>
  );
  const banners = (
    <>
          {isBoss && (
            <div className="border-2 border-retro-alert/70 bg-retro-alert/10 text-retro-alert px-3 py-1 text-xs uppercase tracking-widest flex items-center gap-2">
              <Skull size={14} /> Daily Boss — can't be captured
            </div>
          )}
          {battle.story && (
            <div className="border-2 border-retro-green/60 bg-retro-green/10 px-3 py-1 text-xs uppercase tracking-widest flex items-center gap-2">
              <Landmark size={14} />
              {battle.story.name} — {battle.story.title}
              <span className="ml-auto opacity-70">{Math.min(battle.story.idx + 1, battle.story.size)}/{battle.story.size}</span>
            </div>
          )}
          {battle.gym && (
            <div className="border-2 border-retro-green/60 bg-retro-green/10 px-3 py-1 text-xs uppercase tracking-widest flex items-center gap-2">
              <Landmark size={14} />
              {battle.gym.leader ? `${battle.gym.gym} Gym — Leader ${battle.gym.trainer}` : `Gym Floor ${battle.gym.floor} — ${battle.gym.trainer}`}
            </div>
          )}

    </>
  );
  const logEl = (
<TerminalLog log={battle.log} heightClass={stage.wide ? "h-36" : "h-16 sm:h-28"} />
  );
  const forceSwitch = (
    <>
          {battle.phase === 'force_switch' && (
            <div className="border-2 border-retro-alert/60 bg-retro-dark p-3 sm:p-4 box-glow-alert">
              <p className="uppercase tracking-widest text-retro-alert mb-3 text-sm sm:text-base">Choose a replacement:</p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {state.party.filter((m) => m.hp > 0).map((m) => (
                  <button
                    key={m.uid}
                    onClick={() => handleSwitch(m.uid, true)}
                    className="border-2 border-retro-green/50 px-4 py-3 hover:bg-retro-green hover:text-retro-bg uppercase tracking-wide text-left text-sm sm:text-base"
                  >
                    {m.name} <span className="opacity-70 text-xs sm:text-sm block sm:inline">Lv.{m.level} — {m.hp}/{m.maxHp} HP</span>
                  </button>
                ))}
              </div>
            </div>
          )}

    </>
  );
  const endPanel = (
    <>
          {endPhase && (
            <div className="border-2 border-retro-green/60 bg-retro-dark p-4 sm:p-6 box-glow text-center space-y-4">
              <p className="text-lg sm:text-2xl uppercase tracking-widest text-glow">
                {battle.phase === 'victory' && 'Victory'}
                {battle.phase === 'defeat' && (battle.gym && battle.gym.outcome && !battle.gym.outcome.runOver ? 'Pokémon Down' : 'Blacked Out')}
                {battle.phase === 'caught' && 'Capture Successful'}
                {battle.phase === 'fled' && 'Retreated'}
              </p>
              {battle.story?.outcome && (
                <div className="text-sm space-y-1 text-left max-w-sm mx-auto border-2 border-retro-green/30 p-3">
                  {battle.story.outcome.won ? (
                    <>
                      <p className="uppercase tracking-widest">{battle.story.name} defeated</p>
                      {battle.story.outcome.win && <p className="italic opacity-80">“{battle.story.outcome.win}”</p>}
                      <p className="flex justify-between"><span className="opacity-70">Credits</span><span>+{battle.story.outcome.coins}</span></p>
                      {battle.story.outcome.badge && (
                        <p className="text-retro-green uppercase tracking-widest">🏅 {battle.story.outcome.badge} earned</p>
                      )}
                      {battle.story.outcome.items && Object.entries(battle.story.outcome.items).map(([name, qty]) => (
                        <p key={name} className="flex justify-between"><span className="opacity-70 uppercase">{name.replace('_', ' ')}</span><span>x{qty}</span></p>
                      ))}
                      {battle.story.outcome.complete && (
                        <p className="uppercase tracking-widest text-retro-green pt-1">🏆 You are the Champion!{battle.story.outcome.unlockedRegion ? ` ${battle.story.outcome.unlockedRegion} unlocked.` : ''}</p>
                      )}
                    </>
                  ) : battle.story.outcome.blackout ? (
                    <p className="uppercase tracking-widest text-retro-alert">Blacked out — you woke up in {battle.story.outcome.location}. Team healed.</p>
                  ) : (
                    <p className="uppercase tracking-widest text-retro-alert">
                      {battle.story.outcome.remaining} Pokémon left — send in the next one
                    </p>
                  )}
                </div>
              )}
              {battle.story?.outcome && !battle.story.outcome.won && !battle.story.outcome.blackout && (
                <button
                  onClick={handleTrainerRetry}
                  disabled={pending}
                  className="border-2 border-retro-green px-8 py-2 bg-retro-green text-retro-bg uppercase tracking-widest disabled:opacity-50"
                >
                  Send Next Pokémon
                </button>
              )}
              {battle.gym?.outcome && (
                <div className="text-sm space-y-1 text-left max-w-sm mx-auto border-2 border-retro-green/30 p-3">
                  {battle.gym.outcome.won ? (
                    <>
                      <p className="uppercase tracking-widest">Floor {battle.gym.floor} cleared</p>
                      <p className="flex justify-between"><span className="opacity-70">Battle Points</span><span>+{battle.gym.outcome.bp}</span></p>
                      <p className="flex justify-between"><span className="opacity-70">Credits</span><span>+{battle.gym.outcome.coins}</span></p>
                      {battle.gym.outcome.badge && (
                        <p className="text-retro-green uppercase tracking-widest">🏅 {battle.gym.outcome.badge} earned</p>
                      )}
                      <p className="opacity-70 text-xs pt-1">Team healed (a critical Pokémon still needs Nurse Joy). No XP in the gym.</p>
                    </>
                  ) : battle.gym.outcome.runOver ? (
                    <>
                      <p className="uppercase tracking-widest text-retro-alert">Run over</p>
                      <p className="flex justify-between"><span className="opacity-70">Floors cleared</span><span>{battle.gym.outcome.floorsCleared}</span></p>
                      <p className="flex justify-between"><span className="opacity-70">Best</span><span>{battle.gym.outcome.best}</span></p>
                    </>
                  ) : (
                    <p className="uppercase tracking-widest text-retro-alert">
                      {battle.gym.outcome.remaining} Pokémon left — send in the next one
                    </p>
                  )}
                </div>
              )}
              {battle.gym?.outcome && !battle.gym.outcome.runOver && battle.phase !== 'fled' && (
                <button
                  onClick={handleGymNext}
                  disabled={pending}
                  className="border-2 border-retro-green px-8 py-2 bg-retro-green text-retro-bg uppercase tracking-widest disabled:opacity-50"
                >
                  {battle.gym.outcome.won ? `Next Floor (${battle.gym.floor + 1})` : 'Send Next Pokémon'}
                </button>
              )}
              {battle.phase === 'victory' && battle.rewards && (
                <div className="text-sm space-y-1 text-left max-w-sm mx-auto border-2 border-retro-green/30 p-3">
                  {battle.rewards.boss && (
                    <p className="text-retro-alert uppercase tracking-widest">
                      Boss defeated{battle.rewards.flawless ? ' — flawless bonus!' : ''}
                    </p>
                  )}
                  <p className="flex justify-between"><span className="opacity-70">Credits</span><span>+{battle.rewards.coins}</span></p>
                  <p className="flex justify-between">
                    <span className="opacity-70">XP</span>
                    <span>
                      +{battle.rewards.xp}
                      {battle.rewards.expAll.used && ` (${battle.rewards.expAll.perPokemon} each x${battle.rewards.expAll.count})`}
                      {!battle.rewards.expAll.used && !!battle.rewards.expAll.benchCount && ` (+${battle.rewards.expAll.benchXp} each for ${battle.rewards.expAll.benchCount} teammate${battle.rewards.expAll.benchCount > 1 ? 's' : ''})`}
                    </span>
                  </p>
                  {battle.rewards.items.map(([name, qty]) => (
                    <p key={name} className="flex justify-between">
                      <span className="opacity-70 uppercase">{name.replace('_', ' ')}</span><span>x{qty}</span>
                    </p>
                  ))}
                  {battle.rewards.expAll.levelUps.map((line) => (
                    <p key={line} className="text-retro-green">{line}</p>
                  ))}
                </div>
              )}
              <button
                onClick={handleContinue}
                className="border-2 border-retro-green px-8 py-2 hover:bg-retro-green hover:text-retro-bg uppercase tracking-widest"
              >
                {battle.gym?.outcome && !battle.gym.outcome.runOver && battle.phase !== 'fled' ? 'Leave (run is saved)' : battle.story?.outcome && !battle.story.outcome.won && !battle.story.outcome.blackout ? 'Leave (progress is kept)' : 'Continue'}
              </button>
            </div>
          )}
    </>
  );

  // Wide screens (desktop, landscape): one fixed-size stage scaled to fit, controls beside the Pokémon.
  if (stage.wide) {
    return (
      <div className="w-full h-full flex flex-col overflow-hidden">
        <div ref={setHost} className="flex-1 min-h-0 overflow-y-auto custom-scrollbar">
          <div className="min-h-full flex items-center justify-center">
            <div style={{ width: STAGE_W * stage.scale, height: stage.natural * stage.scale }}>
              <div ref={setInner} style={{ width: STAGE_W, transform: `scale(${stage.scale})`, transformOrigin: 'top left' }} className="p-4 space-y-3">
                {banners}
                <div className="grid grid-cols-[minmax(0,1fr)_minmax(0,380px)] gap-4 items-start">
                  <div className="space-y-4">
                    {enemyCard}
                    {ourCard}
                  </div>
                  <div className="space-y-3">
                    {logEl}
                    {forceSwitch}
                    {endPanel}
                    {showMenus && (
                      <div className="border border-retro-green/40 bg-retro-dark p-3 relative">
                        {menus}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full h-full flex flex-col overflow-hidden">
      {/* scrolls independently so short viewports never clip content behind the action menu below */}
      <div ref={setHost} className="flex-1 min-h-0 overflow-y-auto custom-scrollbar">
        <div className="w-full max-w-4xl mx-auto flex flex-col p-2 sm:p-6 lg:p-10 gap-2 sm:gap-4">
          {banners}
          {enemyCard}
          {logEl}
          {ourCard}
          {forceSwitch}
          {endPanel}
        </div>
      </div>

      {/* action dock: pinned to the bottom for thumbs on narrow screens */}
      {showMenus && (
        <div className="shrink-0 border-t border-retro-green/40 bg-retro-dark p-2 sm:p-4 relative pb-[max(0.5rem,env(safe-area-inset-bottom))]">
          {menus}
        </div>
      )}
    </div>
  );
}
