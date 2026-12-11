"""
Sparring against the Battle AI.

The AI sits in the second seat of an ordinary unrated PvP match (see pvp_system.py), so the arena, the turn
engine and the rules are the same ones players use against each other. Your Pokémon are copied, never touched.

Strength: the AI has a mastery level (1-100) that grows with every sparring battle it plays; it learns a bit more
from a defeat, and a battle against staff counts double. This is experience, not machine learning (the learned
policy research in docs/AI_REPORT.md produced nothing that beat the rule-based AI). How hard it plays in a given
battle is its mastery held back to what the player's team can handle: a master facing a Lv.10 team plays sloppily on
purpose, but never throws the battle.
"""

import random
import re
import time
import uuid
from typing import Dict, List, Optional

import battle_ai
import pvp_formats as F
import rules
import species_data
from battle_system import BattleSystem, Move, Combatant
from player_model import PlayerInstance
from pokemon_model import PokemonInstance

AI_UID = 0
DEFAULT_NAME = "Battle AI"
NAME_MAX = 20
GEN_RANGES = {1: (1, 151), 2: (152, 251), 3: (252, 386), 4: (387, 493), 5: (494, 649),
              6: (650, 721), 7: (722, 809), 8: (810, 905), 9: (906, 1025)}
TITLES = ((90, "Master"), (70, "Expert"), (45, "Veteran"), (20, "Skilled"), (0, "Rookie"))
LEVEL_RANGE = (5, 100)


class SparError(ValueError):
    pass


# ── the AI's profile ────────────────────────────────────────────────

def load(raw: Optional[Dict]) -> Dict:
    raw = raw or {}
    return {"name": clean_name(raw.get("name") or DEFAULT_NAME, strict=False), "xp": max(0, int(raw.get("xp", 0))),
            "games": int(raw.get("games", 0)), "wins": int(raw.get("wins", 0)), "losses": int(raw.get("losses", 0))}


def clean_name(name: str, strict: bool = True) -> str:
    name = " ".join(str(name or "").split())
    if not re.fullmatch(r"[\w '\-]{1,%d}" % NAME_MAX, name):
        if strict:
            raise SparError(f"The name must be 1-{NAME_MAX} letters, numbers, spaces, - or '.")
        return DEFAULT_NAME
    return name


def mastery(profile: Dict) -> int:
    return min(100, 1 + int(profile["xp"] ** 0.5))


def title(level: int) -> str:
    return next(t for floor, t in TITLES if level >= floor)


def cap_for(avg_level: float) -> int:
    """The strongest the AI plays against a team of this average level."""
    return max(8, min(100, int(avg_level * 1.5 + 6)))


def effective_skill(profile: Dict, avg_level: float) -> int:
    return min(mastery(profile), cap_for(avg_level))


def record(profile: Dict, ai_won: bool, avg_level: float, vs_staff: bool = False) -> Dict:
    gain = 10 + (0 if ai_won else 8) + min(10, int(avg_level) // 8)
    profile["xp"] += gain * (2 if vs_staff else 1)
    profile["games"] += 1
    profile["wins" if ai_won else "losses"] += 1
    return profile


def public(profile: Dict, avg_level: Optional[float] = None) -> Dict:
    m = mastery(profile)
    out = {"name": profile["name"], "mastery": m, "title": title(m), "games": profile["games"],
           "wins": profile["wins"], "losses": profile["losses"]}
    if avg_level is not None:
        out["effective"] = effective_skill(profile, avg_level)
        out["holding_back"] = out["effective"] < m
    return out


# ── teams ───────────────────────────────────────────────────────────

def _types(name: str) -> List[str]:
    return list((species_data.get(name) or {}).get("types") or [])


def _best_mult(att_types: List[str], def_types: List[str]) -> float:
    return max((rules.type_multiplier(t, def_types) for t in att_types), default=1.0)


def candidates(gens: Optional[List[int]], names: Optional[List[str]]) -> List[str]:
    if names:
        out = [species_data.canonical(n) for n in names]
        return [n for n in out if n in species_data.SPECIES]
    ranges = [GEN_RANGES[g] for g in (gens or GEN_RANGES) if g in GEN_RANGES]
    return [n for n, r in species_data.SPECIES.items() if any(lo <= r["id"] <= hi for lo, hi in ranges)]


def _bst(name: str) -> int:
    return sum(species_data.SPECIES[name]["s"])


def pick_ai_species(pool: List[str], foe_types: List[List[str]], n: int, level: int, skill: int,
                    rng: random.Random, bst_floor: int = 0) -> List[str]:
    """Choose `n` different species from the pool: those that fit the level and match up well against the
    player's team, with more randomness the lower the skill."""
    limit = max(300 + 6 * level, bst_floor)
    allowed = [p for p in pool if _bst(p) <= limit] or sorted(pool, key=_bst)[:max(n, 12)]
    noise = 0.3 + 1.7 * (1 - skill / 100)
    scored = []
    for p in allowed:
        mine = _types(p)
        off = sum(_best_mult(mine, ft) for ft in foe_types) / max(1, len(foe_types))
        dfn = sum(_best_mult(ft, mine) for ft in foe_types) / max(1, len(foe_types))
        scored.append((off - dfn + rng.uniform(0, noise), p))
    scored.sort(reverse=True)
    return [p for _, p in scored[:n]]


def _format(n: int) -> F.Format:
    return F.Format("friendly", "Sparring", "Practice against the Battle AI. Never rated.", bring=n, pick=n,
                    turn_timer=180, rated=False)


def _level_bonus(skill: int) -> int:
    return 0 if skill < 40 else 1 if skill < 70 else 2


# ── starting a match ────────────────────────────────────────────────

def start(store, human, params: Dict, profile: Dict, build, rng: Optional[random.Random] = None) -> Dict:
    """params: mode 'own' (ids of your Pokémon) or 'custom' (species, level; gens limits the AI's pool).
    `build` is pvp_system._build, passed in to avoid a circular import."""
    rng = rng or random.Random()
    for d in store.for_user(human.user_id, ["pending", "active"]):
        raise SparError("Finish your current duel first.")
    mode = params.get("mode")
    gens = [g for g in (params.get("gens") or []) if isinstance(g, int) and g in GEN_RANGES]
    if mode == "own":
        ids = params.get("ids") or []
        if not isinstance(ids, list) or not 1 <= len(ids) <= 6:
            raise SparError("Choose between one and six of your Pokémon.")
        try:
            mons = F.check_selection(human, _format(len(ids)), ids)
        except F.FormatError as e:
            raise SparError(str(e)) from None
        side_a, ids_a = human, list(ids)
        levels = [m.level for m in mons]
        foe_pool_names = None
    elif mode == "custom":
        names = params.get("species") or []
        level = params.get("level", 50)
        if not isinstance(names, list) or not 1 <= len(names) <= 6:
            raise SparError("Choose between one and six Pokémon.")
        if not isinstance(level, int) or isinstance(level, bool) or not LEVEL_RANGE[0] <= level <= LEVEL_RANGE[1]:
            raise SparError(f"The level must be between {LEVEL_RANGE[0]} and {LEVEL_RANGE[1]}.")
        chosen = [species_data.canonical(str(n)) for n in names]
        bad = [n for n in chosen if n not in species_data.SPECIES]
        if bad:
            raise SparError(f"Unknown Pokémon: {', '.join(bad)}.")
        if len(set(chosen)) != len(chosen):
            raise SparError("Each Pokémon can only be picked once.")
        side_a = PlayerInstance(human.user_id, human.username)
        for n in chosen:
            side_a.add_pokemon_to_team(PokemonInstance(n, level, human.user_id))
        ids_a = [m.id for m in side_a.active_team]
        mons = list(side_a.active_team)
        levels = [level] * len(mons)
        foe_pool_names = None
    else:
        raise SparError("Choose a mode: your own team or a custom fight.")

    n = len(mons)
    avg = sum(levels) / n
    skill = effective_skill(profile, avg)
    foe_types = [_types(m.species_name) for m in mons]
    pool = candidates(gens, foe_pool_names)
    if len(pool) < n:
        raise SparError("That selection doesn't have enough Pokémon to fight against.")
    picks = pick_ai_species(pool, foe_types, n, max(levels), skill, rng, bst_floor=max(_bst(m.species_name) for m in mons if m.species_name in species_data.SPECIES))
    bonus = _level_bonus(skill)
    ai_player = PlayerInstance(AI_UID, profile["name"])
    for i, name in enumerate(picks):
        ai_player.add_pokemon_to_team(PokemonInstance(name, min(100, levels[i % n] + bonus), AI_UID))
    ids_b = [m.id for m in ai_player.active_team]

    fmt = _format(n)
    doc = {"id": uuid.uuid4().hex[:12], "a": human.user_id, "b": AI_UID, "status": "pending",
           "state": {"names": {"a": human.username, "b": profile["name"]}, "log": [], "seq": 1,
                     "format": fmt.public(), "brought": {"a": ids_a, "b": ids_b}}}
    try:
        build(doc, side_a, ai_player)
    except F.FormatError as e:
        raise SparError(str(e)) from None
    doc["state"]["ai"] = {"skill": skill, "mastery": mastery(profile), "mode": mode, "avg": round(avg, 1)}
    doc["state"]["log"].append(f"{profile['name']} ({title(mastery(profile))}) accepts your challenge!")
    store.save(doc)
    return doc


# ── playing a turn ──────────────────────────────────────────────────

def _combatants(sides: Dict):
    from pokemon_model import PokemonInstance as P
    ma = P.from_dict(sides["a"]["team"][sides["a"]["active"]])
    mb = P.from_dict(sides["b"]["team"][sides["b"]["active"]])
    return BattleSystem(ma, mb, smart=False)


def act(doc: Dict) -> None:
    """Make the AI's choice (seat b) when the match is waiting for it."""
    st = doc["state"]
    ai = st.get("ai")
    if not ai or doc["status"] != "active" or "sides" not in st:
        return
    sides = st["sides"]
    me = sides["b"]
    skill = ai["skill"]
    if me["choice"] is not None:
        return
    if st["phase"] == "choose":
        bs = _combatants(sides)
        moves = bs._choice_filter(bs.o, bs._moves_for(bs.o, bs.wild_pokemon))
        usable = bs._usable(bs.o, moves)
        mv = battle_ai.choose_move(bs, usable, skill) if usable else Move.from_name("struggle")
        me["choice"] = {"type": "move", "move": mv.name.lower().replace("_", "-")}
    elif st["phase"] == "switch" and me["team"][me["active"]]["current_hp"] <= 0:
        alive = [i for i, m in enumerate(me["team"]) if m["current_hp"] > 0]
        if not alive:
            return
        foe = _types(sides["a"]["team"][sides["a"]["active"]]["species_name"])
        def fit(i):
            mine = _types(me["team"][i]["species_name"])
            return _best_mult(mine, foe) - _best_mult(foe, mine) + random.uniform(0, 0.3 + 1.7 * (1 - skill / 100))
        me["choice"] = {"type": "switch", "to": max(alive, key=fit)}
