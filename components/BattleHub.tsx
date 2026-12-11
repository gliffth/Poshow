"use client";

import { useEffect, useState } from 'react';
import { Landmark, Skull } from 'lucide-react';
import { getBossToday, gymStatus, type BossInfo } from '@/lib/apiClient';
import type { GymStatus } from '@/lib/types';
import { DuelsAndTrades } from '@/components/DuelsAndTrades';
import { SparringPanel } from '@/components/SparringPanel';
import { useGame } from '@/store/GameContext';

/** Everything fought on purpose: the daily boss, the Battle Gym, duels, trades and the ranking. */
export function BattleHub({ onEncounter }: { onEncounter: () => void }) {
  const { state, actions, serverAvailable } = useGame();
  const [boss, setBoss] = useState<BossInfo | null>(null);
  const [bossBusy, setBossBusy] = useState(false);
  const [gym, setGym] = useState<GymStatus | null>(null);
  const [gymBusy, setGymBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [arenaKey, setArenaKey] = useState(0);
  const canFight = state.party.some((m) => m.hp > 0);

  useEffect(() => {
    if (!serverAvailable) { setBoss(null); return; }
    let cancelled = false;
    getBossToday(state.guestUserId)
      .then((b) => { if (!cancelled) setBoss(b); })
      .catch(() => { if (!cancelled) setBoss(null); });
    return () => { cancelled = true; };
  }, [serverAvailable, state.guestUserId, state.party]);

  useEffect(() => {
    if (!serverAvailable) { setGym(null); return; }
    let cancelled = false;
    gymStatus(state.guestUserId)
      .then((g) => { if (!cancelled) setGym(g); })
      .catch(() => { if (!cancelled) setGym(null); });
    return () => { cancelled = true; };
  }, [serverAvailable, state.guestUserId, state.party]);

  async function handleBoss() {
    if (bossBusy) return;
    setBossBusy(true);
    setNotice('');
    try {
      const res = await actions.startBoss();
      if (res.success) onEncounter();
      else setNotice(res.message ?? "Couldn't start the boss fight.");
    } finally {
      setBossBusy(false);
    }
  }

  async function handleGym() {
    if (gymBusy) return;
    setGymBusy(true);
    setNotice('');
    try {
      const res = await actions.startGym();
      if (res.success) onEncounter();
      else setNotice(res.message ?? "Couldn't enter the gym.");
    } finally {
      setGymBusy(false);
    }
  }

  return (
    <div className="w-full max-w-3xl mx-auto p-3 sm:p-6 lg:p-10 space-y-4">
      <div className="border-b border-retro-green/40 pb-3">
        <h1 className="font-pixel text-base sm:text-lg lg:text-xl leading-relaxed mb-1">Battle</h1>
        <p className="text-retro-green/70 text-sm uppercase tracking-widest">Boss · Gym · Duels · Trades</p>
      </div>

      {!serverAvailable && (
        <p className="text-sm opacity-70">Battles need a connection to the server.</p>
      )}

      {notice && <div className="border-2 border-retro-alert p-2 text-xs text-retro-alert bg-retro-alert/10">{notice}</div>}

      {serverAvailable && boss && (
        <div className="border border-retro-alert/50 bg-retro-dark p-3 space-y-2">
          <p className="flex items-center gap-2 uppercase tracking-widest text-retro-alert text-sm">
            <Skull size={16} /> Daily Boss
          </p>
          <p className="text-lg uppercase">{boss.name} <span className="opacity-70 text-sm">Lv.{boss.level}</span></p>
          <p className="text-xs opacity-70">
            {boss.ability ? `Ability: ${boss.ability} · ` : ''}Reward up to {boss.coin_reward} credits + {boss.xp_reward} XP
          </p>
          <button
            onClick={handleBoss}
            disabled={boss.claimed_today || bossBusy || !canFight}
            className="w-full border-2 border-retro-alert/70 py-2 uppercase tracking-widest text-sm hover:bg-retro-alert hover:text-retro-bg disabled:opacity-30 disabled:pointer-events-none"
          >
            {boss.claimed_today ? 'Defeated today — back at 00:00 UTC' : bossBusy ? 'Engaging...' : 'Challenge'}
          </button>
        </div>
      )}

      {serverAvailable && gym && (
        <div className="border border-retro-green/50 bg-retro-dark p-4 space-y-2">
          <p className="flex items-center gap-2 uppercase tracking-widest text-sm">
            <Landmark size={16} /> Battle Gym
          </p>
          <p className="text-xs opacity-70">
            Best floor {gym.best} · {gym.bp} BP
            {gym.in_run ? ` · Run in progress (floor ${gym.floor})` : ''}
          </p>
          <p className="text-sm">
            {gym.next_is_leader && gym.leader
              ? `Next: ${gym.leader.gym} Gym Leader ${gym.leader.name} (Lv.${gym.next_level})`
              : `Next: Floor ${gym.next_floor} trainer (Lv.${gym.next_level})`}
          </p>
          <button
            onClick={handleGym}
            disabled={gymBusy || !canFight}
            className="w-full border border-retro-green/60 py-2 uppercase tracking-widest text-sm hover:bg-retro-green hover:text-retro-bg disabled:opacity-30 disabled:pointer-events-none"
          >
            {gymBusy ? 'Entering...' : gym.in_run ? 'Resume Run' : 'Enter Gym'}
          </button>
        </div>
      )}

      {serverAvailable && <SparringPanel onStarted={() => setArenaKey((k) => k + 1)} />}

      {serverAvailable && (
        <div className="border border-retro-green/30 p-2">
          <p className="px-1 pb-2 uppercase text-xs tracking-widest opacity-80">Duels &amp; Trades</p>
          <DuelsAndTrades key={arenaKey} />
        </div>
      )}
    </div>
  );
}
