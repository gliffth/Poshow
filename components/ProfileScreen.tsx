"use client";

import { useEffect, useState } from 'react';
import { Award, Book, Package, Sparkles, Swords, Trophy, UserCircle, Wallet } from 'lucide-react';
import { getTrainerProfile, type TrainerProfile } from '@/lib/apiClient';
import { useGame } from '@/store/GameContext';
import { SPECIES_DB } from '@/lib/gameData';
import { PokeSprite, TypeChips } from '@/components/pvp/PokeSprite';
import { PokeballIcon } from '@/components/terminal/PokeballIcon';

function titleFor(p: TrainerProfile | null, caught: number): string {
  if (!p) return 'Trainer';
  const badges = p.badges.filter((b) => b.earned).length;
  if (p.champion) return 'Champion';
  if (p.shinies > 0 && badges < 8) return 'Shiny Hunter';
  if (badges >= 8) return 'Badge Master';
  if (badges >= 4) return 'Gym Challenger';
  if (caught >= 50) return 'Dex Hunter';
  if (p.battles_won >= 10) return 'Rising Trainer';
  return 'Rookie Trainer';
}

function Section({ title, icon, children }: { title: string; icon: React.ReactNode; children: React.ReactNode }) {
  return (
    <section className="border border-retro-green/40 bg-retro-dark p-3 sm:p-4 space-y-3">
      <h2 className="flex items-center gap-2 uppercase tracking-widest text-xs sm:text-sm text-retro-green/80">{icon}{title}</h2>
      {children}
    </section>
  );
}

function Stat({ icon, label, value }: { icon: React.ReactNode; label: string; value: string | number }) {
  return (
    <div className="border border-retro-green/20 p-2 sm:p-3 flex items-center gap-2 sm:gap-3 min-w-0">
      <div className="text-retro-green/70 shrink-0">{icon}</div>
      <div className="min-w-0">
        <p className="text-[11px] opacity-60 uppercase truncate">{label}</p>
        <p className="text-base sm:text-lg truncate">{value}</p>
      </div>
    </div>
  );
}

export function ProfileScreen() {
  const { state, serverAvailable } = useGame();
  const [profile, setProfile] = useState<TrainerProfile | null>(null);
  const totalSpecies = Object.keys(SPECIES_DB).length;
  const caughtCount = Object.values(state.pokedex).filter((e) => e.caught).length;
  const inventoryTotal = Object.values(state.inventory).reduce((a, b) => a + b, 0);

  useEffect(() => {
    if (!serverAvailable || !state.guestUserId) return;
    getTrainerProfile(state.guestUserId).then(setProfile).catch(() => setProfile(null));
  }, [serverAvailable, state.guestUserId, state.party]);

  const earned = profile?.badges.filter((b) => b.earned).length ?? 0;
  const since = profile?.created ? new Date(profile.created) : null;
  const days = since && !Number.isNaN(since.getTime()) ? Math.max(1, Math.round((Date.now() - since.getTime()) / 86400000)) : null;
  const facts: string[] = [];
  if (profile) {
    if (profile.favorite_type) facts.push(`Favourite type: ${profile.favorite_type} (${profile.favorite_type_count} of your Pokémon)`);
    if (profile.shinies > 0) facts.push(`${profile.shinies} shiny ✨ in your collection`);
    if (profile.nicknamed > 0) facts.push(`You've renamed ${profile.nicknamed} Pokémon`);
    if (days) facts.push(`Trainer for ${days} day${days > 1 ? 's' : ''}`);
    if (profile.pvp.wins + profile.pvp.losses > 0) facts.push(`PvP record ${profile.pvp.wins}W ${profile.pvp.losses}L`);
  }

  return (
    <div className="w-full max-w-2xl mx-auto h-full flex flex-col gap-4 p-3 sm:p-6 lg:p-10 overflow-y-auto custom-scrollbar">
      <div className="relative border-2 border-retro-green p-4 sm:p-6 bg-retro-dark box-glow">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 border border-retro-green/50 flex items-center justify-center bg-retro-bg shrink-0">
            <UserCircle size={40} />
          </div>
          <div className="min-w-0">
            <p className="font-pixel text-sm leading-relaxed truncate">{state.trainerName}</p>
            <p className="text-xs uppercase tracking-widest text-retro-green/70">{titleFor(profile, caughtCount)}</p>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-2 sm:gap-3 mt-4">
          <Stat icon={<Wallet size={16} />} label="Credits" value={state.currency} />
          <Stat icon={<PokeballIcon size={16} />} label="Party" value={`${state.party.length} / 6`} />
          <Stat icon={<Book size={16} />} label="Dex" value={`${caughtCount} / ${totalSpecies}`} />
          <Stat icon={<Package size={16} />} label="Items" value={inventoryTotal} />
        </div>
      </div>

      {profile && (
        <>
          <Section title={`Badges ${earned}/${profile.badges.length}`} icon={<Award size={14} />}>
            <ul className="grid grid-cols-4 gap-2" aria-label="Gym badges">
              {profile.badges.map((b, i) => (
                <li key={i} title={b.earned ? `${b.badge} — ${b.leader}` : 'Not earned yet'}
                  className={`aspect-square flex flex-col items-center justify-center text-center p-1 border ${b.earned ? 'border-retro-green bg-retro-green/10' : 'border-dashed border-retro-green/25 opacity-50'}`}>
                  <Award size={22} className={b.earned ? '' : 'opacity-40'} />
                  <span className="text-[10px] leading-tight mt-1 uppercase truncate w-full">{b.earned ? b.badge.replace(/ badge$/i, '') : '???'}</span>
                </li>
              ))}
            </ul>
            {profile.champion && <p className="text-xs uppercase tracking-widest">★ Champion of the region</p>}
          </Section>

          {profile.best && (
            <Section title="Best Pokémon" icon={<Trophy size={14} />}>
              <div className="flex items-center gap-3">
                <div className="w-24 h-24 sm:w-28 sm:h-28 shrink-0 bg-retro-bg border border-retro-green/30">
                  <PokeSprite dexId={profile.best.dex_id} species={profile.best.species} size="fill" />
                </div>
                <div className="min-w-0 space-y-1.5">
                  <p className="font-pixel text-xs sm:text-sm leading-relaxed truncate uppercase">{profile.best.name}{profile.best.shiny ? ' ★' : ''}</p>
                  <p className="text-lg">Lv.{profile.best.level}</p>
                  <TypeChips types={profile.best.types} />
                </div>
              </div>
            </Section>
          )}

          <Section title="Most used in battle" icon={<Swords size={14} />}>
            {profile.most_used.length === 0 ? (
              <p className="text-sm opacity-60">Win a battle and your favourites will show up here.</p>
            ) : (
              <ol className="space-y-2">
                {profile.most_used.map((m, i) => (
                  <li key={m.species} className="flex items-center gap-3">
                    <span className="w-5 text-center opacity-60">{i + 1}</span>
                    <div className="w-12 h-12 shrink-0 bg-retro-bg border border-retro-green/30"><PokeSprite dexId={m.dex_id} species={m.species} size="fill" /></div>
                    <span className="flex-1 min-w-0 truncate uppercase">{m.species}</span>
                    <span className="text-sm opacity-70 shrink-0">{m.count} win{m.count > 1 ? 's' : ''}</span>
                  </li>
                ))}
              </ol>
            )}
          </Section>

          <Section title="Little things" icon={<Sparkles size={14} />}>
            <div className="grid grid-cols-2 gap-2">
              <Stat icon={<Swords size={16} />} label="Battles won" value={profile.battles_won} />
              <Stat icon={<PokeballIcon size={16} />} label="Pokémon owned" value={profile.owned} />
            </div>
            <ul className="text-sm space-y-1 opacity-85">
              {facts.map((f) => <li key={f}>• {f}</li>)}
            </ul>
          </Section>
        </>
      )}
    </div>
  );
}
