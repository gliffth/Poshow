"""
Doubles for the shared PvP engine: two Pokémon on the field per side.

A doubles turn is played as a sequence of single attacker-against-target steps through the ordinary battle code
(BattleSystem), so abilities, statuses, items and damage behave exactly as in singles. What this module adds is the
bookkeeping that singles doesn't have: four actions per turn, choosing a target, spread moves, replacing fainted
Pokémon and the end-of-turn effects for all four.

Simplifications, on purpose: spread moves hit both opponents only (never your partner), entry abilities such as
Intimidate affect one opponent, and there is no redirection or Protect (the engine has neither).
"""

import random
import time
from typing import Dict, List, Optional, Tuple

import pvp_formats as F
from battle_system import BattleSystem, Move
from pokemon_model import PokemonInstance

# Moves that hit every opponent on the field, with the 25% spread cut when two are standing.
SPREAD_MOVES = frozenset({
    "earthquake", "surf", "rock-slide", "heat-wave", "blizzard", "discharge", "dazzling-gleam", "icy-wind", "muddy-water",
    "razor-leaf", "bulldoze", "hyper-voice", "sludge-wave", "petal-blizzard", "eruption", "water-spout", "snarl",
    "lava-plume", "parabolic-charge", "electroweb", "struggle-bug", "air-cutter", "swift", "glaciate", "boomburst",
})

SLOTS = (0, 1)


class DoublesError(ValueError):
    pass


def _mon(d: Dict) -> PokemonInstance:
    return PokemonInstance.from_dict(d)


def _label(side: Dict, mon: PokemonInstance) -> str:
    return f"{side['name']}'s {mon.nickname.upper()}"


def alive_slots(side: Dict) -> List[int]:
    return [s for s, idx in enumerate(side["active"]) if side["team"][idx]["current_hp"] > 0]


def bench(side: Dict) -> List[int]:
    return [i for i, m in enumerate(side["team"]) if m["current_hp"] > 0 and i not in side["active"]]


def start_active(team_len: int) -> List[int]:
    return [0, 1][:min(2, team_len)]


def replacements_needed(side: Dict) -> int:
    """How many empty slots can be refilled from the bench."""
    empty = len(side["active"]) - len(alive_slots(side))
    return min(empty, len(bench(side)))


def owing(st: Dict) -> List[str]:
    """Sides the match is waiting for."""
    sides = st["sides"]
    if st["phase"] == "switch":
        return [k for k in "ab" if replacements_needed(sides[k]) > 0 and not sides[k]["choice"]]
    return [k for k in "ab" if not sides[k]["choice"]]


# ── choosing ──

def accept(side: Dict, action: Dict) -> None:
    """Check one trainer's choices for the turn (or their replacements) and store them on the side."""
    st_phase = side.get("_phase")
    if not isinstance(action, dict):
        raise DoublesError("Unknown action.")
    if action.get("type") == "replace":
        need = replacements_needed(side)
        to = action.get("to")
        if need == 0:
            raise DoublesError("You have nothing to send out.")
        if not isinstance(to, list) or len(to) != need or len(set(to)) != need or any(not isinstance(i, int) or isinstance(i, bool) for i in to):
            raise DoublesError(f"Choose {need} Pokémon to send in.")
        ok = set(bench(side))
        if any(i not in ok for i in to):
            raise DoublesError("Choose Pokémon that are still standing and not on the field.")
        side["choice"] = {"type": "replace", "to": list(to)}
        return
    if action.get("type") != "turn" or not isinstance(action.get("slots"), dict):
        raise DoublesError("Choose a move or switch for each of your Pokémon.")
    live = alive_slots(side)
    given = action["slots"]
    if {str(s) for s in live} != {str(k) for k in given}:
        raise DoublesError("Choose an action for each Pokémon on the field.")
    picks: Dict[str, Dict] = {}
    entering = set()
    for s in live:
        a = given.get(str(s)) if str(s) in given else given.get(s)
        mon = side["team"][side["active"][s]]
        if not isinstance(a, dict):
            raise DoublesError("Unknown action.")
        if a.get("type") == "move":
            names = [str(m).lower().replace("_", "-") for m in mon["moves"]]
            name = str(a.get("move", "")).lower().replace("_", "-")
            if name not in names:
                raise DoublesError(f"{mon['nickname']} doesn't know that move.")
            locked = ((mon.get("bt") or {}).get("cl"))
            if locked and locked in names and name != locked and ((mon.get("bt") or {}).get("pp", {}).get(locked, 1) > 0):
                raise DoublesError(f"{mon['nickname']} is locked into {locked.replace('-', ' ')}.")
            t = a.get("target", 0)
            if t not in SLOTS or isinstance(t, bool):
                raise DoublesError("Choose which opponent to target.")
            picks[str(s)] = {"type": "move", "move": name, "target": t}
        elif a.get("type") == "switch":
            to = a.get("to")
            if not isinstance(to, int) or isinstance(to, bool) or to not in bench(side) or to in entering:
                raise DoublesError("Choose a Pokémon that is standing and not already on the field.")
            entering.add(to)
            picks[str(s)] = {"type": "switch", "to": to}
        else:
            raise DoublesError("Unknown action.")
    side["choice"] = {"type": "turn", "slots": picks}


# ── resolving ──

class _Turn:
    """Works on live Pokémon objects for one turn and writes them back to the stored copies at the end."""

    def __init__(self, st: Dict):
        self.st = st
        self.sides = st["sides"]
        self.mons: Dict[Tuple[str, int], PokemonInstance] = {}
        self.log: List[str] = []
        self.weather = list(st["weather"]) if st.get("weather") else None
        self.flinched: set = set()
        self.acted: set = set()

    def mon(self, k: str, idx: int) -> PokemonInstance:
        key = (k, idx)
        if key not in self.mons:
            self.mons[key] = _mon(self.sides[k]["team"][idx])
        return self.mons[key]

    def slot_mon(self, k: str, s: int) -> Tuple[PokemonInstance, Tuple[str, int]]:
        idx = self.sides[k]["active"][s]
        return self.mon(k, idx), (k, idx)

    def alive_foes(self, k: str) -> List[int]:
        o = "b" if k == "a" else "a"
        return [s for s in alive_slots(self._current(o))]

    def _current(self, k: str) -> Dict:
        """The side with live HP from this turn's objects folded in."""
        side = self.sides[k]
        view = {"name": side["name"], "active": side["active"], "team": []}
        for i, d in enumerate(side["team"]):
            m = self.mons.get((k, i))
            view["team"].append({"current_hp": m.current_hp if m else d["current_hp"]})
        return view

    def battle(self, att: PokemonInstance, tgt: PokemonInstance, labels) -> BattleSystem:
        bs = BattleSystem(att, tgt, smart=False, labels=labels)
        bs.turn = self.st["turn"]
        bs.weather = self.weather[0] if self.weather else None
        bs.weather_turns = self.weather[1] if self.weather else 0
        bs._sync_weather()
        return bs

    def take_weather(self, bs: BattleSystem) -> None:
        self.weather = [bs.weather, bs.weather_turns] if bs.weather else None

    def lines(self, bs: BattleSystem) -> List[str]:
        return [l for l in bs.battle_log if not l.startswith("\nTurn")]


def _speed(turn: _Turn, k: str, s: int) -> float:
    mon, _ = turn.slot_mon(k, s)
    return BattleSystem(mon, mon).p.stat("spe")


def _targets(turn: _Turn, k: str, move: Move, wanted: int) -> List[int]:
    foes = turn.alive_foes(k)
    if not foes:
        return []
    if move.name in SPREAD_MOVES:
        return foes
    return [wanted] if wanted in foes else [foes[0]]


def _enter(turn: _Turn) -> None:
    """Entry abilities for Pokémon that have not been on the field before (each fires once, against one opponent)."""
    for k in "ab":
        o = "b" if k == "a" else "a"
        for s in alive_slots(turn._current(k)):
            mon, _ = turn.slot_mon(k, s)
            if (mon.bt or {}).get("ent"):
                continue
            foes = turn.alive_foes(k)
            if not foes:
                continue
            foe, _ = turn.slot_mon(o, foes[0])
            bs = turn.battle(mon, foe, (_label(turn.sides[k], mon), _label(turn.sides[o], foe)))
            bs._enter_events()
            turn.take_weather(bs)
            turn.log.extend(turn.lines(bs))
            bs.p.save()
            bs.o.save()


def _move_step(turn: _Turn, k: str, s: int, choice: Dict) -> None:
    o = "b" if k == "a" else "a"
    att, akey = turn.slot_mon(k, s)
    if att.current_hp <= 0:
        return
    move = Move.from_name(choice["move"])
    targets = _targets(turn, k, move, choice["target"])
    if not targets:
        turn.log.append(f"{_label(turn.sides[k], att)} has no target.")
        return
    spread = len(targets) > 1
    first = True
    for t in targets:
        tgt, tkey = turn.slot_mon(o, t)
        if tgt.current_hp <= 0:
            continue
        bs = turn.battle(att, tgt, (_label(turn.sides[k], att), _label(turn.sides[o], tgt)))
        bs.spread = 0.75 if spread else 1.0
        bs.p.flinched = akey in turn.flinched
        mv = move
        if bs.pp_left(bs.p, mv) <= 0:
            mv = Move.from_name("struggle")
        bs._act("player", mv, moved_first=tkey not in turn.acted)
        turn.take_weather(bs)
        lines = turn.lines(bs)
        if not first:
            lines = [l for l in lines if f"used {mv.name.upper().replace('-', ' ')}!" not in l]
        turn.log.extend(lines)
        if bs.o.flinched:
            turn.flinched.add(tkey)
        bs.p.save()
        bs.o.save()
        if spread and first and att.bt and mv.name != "struggle":
            att.bt.setdefault("pp", {})[mv.name] = att.bt["pp"].get(mv.name, 0) + 1     # one use of the move, however many it hit
        first = False
        if att.current_hp <= 0:
            break
    turn.acted.add(akey)


def _end_of_turn(turn: _Turn) -> None:
    """Burn, poison, Leftovers, weather chip for every Pokémon on the field; the weather clock moves once."""
    dummy = PokemonInstance("rattata", 1, 0)
    ticked = None
    for k in "ab":
        for s in alive_slots(turn._current(k)):
            mon, _ = turn.slot_mon(k, s)
            bs = turn.battle(mon, dummy, (_label(turn.sides[k], mon), "x"))
            bs._end_of_turn()
            if turn.weather:
                bs._weather_tick()
                if ticked is None:
                    ticked = [bs.weather, bs.weather_turns] if bs.weather else None
                    turn.log.extend(l for l in turn.lines(bs) if "faded" in l)
            turn.log.extend(l for l in turn.lines(bs) if "faded" not in l)
            bs.p.save()
    if turn.weather:
        turn.weather = ticked


def resolve_turn(st: Dict) -> List[str]:
    """Play one full doubles turn from both sides' stored choices. Returns the log lines."""
    turn = _Turn(st)
    sides = st["sides"]
    turn.log.append(f"— Turn {st['turn']} —")
    _enter(turn)

    # switches go first, fastest first
    switches = []
    for k in "ab":
        for s, c in sides[k]["choice"]["slots"].items():
            if c["type"] == "switch":
                switches.append((k, int(s), c["to"]))
    random.shuffle(switches)
    for k, s, to in sorted(switches, key=lambda x: -_speed(turn, x[0], x[1])):
        old = turn.sides[k]["team"][sides[k]["active"][s]]["nickname"].upper()
        sides[k]["active"][s] = to
        turn.log.append(f"{sides[k]['name']} withdrew {old} and sent out {sides[k]['team'][to]['nickname'].upper()}!")
    if switches:
        _enter(turn)

    # then the moves: priority, then speed, ties at random
    acts = []
    for k in "ab":
        for s, c in sides[k]["choice"]["slots"].items():
            if c["type"] == "move" and int(s) in alive_slots(turn._current(k)):
                acts.append((k, int(s), c, Move.from_name(c["move"])))
    random.shuffle(acts)
    acts.sort(key=lambda a: (-a[3].priority, -_speed(turn, a[0], a[1])))
    for k, s, c, _mv in acts:
        _move_step(turn, k, s, c)
    _end_of_turn(turn)

    st["weather"] = turn.weather
    for (k, idx), mon in turn.mons.items():
        mon.is_fainted = mon.current_hp <= 0
        sides[k]["team"][idx] = mon.to_dict()
    for k in "ab":
        sides[k]["choice"] = None
    return turn.log


def after_turn(doc: Dict, finish, players) -> None:
    """Faints and victory after a resolved turn; opens the replacement phase when someone needs to send in a Pokémon."""
    st = doc["state"]
    sides = st["sides"]
    left = {k: any(m["current_hp"] > 0 for m in sides[k]["team"]) for k in "ab"}
    if not left["a"] and not left["b"]:
        doc["status"] = "abandoned"
        st["phase"] = "done"
        st["log"].append("Both teams fell at once. It's a draw; no ratings changed.")
        return
    if not left["a"] or not left["b"]:
        finish(doc, "b" if not left["a"] else "a", players)
        return
    if any(replacements_needed(sides[k]) > 0 for k in "ab"):
        st["phase"] = "switch"
    else:
        st["phase"] = "choose"
        st["turn"] += 1


def apply_replacements(st: Dict) -> None:
    sides = st["sides"]
    for k in "ab":
        c = sides[k]["choice"]
        if not c or c["type"] != "replace":
            continue
        empty = [s for s, idx in enumerate(sides[k]["active"]) if sides[k]["team"][idx]["current_hp"] <= 0]
        for s, to in zip(empty, c["to"]):
            sides[k]["active"][s] = to
            st["log"].append(f"{sides[k]['name']} sent out {sides[k]['team'][to]['nickname'].upper()}!")
        sides[k]["choice"] = None
    st["phase"] = "choose"
    st["turn"] += 1


def resolve_if_ready(doc: Dict, finish, players) -> None:
    st = doc["state"]
    if st["phase"] == "switch":
        if not owing(st):
            apply_replacements(st)
            st["seq"] = st.get("seq", 0) + 1
        return
    if owing(st):
        return
    st["seq"] = st.get("seq", 0) + 1
    st["log"].extend(resolve_turn(st))
    st["log"] = st["log"][-60:]
    after_turn(doc, finish, players)
