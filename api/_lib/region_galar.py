"""
Galar campaign data (Pokémon Sword and Shield order): map, wild tables, gym leaders, rival, Champion Cup, Champion.
Pure data — journey.py turns it into trainers and routes. Same shape as region_hoenn.py.

Galar has no Elite Four: its finals are the Champion Cup. The semi-final opponents (Marnie, Bede and Hop) stand in the
Elite Four slots, then Leon. The Wild Area is a free-roam dead end off Wedgehurst. Dynamax and Gigantamax are not
modelled, and the levels of the Cup are eased to match this campaign's curve. Authored from the games' rosters and
level curve without a data source to check against; check them against the games before relying on exact teams.
"""

REGION = "galar"
START = "postwick"
LEAGUE_AT = "galar_pokemon_league"

MAP = {
    "postwick": {"name": "Postwick", "kind": "town", "heal": "Your house", "desc": "A quiet seaside village where your journey begins.", "exits": ["galar_route_1"]},
    "galar_route_1": {"name": "Route 1", "kind": "route", "encounter": "galar_route_1", "desc": "A grassy road with rolling fields on both sides.", "exits": ["postwick", "wedgehurst"]},
    "wedgehurst": {"name": "Wedgehurst", "kind": "town", "heal": "Pokémon Center", "desc": "A small town at the edge of the Wild Area.", "exits": ["galar_route_1", "galar_route_2", "galar_wild_area"]},
    "galar_wild_area": {"name": "Wild Area", "kind": "route", "encounter": "galar_wild_area", "desc": "A huge open plain where the weather changes and the Pokémon roam freely.", "exits": ["wedgehurst"]},
    "galar_route_2": {"name": "Route 2", "kind": "route", "encounter": "galar_route_2", "desc": "A road beside tall green hills.", "exits": ["wedgehurst", "turffield"]},
    "turffield": {"name": "Turffield", "kind": "town", "heal": "Pokémon Center", "desc": "A farming town of fields and a famous hill drawing.", "exits": ["galar_route_2", "galar_route_3"]},
    "galar_route_3": {"name": "Route 3", "kind": "route", "encounter": "galar_route_3", "req": {"defeated": "milo"}, "desc": "A wide road toward the mining country.", "exits": ["turffield", "galar_mine"]},
    "galar_mine": {"name": "Galar Mine", "kind": "route", "encounter": "galar_mine", "desc": "A busy mine of rock and old machines.", "exits": ["galar_route_3", "hulbury"]},
    "hulbury": {"name": "Hulbury", "kind": "town", "heal": "Pokémon Center", "desc": "A harbour town of docks and salt wind.", "exits": ["galar_mine", "galar_route_5"]},
    "galar_route_5": {"name": "Route 5", "kind": "route", "encounter": "galar_route_5", "req": {"defeated": "nessa"}, "desc": "A seaside road toward the big city.", "exits": ["hulbury", "motostoke"]},
    "motostoke": {"name": "Motostoke", "kind": "town", "heal": "Pokémon Center", "desc": "A city of gears and steam, built around a great stadium.", "exits": ["galar_route_5", "galar_route_6"]},
    "galar_route_6": {"name": "Route 6", "kind": "route", "encounter": "galar_route_6", "req": {"defeated": "kabu"}, "desc": "A long road across open moor.", "exits": ["motostoke", "stow_on_side"]},
    "stow_on_side": {"name": "Stow-on-Side", "kind": "town", "heal": "Pokémon Center", "desc": "A market town of old stone and a Gym with a boxing ring.", "exits": ["galar_route_6", "galar_route_7"]},
    "galar_route_7": {"name": "Route 7", "kind": "route", "encounter": "galar_route_7", "req": {"defeated": "bea"}, "desc": "A road along a misty ridge.", "exits": ["stow_on_side", "glimwood_tangle"]},
    "glimwood_tangle": {"name": "Glimwood Tangle", "kind": "route", "encounter": "glimwood_tangle", "desc": "A dark forest of glowing mushrooms.", "exits": ["galar_route_7", "ballonlea"]},
    "ballonlea": {"name": "Ballonlea", "kind": "town", "heal": "Pokémon Center", "desc": "A town of mist and fairy-tale lights.", "exits": ["glimwood_tangle", "galar_route_8"]},
    "galar_route_8": {"name": "Route 8", "kind": "route", "encounter": "galar_route_8", "req": {"defeated": "opal"}, "desc": "A cold road climbing toward the snow.", "exits": ["ballonlea", "circhester"]},
    "circhester": {"name": "Circhester", "kind": "town", "heal": "Pokémon Center", "desc": "A snowy town of hot springs and a stone-and-ice Gym.", "exits": ["galar_route_8", "galar_route_9"]},
    "galar_route_9": {"name": "Route 9", "kind": "route", "encounter": "galar_route_9", "req": {"defeated": "gordie"}, "desc": "A snowbound road along the cliffs.", "exits": ["circhester", "spikemuth"]},
    "spikemuth": {"name": "Spikemuth", "kind": "town", "heal": "Pokémon Center", "desc": "A dark city of neon and music.", "exits": ["galar_route_9", "galar_route_10"]},
    "galar_route_10": {"name": "Route 10", "kind": "route", "encounter": "galar_route_10", "req": {"defeated": "piers"}, "desc": "A rugged road to the dragon city.", "exits": ["spikemuth", "hammerlocke"]},
    "hammerlocke": {"name": "Hammerlocke", "kind": "town", "heal": "Pokémon Center", "desc": "A walled city of old towers, home of a dragon-type Gym.", "exits": ["galar_route_10", "galar_stadium_road"]},
    "galar_stadium_road": {"name": "Stadium Road", "kind": "route", "encounter": "galar_stadium_road", "req": {"gyms": 8}, "desc": "The road to Wyndon, open only to trainers with eight badges.", "exits": ["hammerlocke", "galar_pokemon_league"]},
    "galar_pokemon_league": {"name": "Wyndon Stadium", "kind": "town", "heal": "Stadium lobby", "desc": "The great stadium where the Champion Cup is decided.", "exits": ["galar_stadium_road"]},
}

STARTER_LINES = {
    "grass": ("grookey", "thwackey", "rillaboom"),
    "fire": ("scorbunny", "raboot", "cinderace"),
    "water": ("sobble", "drizzile", "inteleon"),
}

GYMS = [
    dict(id="milo", name="Milo", title="Turffield Gym Leader", at="turffield", badge="Turffield Badge",
         team=[("gossifleur", 19), ("eldegoss", 20)], coins=800, items={"potion": 3},
         requires={"defeated": "g_rival_1"},
         intro="I'm Milo, and I grow my Pokémon like I grow my crops: slow and steady. Let's see what you've grown.",
         win="Wow, you've got some roots! The Turffield Badge is yours."),
    dict(id="nessa", name="Nessa", title="Hulbury Gym Leader", at="hulbury", badge="Hulbury Badge",
         team=[("goldeen", 22), ("arrokuda", 23), ("drednaw", 24)], coins=1400, items={"potion": 3},
         requires={"defeated": "milo"},
         intro="I'm Nessa, a model and a Gym Leader. My Pokémon and I are going to make waves!",
         win="Oh, you made quite a splash! The Hulbury Badge is yours."),
    dict(id="kabu", name="Kabu", title="Motostoke Gym Leader", at="motostoke", badge="Motostoke Badge",
         team=[("ninetales", 25), ("arcanine", 25), ("centiskorch", 27)], coins=2000, items={"superpotion": 2},
         requires={"defeated": "g_rival_2"},
         intro="I'm Kabu. I've been a Gym Leader for years, and I'm not about to go easy on you.",
         win="Your fire burns hotter than mine. The Motostoke Badge is yours."),
    dict(id="bea", name="Bea", title="Stow-on-Side Gym Leader", at="stow_on_side", badge="Stow-on-Side Badge",
         team=[("hitmontop", 34), ("pangoro", 34), ("sirfetchd", 35), ("machamp", 36)], coins=2800, items={"superpotion": 3},
         requires={"defeated": "kabu"},
         intro="I'm Bea. I train in silence, and I fight the same way. Show me your strength.",
         win="I lost... You've earned the Stow-on-Side Badge."),
    dict(id="opal", name="Opal", title="Ballonlea Gym Leader", at="ballonlea", badge="Ballonlea Badge",
         team=[("weezing", 36), ("mawile", 36), ("togekiss", 37), ("alcremie", 38)], coins=3400, items={"hyperpotion": 2},
         requires={"defeated": "bea"},
         intro="I'm Opal. I've been around a long time, dear. Let's see if you have a little magic in you.",
         win="Well, my dear, you do. The Ballonlea Badge is yours."),
    dict(id="gordie", name="Gordie", title="Circhester Gym Leader", at="circhester", badge="Circhester Badge",
         team=[("barbaracle", 40), ("shuckle", 40), ("stonjourner", 41), ("coalossal", 42)], coins=4000, items={"hyperpotion": 2},
         requires={"defeated": "g_rival_3"},
         intro="I'm Gordie. I used to play on the stadium's biggest stage, and I still know how to make an entrance.",
         win="You're tough as rock. The Circhester Badge is yours."),
    dict(id="piers", name="Piers", title="Spikemuth Gym Leader", at="spikemuth", badge="Spikemuth Badge",
         team=[("scrafty", 44), ("malamar", 45), ("skuntank", 45), ("obstagoon", 46)], coins=4800, items={"hyperpotion": 3},
         requires={"defeated": "gordie"},
         intro="I'm Piers. Let's make some noise, you and me. Are you ready to rock?",
         win="That was a song worth hearing. The Spikemuth Badge is yours."),
    dict(id="raihan", name="Raihan", title="Hammerlocke Gym Leader", at="hammerlocke", badge="Hammerlocke Badge",
         team=[("gigalith", 46), ("flygon", 46), ("sandaconda", 47), ("duraludon", 48)], coins=5600, items={"rare_candy": 2},
         requires={"gyms": 7}, perfect=True,
         intro="I'm Raihan, the last Gym Leader between you and the finals. Let's make it a battle to remember.",
         win="Brilliant. The Hammerlocke Badge is yours. See you at the Champion Cup."),
]

RIVAL_NAME = "Hop"
RIVALS = [
    dict(id="g_rival_1", at="galar_route_1", requires={}, coins=500, items={"potion": 2},
         intro="Hey! I can't wait to battle! Let's see who's stronger!",
         win="Aw, you won! But I'm getting stronger every day!"),
    dict(id="g_rival_2", at="galar_route_5", requires={"defeated": "nessa"}, coins=2000, items={"superpotion": 1},
         intro="I've been training with my brother's tips! Let's go!",
         win="Whoa! You're really good! I'll be back!"),
    dict(id="g_rival_3", at="galar_route_8", requires={"defeated": "opal"}, coins=3600, items={"hyperpotion": 2},
         intro="I'm not holding back this time! I'm going to become Champion!",
         win="Aw, no way! But I'm not giving up!"),
    dict(id="g_rival_4", at="galar_stadium_road", requires={"gyms": 8}, coins=5600, items={"maxpotion": 2},
         intro="This is it! The last battle before the finals. Give me everything you've got!",
         win="You're amazing! Go on, the finals are waiting for you!"),
]
RIVAL_SPECS = {
    "g_rival_1": lambda base, mid, fin: [(base, 5)],
    "g_rival_2": lambda base, mid, fin: [("corvisquire", 22), ("dubwool", 22), (mid, 24)],
    "g_rival_3": lambda base, mid, fin: [("corviknight", 36), ("dubwool", 35), ("pincurchin", 35), (mid, 38)],
    "g_rival_4": lambda base, mid, fin: [("corviknight", 50), ("dubwool", 49), ("pincurchin", 49), ("snorlax", 50), ("lapras", 49), (fin, 53)],
}

STORY_ORDER = ["g_rival_1", "milo", "nessa", "g_rival_2", "kabu", "bea", "opal", "g_rival_3", "gordie", "piers", "raihan",
               "g_rival_4", "marnie", "bede", "hop_final", "galar_champion"]

ELITE_FOUR = [
    dict(id="marnie", name="Marnie", title="Champion Cup — Semi-final", coins=5500,
         team=[("liepard", 52), ("toxicroak", 52), ("scrafty", 53), ("obstagoon", 54), ("grimmsnarl", 55)],
         requires={"gyms": 8, "defeated": "g_rival_4"},
         intro="I'm Marnie. I'm here to win it for Spikemuth. Don't expect me to hold back.",
         win="You're good. Go on to the next match."),
    dict(id="bede", name="Bede", title="Champion Cup — Semi-final", coins=5800,
         team=[("mawile", 52), ("gardevoir", 53), ("alcremie", 54), ("hatterene", 55)],
         requires={"defeated": "marnie"},
         intro="I'm Bede. Chairman Rose chose me, and I never lose. Let's go.",
         win="No way... Fine. Go on."),
    dict(id="hop_final", name="Hop", title="Champion Cup — Final eliminator", coins=6000,
         team=[("dubwool", 54), ("corviknight", 55), ("pincurchin", 54), ("snorlax", 55), ("cinderace", 56)],
         requires={"defeated": "bede"},
         intro="This is it, rival! The last battle before we face the Champion! Go all out!",
         win="Ha ha! That was the best battle ever! Go beat Leon!"),
]
CHAMPION = dict(id="galar_champion", name="Leon", title="Galar Champion", coins=12000,
                items={"rare_candy": 5, "exp_all": 1},
                team=[("aegislash", 57), ("dragapult", 57), ("haxorus", 58), ("seismitoad", 58), ("mr-rime", 58), ("charizard", 60)],
                requires={"defeated": "hop_final"},
                intro="I'm Leon, the undefeated Champion! Let's have the match of our lives!",
                win="My time as Champion has come to an end... but what a battle! You are the new Champion of Galar!")

WILD = {
    "galar_route_1": ("Route 1", {"skwovet": 35, "rookidee": 30, "blipbug": 20, "wooloo": 15}, "gossifleur", 0.008, (2, 4)),
    "galar_wild_area": ("Wild Area", {"rookidee": 15, "wooloo": 15, "yamper": 15, "rolycoly": 15, "applin": 15, "silicobra": 10, "arrokuda": 15}, "toxel", 0.01, (10, 22)),
    "galar_route_2": ("Route 2", {"skwovet": 25, "wooloo": 25, "rookidee": 20, "blipbug": 15, "nickit": 15}, "yamper", 0.01, (3, 6)),
    "galar_route_3": ("Route 3", {"wooloo": 20, "gossifleur": 20, "nickit": 20, "yamper": 20, "rolycoly": 20}, "applin", 0.01, (14, 17)),
    "galar_mine": ("Galar Mine", {"rolycoly": 30, "roggenrola": 20, "timburr": 20, "carkol": 15, "woobat": 15}, "carkol", 0.01, (16, 20)),
    "galar_route_5": ("Route 5", {"chewtle": 25, "arrokuda": 25, "wingull": 20, "goldeen": 15, "yamper": 15}, "clobbopus", 0.01, (19, 23)),
    "galar_route_6": ("Route 6", {"silicobra": 20, "sizzlipede": 20, "cufant": 20, "corvisquire": 20, "stonjourner": 5, "wooloo": 15}, "stonjourner", 0.01, (24, 28)),
    "galar_route_7": ("Route 7", {"hatenna": 20, "corvisquire": 20, "impidimp": 20, "milcery": 20, "falinks": 20}, "hattrem", 0.01, (30, 34)),
    "glimwood_tangle": ("Glimwood Tangle", {"hatenna": 20, "impidimp": 20, "morelull": 20, "shiinotic": 15, "snorunt": 10, "foongus": 15}, "morgrem", 0.01, (32, 36)),
    "galar_route_8": ("Route 8", {"snom": 25, "cubchoo": 20, "frosmoth": 5, "darumaka": 20, "sneasel": 15, "snorunt": 15}, "frosmoth", 0.01, (35, 39)),
    "galar_route_9": ("Route 9", {"cursola": 10, "stonjourner": 15, "snom": 20, "beartic": 15, "vanillish": 20, "sirfetchd": 10, "sneasel": 10}, "cryogonal", 0.01, (38, 42)),
    "galar_route_10": ("Route 10", {"stunky": 20, "morgrem": 15, "scraggy": 20, "pawniard": 15, "sandaconda": 15, "toxicroak": 15}, "grimmsnarl", 0.01, (42, 46)),
    "galar_stadium_road": ("Stadium Road", {"corviknight": 15, "gigalith": 15, "flygon": 15, "hattrem": 15, "duraludon": 10, "drakloak": 10, "scrafty": 20}, "dreepy", 0.01, (46, 52)),
}
