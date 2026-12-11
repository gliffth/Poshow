"""
Mega Evolution: which Pokémon can, into what, and the battle-only numbers.

Data is data/mega.json (built from PokéAPI by tools/build_mega.py). The stone-to-form table is explicit. The Mega form
only exists inside a battle: nothing here is saved on the Pokémon, so it reverts by itself when the battle ends.
"""

import json
import os
from typing import Dict, List, Optional, Tuple

import species_data

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "mega.json")
with open(_PATH, encoding="utf-8") as _f:
    _DATA = json.load(_f)

FORMS: Dict[str, Dict] = _DATA["forms"]
STONES: Dict[str, Dict] = _DATA["stones"]


def _problem(name: str, f: Dict) -> Optional[str]:
    if not f["ability"]:
        return "no ability data for this form yet"
    if species_data.get(f["species"]) is None:
        return "this species isn't in the game yet"
    if f["stone"] and STONES[f["stone"]]["default"] != name:
        return "this form isn't supported yet"
    return None


for _name, _form in FORMS.items():
    _form["problem"] = _problem(_name, _form)

# which form a stone turns each species into, only for forms that can be played
BY_STONE: Dict[str, str] = {f["stone"]: n for n, f in FORMS.items() if f["stone"] and not f["problem"]}
NEEDS_MOVE: Dict[str, str] = {f["species"]: n for n, f in FORMS.items() if f["needs_move"] and not f["problem"]}
_STAT_KEYS = ("atk", "def", "spa", "spd", "spe")


def label(form: str) -> str:
    f = FORMS[form]
    suffix = form.rsplit("-mega", 1)[1].lstrip("-").upper()
    return f"Mega {f['species'].replace('-', ' ').title()}{' ' + suffix if suffix else ''}"


def stone_name(stone: str) -> str:
    return STONES[stone]["name"]


def form_for(species: str, held_item: Optional[str], moves: List[str]) -> Optional[str]:
    """The Mega form this Pokémon could take, or None."""
    species = (species or "").lower()
    form = BY_STONE.get(held_item or "")
    if form and FORMS[form]["species"] == species:
        return form
    need = NEEDS_MOVE.get(species)
    if need and FORMS[need]["needs_move"] in {m.lower().replace("_", "-") for m in moves}:
        return need
    return None


def check(real, already_used: bool) -> Tuple[Optional[str], str]:
    """(form, '') when `real` may Mega Evolve now, else (None, why not)."""
    if already_used:
        return None, "You've already Mega Evolved a Pokémon this battle."
    names = [getattr(m, "name", m) for m in (getattr(real, "moves", None) or [])]
    form = form_for(real.species_name, getattr(real, "held_item", None), names)
    if not form:
        return None, f"{real.nickname} can't Mega Evolve (it needs the right Mega Stone)."
    return form, ""


def base_stats(real, form: str) -> Dict[str, int]:
    """The in-battle stats of `real` as `form`: same level, IVs, EVs and nature, the Mega form's base stats.
    HP never changes."""
    from rules import nature_multiplier
    nat_key = {"atk": "atk", "def": "def", "spa": "spa", "spd": "spd", "spe": "spe"}
    out = {}
    for i, key in enumerate(_STAT_KEYS, start=1):
        model_key = {"atk": "atk", "def": "def", "spa": "sp_atk", "spd": "sp_def", "spe": "speed"}[key]
        base = FORMS[form]["stats"][i]
        raw = ((2 * base + real.iv.get(model_key, 0) + real.ev.get(model_key, 0) // 4) * real.level // 100) + 5
        out[key] = max(1, int(raw * nature_multiplier(real.nature, nat_key[key])))
    return out


def apply(combatant, form: str) -> None:
    """Turn a battle Combatant into its Mega form (types, ability and stats; HP stays)."""
    from battle_system import AE
    f = FORMS[form]
    combatant.types = list(f["types"])
    combatant.ability = f["ability"]
    combatant.ab = AE.norm(combatant.ability)
    combatant.stats = base_stats(combatant.real, form)
    combatant.mega = form
