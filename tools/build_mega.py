"""Build api/_lib/data/mega.json from a PokéAPI dump.

    python3 tools/build_mega.py /path/to/pokeapi

The stone-to-form table is explicit: name matching is wrong for a handful of forms (Latias/Latios, Starmie/Staraptor,
Crabominable, Rayquaza), so those are listed in OVERRIDES and the build fails unless every form and every stone is
accounted for.
"""

import json
import os
import re
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "api", "_lib", "data", "mega.json")

# forms whose stone can't be found from the name; None = no stone (Rayquaza uses the move)
OVERRIDES = {"latias-mega": "latiasite", "latios-mega": "latiosite", "starmie-mega": "starminite",
             "crabominable-mega": "crabominite", "rayquaza-mega": None}
NEEDS_MOVE = {"rayquaza-mega": "dragon-ascent"}
# several forms share one stone; POSHOW has no gender or form choice yet, so only the DEFAULT_FORM is playable
SHARED_FIRST = {"meowstic-male-mega": "meowsticite", "meowstic-female-mega": "meowsticite",
                "tatsugiri-curly-mega": "tatsugirinite", "tatsugiri-droopy-mega": "tatsugirinite",
                "tatsugiri-stretchy-mega": "tatsugirinite", "magearna-mega": "magearnite",
                "magearna-original-mega": "magearnite"}
DEFAULT_FORM = {"meowsticite": "meowstic-male-mega", "tatsugirinite": "tatsugiri-curly-mega", "magearnite": "magearna-mega"}
STAT_ORDER = ["hp", "attack", "defense", "special-attack", "special-defense", "speed"]


def load(root, name):
    with open(os.path.join(root, name), encoding="utf-8") as f:
        return json.load(f)


def english(entries, key):
    for e in entries:
        if e["language"]["name"] == "en":
            return e[key]
    return None


def main(root):
    pokemon = {p["name"]: p for p in load(root, "pokemon.json")}
    items = load(root, "item.json")
    stones = {i["name"]: i for i in items if i.get("category") and i["category"]["name"] == "mega-stones"}
    forms = {n: p for n, p in pokemon.items() if re.search(r"-mega(-[xyz])?$", n) and not p["is_default"]}

    def stone_for(name, species):
        if name in OVERRIDES:
            return OVERRIDES[name]
        if name in SHARED_FIRST:
            return SHARED_FIRST[name]
        suffix = re.search(r"-mega-([xyz])$", name)
        suffix = suffix.group(1) if suffix else None
        root_name = species.replace("-", "")
        found = [s for s in stones
                 if (s[-1] if re.search(r"-[xyz]$", s) else None) == suffix
                 and re.sub(r"-[xyz]$", "", s).replace("-", "").startswith(root_name[:max(4, len(root_name) - 3)])]
        if len(found) != 1:
            raise SystemExit(f"{name}: expected one stone, found {found}")
        return found[0]

    out_forms, used = {}, {}
    for name, p in sorted(forms.items()):
        species = p["species"]["name"]
        stone = stone_for(name, species)
        stats = {s["stat"]["name"]: s["base_stat"] for s in p["stats"]}
        ability = next((a["ability"]["name"] for a in p["abilities"] if not a["is_hidden"]), None) or \
            next((a["ability"]["name"] for a in p["abilities"]), None)
        out_forms[name] = {
            "species": species, "stone": stone, "needs_move": NEEDS_MOVE.get(name),
            "types": [t["type"]["name"] for t in sorted(p["types"], key=lambda t: t["slot"])],
            "ability": ability, "stats": [stats[k] for k in STAT_ORDER],
            "sprites": {
                "front": p["sprites"]["front_default"], "back": p["sprites"]["back_default"],
                "anim_front": p["sprites"]["other"]["showdown"]["front_default"],
                "anim_back": p["sprites"]["other"]["showdown"]["back_default"],
                "home": p["sprites"]["other"]["home"]["front_default"],
            },
            "form_id": p["id"],
        }
        if stone:
            used.setdefault(stone, []).append(name)

    missing = sorted(set(stones) - set(used))
    if missing:
        raise SystemExit(f"stones with no form: {missing}")
    out_stones = {}
    for s, fs in sorted(used.items()):
        item = stones[s]
        out_stones[s] = {"name": english(item["names"], "name") or s.title(),
                         "effect": (english(item["effect_entries"], "short_effect") or "").strip(), "forms": sorted(fs),
                         "default": DEFAULT_FORM.get(s, sorted(fs)[0])}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"forms": out_forms, "stones": out_stones}, f, separators=(",", ":"), ensure_ascii=False)
    print(f"mega.json: {len(out_forms)} forms, {len(out_stones)} stones, {os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "pokeapi")
