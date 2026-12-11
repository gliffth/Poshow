"use client";

import { useGame } from '@/store/GameContext';
import * as api from '@/lib/apiClient';
import { ApiError } from '@/lib/apiClient';
import { usePrefs } from '@/lib/prefs';
import { EvolutionPlayer } from '@/components/anim/EvolutionPlayer';

/**
 * The real evolution scene. The species only changes on the SERVER once the player agrees (one atomic call), and
 * "Not now" leaves it pending: the Roster keeps its Evolve button. The animation itself is EvolutionPlayer.
 */
export function EvolutionScene() {
  const { evolutionQueue, dismissEvolution, actions, state } = useGame();
  const [prefs] = usePrefs();
  const cur = evolutionQueue[0];
  if (!cur || state.battle) return null;           // never in the middle of a battle

  return (
    <EvolutionPlayer
      from={cur.from}
      to={cur.to}
      nickname={cur.nickname}
      strobe={prefs.flicker && prefs.cutscenes}
      resetKey={cur.id}
      onEvolve={() => api.evolve(state.guestUserId, cur.id, cur.to).then(() => null, (e) => (e instanceof ApiError ? e.message : 'It could not evolve.'))}
      onRevealed={() => actions.refreshRoster()}
      onDecline={() => dismissEvolution(cur.id)}
      onClose={() => dismissEvolution(cur.id)}
    />
  );
}
