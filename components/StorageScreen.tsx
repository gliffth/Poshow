"use client";

import { useCallback, useEffect, useState } from 'react';
import { getStorage, storageDeposit, storageWithdraw, type StorageMon, type StorageResponse } from '@/lib/apiClient';
import { MonPanel } from '@/components/pokemon/MonPanel';
import { MonTile } from '@/components/pokemon/MonTile';
import { useGame } from '@/store/GameContext';
import { Hint } from '@/components/Hint';
import { Tip } from '@/components/Tip';

/** Team (max 6) and the PC box. Every action is validated by the server; this screen only shows its answer. */
export function StorageScreen({ mode = 'both' }: { mode?: 'team' | 'storage' | 'both' }) {
  const { state, actions, serverAvailable } = useGame();
  const [data, setData] = useState<StorageResponse | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    if (!serverAvailable || !state.guestUserId) return;
    try {
      setError('');
      setData(await getStorage(state.guestUserId));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't reach the server.");
    }
  }, [serverAvailable, state.guestUserId]);

  useEffect(() => { void load(); }, [load]);

  async function move(mon: StorageMon, direction: 'deposit' | 'withdraw') {
    if (busy) return;
    setBusy(true);
    setMessage('');
    setError('');
    try {
      const fn = direction === 'deposit' ? storageDeposit : storageWithdraw;
      const res = await fn(state.guestUserId, mon.id);
      setData(res);
      setMessage(res.message);
      if (mode === 'storage') setSelectedId(null);
      await actions.refreshRoster();        // keep the party everywhere else in sync with the server
    } catch (e) {
      setError(e instanceof Error ? e.message : 'That did not work.');   // e.g. "Your team is full"
    } finally {
      setBusy(false);
    }
  }

  if (!serverAvailable) {
    return (
      <div className="w-full max-w-2xl mx-auto p-6 text-center opacity-70">
        The storage box needs a server connection.
      </div>
    );
  }

  const teamLimit = data?.team_limit ?? 6;
  const inTeam = data?.team.find((m) => m.id === selectedId);
  const inBox = data?.box.find((m) => m.id === selectedId);
  const selected = inTeam ?? inBox ?? (mode === 'team' ? data?.team[0] : undefined);
  const selectedInTeam = selected ? data?.team.some((m) => m.id === selected.id) : false;

  return (
    <div className="w-full max-w-2xl mx-auto p-3 sm:p-4 flex flex-col gap-4 overflow-y-auto custom-scrollbar">
      {message && <div className="border border-retro-green p-2 text-sm">{message}</div>}
      {error && (
        <div className="border border-retro-alert text-retro-alert p-2 text-sm flex justify-between gap-2">
          <span>{error}</span>
          <button className="underline" onClick={() => void load()}>retry</button>
        </div>
      )}

      {mode !== 'storage' && (
        <section>
          <h2 className="uppercase tracking-wide mb-1">Team ({data?.team.length ?? 0}/{teamLimit}) <Hint term="storage" />{data && data.team.length >= teamLimit && <> <Tip id="full-team" title="Team is full"><p>Store a Pokémon to make room for another.</p></Tip></>}</h2>
          <p className="text-xs opacity-60 mb-2">The Pokémon you take into battle. Tap one to inspect it.</p>
          <div className="grid grid-cols-6 gap-1.5" role="list" aria-label="Team">
            {data?.team.map((m) => (
              <MonTile key={m.id} mon={m} selected={selected?.id === m.id} onSelect={setSelectedId} />
            ))}
            {Array.from({ length: Math.max(0, teamLimit - (data?.team.length ?? 0)) }).map((_, i) => (
              <div key={`empty-${i}`} aria-hidden className="aspect-square border border-dashed border-retro-green/20" />
            ))}
          </div>
        </section>
      )}

      {selected && (
        <MonPanel
          mon={selected}
          canHold={selectedInTeam}
          onChanged={() => void load()}
          action={{
            label: selectedInTeam ? 'Store in box' : 'Move to team',
            onClick: () => void move(selected, selectedInTeam ? 'deposit' : 'withdraw'),
            disabled: busy,
          }}
        />
      )}

      {mode !== 'team' && (
        <section>
          <h2 className="uppercase tracking-wide mb-1">Storage ({data?.box.length ?? 0})</h2>
          <p className="text-xs opacity-60 mb-2">Pokémon you own that aren&apos;t on your team. Tap one to inspect it.</p>
          {data && data.box.length === 0 && <p className="opacity-60 text-sm">Nothing stored yet.</p>}
          <div className="grid grid-cols-4 sm:grid-cols-6 gap-2" role="list" aria-label="Storage">
            {data?.box.map((m) => (
              <MonTile key={m.id} mon={m} showName selected={selected?.id === m.id} onSelect={setSelectedId} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
