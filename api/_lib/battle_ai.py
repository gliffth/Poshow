"""
Opponent AI for trainers, gym leaders, bosses and the Elite Four.

Wild Pokémon keep picking at random. Everything else scores every usable move against the current
board state and plays the best one:

  * damage: the real damage formula (STAB, type chart, stages, burn, abilities' effect on power are
    ignored) at the average roll, as a fraction of the defender's remaining HP — a KO scores highest
  * accuracy: expected damage is weighted by hit chance
  * priority: a priority move that finishes the target gets a big bonus
  * status moves: worth it when they would land (target has no status and isn't immune) and the
    battle isn't about to end; healing when low; setup (+Atk/+SpA/+Spe) only when healthy and not
    already boosted; debuffs rarely
  * no suicide plays: self-KO moves only as a last resort; recharge moves penalised
  * a little noise so fights aren't perfectly predictable (higher-level trainers use less)

It reads the SAME rules as the battle engine, so what the AI "thinks" a move does is what it does.
"""

import random
from typing import List, Optional

import rules

SETUP_STATS = {"atk", "spa", "spe", "def", "spd"}


def _expected_damage(bs, att, dfn, move) -> float:
    if move.power <= 0:
        return 0.0
    dmg = bs.calc_damage(att, dfn, move, roll=0.925, crit=False)
    acc = 1.0 if not move.accuracy else min(1.0, move.accuracy * att.acc_mult() / dfn.eva_mult() / 100)
    return dmg * acc


def _score(bs, att, dfn, move) -> float:
    dmg = _expected_damage(bs, att, dfn, move)
    hp_frac = att.hp / max(1, att.max_hp)
    foe_frac = dfn.hp / max(1, dfn.max_hp)
    score = 0.0

    if move.power > 0:
        frac = dmg / max(1, dfn.hp)
        score += min(frac, 1.0) * 100
        if dmg >= dfn.hp:                           # a clean KO beats everything
            score += 120
            if move.priority > 0:
                score += 40
        eff = move.get_type_effectiveness(dfn.types)
        if eff == 0:
            return -1000.0
        if eff > 1:
            score += 8
        for fx in move.fx:
            kind = fx[0]
            if kind == "selfko":
                score -= 90 if hp_frac > 0.25 else 0
            elif kind == "recharge":
                score -= 20 if dmg < dfn.hp else 0
            elif kind == "recoil":
                score -= 6
            elif kind == "drain":
                score += 10 * (1 - hp_frac)
            elif kind == "status" and not dfn.status and dfn.hp > 0:
                score += fx[2] / 100 * 12
            elif kind == "flinch":
                score += fx[1] / 100 * 5
        return score

    # ---- status / setup moves ----
    for fx in move.fx:
        kind = fx[0]
        if kind == "heal":
            if hp_frac < 0.45:
                score += 70 * (1 - hp_frac)
            else:
                score -= 40
        elif kind == "status":
            code = fx[1]
            if dfn.status or foe_frac < 0.25:
                score -= 40
            elif any(t in dfn.types for t in __import__("battle_system").STATUS_IMMUNE.get(code, ())):
                score -= 60
            else:
                score += {"slp": 38, "par": 30, "brn": 28, "tox": 30, "psn": 22, "frz": 36}.get(code, 20)
        elif kind == "stage":
            _, stat, n, _chance, who = fx
            have = att.stages.get(stat, 0) if who == "self" else dfn.stages.get(stat, 0)
            if who == "self" and n > 0 and stat in SETUP_STATS:
                if hp_frac > 0.6 and have < 2:
                    score += 24 - 8 * have
                else:
                    score -= 25
            elif who == "foe" and n < 0:
                score += 6 if have > -2 and foe_frac > 0.5 else -20
            else:
                score -= 15
        elif kind == "confuse":
            score += 14 if dfn.confused == 0 else -20
    return score - 5 if score == 0 else score


def skill_noise(skill: int) -> float:
    """Score noise for a skill of 1-100: sloppy at the bottom, almost exact at the top."""
    return 2 + 38 * (1 - max(1, min(100, skill)) / 100)


def blunder_chance(skill: int) -> float:
    """Chance to play a random legal move instead of the best one."""
    return 0.35 * (1 - max(1, min(100, skill)) / 100) ** 1.5


def choose_move(bs, usable: List, skill: Optional[int] = None) -> object:
    """The best move by score. `skill` (1-100, sparring only) sets how sharp the choice is; None keeps the
    level-based noise that trainers, gym leaders and bosses use."""
    att, dfn = bs.o, bs.p
    if skill is not None and len(usable) > 1 and random.random() < blunder_chance(skill):
        return random.choice(usable)
    scored = [(_score(bs, att, dfn, m), m) for m in usable]
    # trainers with higher-level teams play cleaner
    noise = skill_noise(skill) if skill is not None else 14 if att.level < 20 else 8 if att.level < 40 else 4
    best = max(scored, key=lambda sm: sm[0] + random.uniform(0, noise))
    return best[1]


# ── trainers that swap Pokémon out ──

SWITCH_LIMIT = 2            # most voluntary switches a trainer makes in one battle


def _best_fraction(bs, att, dfn) -> float:
    """The most damage one hit from `att` is expected to do, as a share of `dfn`'s max HP."""
    best = 0.0
    for m in bs._moves_for(att, att.mon):
        if m.power > 0:
            best = max(best, _expected_damage(bs, att, dfn, m) / max(1, dfn.max_hp))
    return best


def choose_switch(bs, mover, target, bench, done: int = 0, just_switched: bool = False):
    """Should the trainer swap `mover` out for a benched Pokémon? Returns that Pokémon or None.
    Only when the matchup is clearly bad (the foe takes a big bite out of us and we barely scratch it) and a
    benched Pokémon is clearly better; never twice in a row and never more than SWITCH_LIMIT times. A switch
    costs the turn, so the foe gets a free attack on the newcomer."""
    from battle_system import Combatant
    if not bench or done >= SWITCH_LIMIT or just_switched:
        return None
    danger = _best_fraction(bs, target, mover)
    ours = _best_fraction(bs, mover, target)
    if danger < 0.4 or ours > 0.3:
        return None
    best, best_gain = None, 0.0
    for mon in bench:
        cand = Combatant(mon, mon.current_hp)
        d, h = _best_fraction(bs, target, cand), _best_fraction(bs, cand, target)
        if d <= 0.6 * danger and h >= max(0.3, 1.5 * ours) and h - d > best_gain:
            best, best_gain = mon, h - d
    return best
