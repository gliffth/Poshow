"""
Headless team battles (3 against 3) under the game's own rules, for training and judging the battle AI.

  * every turn the engine is rebuilt from the Pokémon, as the API does, so HP, PP, status and stat stages carry over
  * a voluntary switch costs the turn: the new Pokémon comes in and the opponent gets a free hit
  * a fainted Pokémon is replaced for free, with no free hit
  * the opponent is the trainer AI (smart=True) and never switches on its own, as in the game; it sends out its
    next Pokémon when one faints
"""

import logging
import os
import random
import sys
import uuid
from typing import Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "api"))
sys.path.insert(0, os.path.join(ROOT, "api", "_lib"))
logging.disable(logging.INFO)

from battle_system import BattleSystem, Combatant   # noqa: E402
from pokemon_model import PokemonInstance           # noqa: E402
import battle_ai                                    # noqa: E402
import learned_ai                                   # noqa: E402

MAX_TURNS = 300

# (our team, their team). Opponent levels are set so the baseline wins roughly 30-75% of each matchup.
TRAIN_TEAMS = [
    ([("charmander", 18), ("squirtle", 18), ("bulbasaur", 18)], [("geodude", 18), ("zubat", 18), ("growlithe", 18)]),
    ([("pikachu", 22), ("pidgey", 22), ("rattata", 22)], [("gastly", 20), ("machop", 20), ("geodude", 20)]),
    ([("eevee", 25), ("growlithe", 25), ("zubat", 25)], [("squirtle", 26), ("bulbasaur", 26), ("pikachu", 26)]),
    ([("machop", 20), ("abra", 20), ("geodude", 20)], [("pidgey", 21), ("rattata", 21), ("charmander", 21)]),
]
# Never used in training: the shipping decision is made on these.
HOLDOUT_TEAMS = [
    ([("squirtle", 22), ("pikachu", 22), ("zubat", 22)], [("geodude", 25), ("growlithe", 25), ("rattata", 25)]),
    ([("bulbasaur", 24), ("machop", 24), ("pidgey", 24)], [("gastly", 23), ("zubat", 24), ("charmander", 24)]),
    ([("charmander", 20), ("geodude", 20), ("eevee", 20)], [("squirtle", 22), ("abra", 22), ("pidgey", 22)]),
    ([("growlithe", 28), ("gastly", 28), ("rattata", 28)], [("bulbasaur", 31), ("machop", 31), ("pikachu", 31)]),
]


def _mon(species: str, level: int) -> PokemonInstance:
    """A Pokémon whose id (and so its ability) comes from the seeded RNG; uuid4 alone would make seeds irreproducible."""
    real = uuid.uuid4
    uuid.uuid4 = lambda: uuid.UUID(int=random.getrandbits(128), version=4)
    try:
        return PokemonInstance(species, level, 0)
    finally:
        uuid.uuid4 = real


def _usable(bs):
    moves = bs.get_player_moves()
    return [m for m in moves if bs.pp_left(bs.p, m) > 0] or moves


def _alive(team, exclude=None):
    return [m for m in team if m.current_hp > 0 and m is not exclude]


class Baseline:
    """The rule-based AI: the trainer move scorer from the player's side, no voluntary switches, and the
    best-damage Pokémon sent in when one faints."""

    def choose_action(self, bs, usable, mover, target, bench):
        return "move", max(usable, key=lambda m: battle_ai._score(bs, bs.p, bs.o, m))

    def pick_forced(self, bs, bench, target):
        return max(bench, key=lambda m: min(2.0, learned_ai._best_hit(bs, Combatant(m, m.current_hp), target)))   # 2.0 = the feature's cap


def _forced(policy, bs, bench, target):
    if hasattr(policy, "pick_forced"):
        return policy.pick_forced(bs, bench, target)
    return policy.pick_switch(bs, bench, target, None)[0]


def play_team(matchup, seed: int, policy=None, opp_switch: bool = False, stats: Optional[Dict] = None) -> bool:
    """One team battle. `policy` plays our side (the baseline when None). True if we win.
    With `opp_switch` the trainer may swap a badly matched Pokémon out (battle_ai.choose_switch); `stats`, if given,
    counts those switches."""
    policy = policy or Baseline()
    opp_done, opp_last = 0, False
    random.seed(seed)
    mine = [_mon(s, l) for s, l in matchup[0]]
    theirs = [_mon(s, l) for s, l in matchup[1]]
    p, o = mine[0], theirs[0]
    for _ in range(MAX_TURNS):
        bs = BattleSystem(p, o, smart=True)
        usable = _usable(bs)
        if not usable:
            return False
        kind, choice = policy.choose_action(bs, usable, bs.p, bs.o, _alive(mine, p))
        swap = battle_ai.choose_switch(bs, bs.o, bs.p, _alive(theirs, o), opp_done, opp_last) if opp_switch else None
        opp_last = swap is not None
        if swap is not None:
            opp_done += 1
            if stats is not None:
                stats["opp_switches"] = stats.get("opp_switches", 0) + 1
            o = swap
            if kind == "switch":
                p = choice
                continue                                    # both swapped: nobody attacks
            bs = BattleSystem(p, o, smart=True)
            bs.execute_turn(choice, None)                   # the newcomer takes our move; the trainer's turn went on the swap
        elif kind == "switch":
            p = choice
            bs = BattleSystem(p, o, smart=True)
            bs.execute_turn(None, bs.get_opponent_move())
        else:
            bs.execute_turn(choice, bs.get_opponent_move())
        if o.current_hp <= 0:
            left = _alive(theirs)
            if not left:
                return True
            o = left[0]
        if p.current_hp <= 0:
            bench = _alive(mine)
            if not bench:
                return False
            p = _forced(policy, BattleSystem(bench[0], o, smart=True), bench, Combatant(o, o.current_hp))
    return False


# ── a large, reproducible battery of matchups ──

MATCHUP_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "team_matchups.json")
SEEN_POOL = ["charmander", "squirtle", "bulbasaur", "pikachu", "pidgey", "rattata", "geodude", "zubat", "growlithe", "gastly",
             "machop", "eevee", "abra", "ponyta", "magnemite", "psyduck", "poliwag", "oddish", "bellsprout", "vulpix",
             "meowth", "mankey", "sandshrew", "clefairy", "jigglypuff", "paras", "venonat", "diglett", "slowpoke", "doduo"]
UNSEEN_POOL = ["seel", "grimer", "shellder", "krabby", "voltorb", "exeggcute", "cubone", "koffing", "rhyhorn", "horsea",
               "staryu", "scyther", "tangela", "drowzee", "onix"]


def _candidate(rng: random.Random, pool: List[str]):
    level = rng.randint(15, 45)
    mine = [(s, level + rng.randint(-1, 1)) for s in rng.sample(pool, 3)]
    theirs = [(s, max(5, level + rng.randint(-3, 3))) for s in rng.sample(pool, 3)]
    return mine, theirs


def generate(n: int, seed: int, pool: List[str], lo: float = 0.25, hi: float = 0.75, probe: int = 30) -> List:
    """Random team matchups, kept only if the rule-based AI wins between lo and hi of `probe` battles, so every
    matchup is a real contest. The same arguments always give the same list."""
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        mine, theirs = _candidate(rng, pool)
        rate = sum(play_team((mine, theirs), s) for s in range(probe)) / probe
        if lo <= rate <= hi:
            out.append([[list(x) for x in mine], [list(x) for x in theirs]])
    return out


def load_matchups(which: str = "holdout"):
    """(train, <which>) matchups from tools/team_matchups.json, as lists of (our team, their team) tuples.
    "holdout" is what training decisions are judged on; "confirm" was generated later and never used to choose anything."""
    import json
    with open(MATCHUP_FILE, encoding="utf-8") as f:
        d = json.load(f)
    conv = lambda ms: [([tuple(x) for x in a], [tuple(x) for x in b]) for a, b in ms]
    return conv(d["train"]), conv(d[which])


if __name__ == "__main__":
    if "--generate" in sys.argv:
        import json
        train = generate(80, 101, SEEN_POOL)
        holdout = generate(60, 202, UNSEEN_POOL + SEEN_POOL[:15])
        confirm = generate(80, 303, UNSEEN_POOL + SEEN_POOL[:15])
        with open(MATCHUP_FILE, "w", encoding="utf-8") as f:
            json.dump({"note": "generated by tools/team_battle.py --generate; every matchup has a baseline win rate of 25-75%",
                       "train": train, "holdout": holdout, "confirm": confirm}, f)
        print(f"wrote {len(train)} training, {len(holdout)} held-out and {len(confirm)} confirmation matchups to {MATCHUP_FILE}")
