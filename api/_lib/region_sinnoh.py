"""
Sinnoh campaign data (Pokémon Platinum order): map, wild tables, gym leaders, rival, Elite Four, Champion.
Pure data — journey.py turns it into trainers and routes. Same shape as region_hoenn.py.
Authored from the games' rosters and level curve without a data source to check against; check them against the
games before relying on exact teams.
"""

REGION = "sinnoh"
START = "twinleaf_town"
LEAGUE_AT = "sinnoh_pokemon_league"

MAP = {
    "twinleaf_town": {"name": "Twinleaf Town", "kind": "town", "heal": "Your house", "desc": "A small town of quiet snow-dusted houses at the edge of the region.", "exits": ["sinnoh_route_201"]},
    "sinnoh_route_201": {"name": "Route 201", "kind": "route", "encounter": "sinnoh_route_201", "desc": "A short path of tall grass leading out of town.", "exits": ["twinleaf_town", "sandgem_town"]},
    "sandgem_town": {"name": "Sandgem Town", "kind": "town", "heal": "Pokémon Center", "desc": "A seaside town with a famous research lab.", "exits": ["sinnoh_route_201", "sinnoh_route_202"]},
    "sinnoh_route_202": {"name": "Route 202", "kind": "route", "encounter": "sinnoh_route_202", "desc": "A road of ponds and low trees toward the big city.", "exits": ["sandgem_town", "jubilife_city"]},
    "jubilife_city": {"name": "Jubilife City", "kind": "town", "heal": "Pokémon Center", "desc": "A bright, crowded city of towers and shops.", "exits": ["sinnoh_route_202", "sinnoh_route_203"]},
    "sinnoh_route_203": {"name": "Route 203", "kind": "route", "encounter": "sinnoh_route_203", "desc": "A rocky road that slopes toward the mines.", "exits": ["jubilife_city", "oreburgh_city", "sinnoh_route_204"]},
    "oreburgh_city": {"name": "Oreburgh City", "kind": "town", "heal": "Pokémon Center", "desc": "A coal-mining town of dust and warm lamplight.", "exits": ["sinnoh_route_203"]},
    "sinnoh_route_204": {"name": "Route 204", "kind": "route", "encounter": "sinnoh_route_204", "req": {"defeated": "roark"}, "desc": "A flowered path that bends north.", "exits": ["sinnoh_route_203", "floaroma_town"]},
    "floaroma_town": {"name": "Floaroma Town", "kind": "town", "heal": "Pokémon Center", "desc": "A town of flower fields and honey.", "exits": ["sinnoh_route_204", "sinnoh_route_205"]},
    "sinnoh_route_205": {"name": "Route 205", "kind": "route", "encounter": "sinnoh_route_205", "desc": "A riverside road that runs toward a dense forest.", "exits": ["floaroma_town", "eterna_forest"]},
    "eterna_forest": {"name": "Eterna Forest", "kind": "route", "encounter": "eterna_forest", "desc": "An old, dim forest where light barely reaches the ground.", "exits": ["sinnoh_route_205", "eterna_city"]},
    "eterna_city": {"name": "Eterna City", "kind": "town", "heal": "Pokémon Center", "desc": "A city of old stones with a Gym wrapped in greenery.", "exits": ["eterna_forest", "sinnoh_route_208"]},
    "sinnoh_route_208": {"name": "Route 208", "kind": "route", "encounter": "sinnoh_route_208", "req": {"defeated": "gardenia"}, "desc": "A road across rolling hills toward Hearthome.", "exits": ["eterna_city", "hearthome_city"]},
    "hearthome_city": {"name": "Hearthome City", "kind": "town", "heal": "Pokémon Center", "desc": "The region's great trade city, with a theatre and a haunted Gym.", "exits": ["sinnoh_route_208", "sinnoh_route_215", "sinnoh_route_218"]},
    "sinnoh_route_215": {"name": "Route 215", "kind": "route", "encounter": "sinnoh_route_215", "req": {"defeated": "fantina"}, "desc": "A windy road beneath the cliffs.", "exits": ["hearthome_city", "veilstone_city"]},
    "veilstone_city": {"name": "Veilstone City", "kind": "town", "heal": "Pokémon Center", "desc": "A city built into a cliff, home of a fighting-style Gym.", "exits": ["sinnoh_route_215", "sinnoh_route_214", "sinnoh_route_222"]},
    "sinnoh_route_214": {"name": "Route 214", "kind": "route", "encounter": "sinnoh_route_214", "req": {"defeated": "maylene"}, "desc": "A rough road that leads to the lakeside lands.", "exits": ["veilstone_city", "pastoria_city"]},
    "pastoria_city": {"name": "Pastoria City", "kind": "town", "heal": "Pokémon Center", "desc": "A marsh city of wooden walkways and water.", "exits": ["sinnoh_route_214"]},
    "sinnoh_route_218": {"name": "Route 218", "kind": "route", "encounter": "sinnoh_route_218", "req": {"defeated": "crasher_wake"}, "desc": "A calm road along the water to the west.", "exits": ["hearthome_city", "canalave_city"]},
    "canalave_city": {"name": "Canalave City", "kind": "town", "heal": "Pokémon Center", "desc": "A harbour city of ships and iron.", "exits": ["sinnoh_route_218", "sinnoh_route_217"]},
    "sinnoh_route_217": {"name": "Route 217", "kind": "route", "encounter": "sinnoh_route_217", "req": {"defeated": "byron"}, "desc": "A snowbound road beaten by hard wind.", "exits": ["canalave_city", "snowpoint_city"]},
    "snowpoint_city": {"name": "Snowpoint City", "kind": "town", "heal": "Pokémon Center", "desc": "A town under permanent snow, built around a frozen Gym.", "exits": ["sinnoh_route_217"]},
    "sinnoh_route_222": {"name": "Route 222", "kind": "route", "encounter": "sinnoh_route_222", "req": {"defeated": "candice"}, "desc": "A bright coastal road leading to the sunniest city.", "exits": ["veilstone_city", "sunyshore_city"]},
    "sunyshore_city": {"name": "Sunyshore City", "kind": "town", "heal": "Pokémon Center", "desc": "A solar-powered city of glass and light.", "exits": ["sinnoh_route_222", "sinnoh_route_223"]},
    "sinnoh_route_223": {"name": "Route 223", "kind": "route", "encounter": "sinnoh_route_223", "req": {"gyms": 8}, "desc": "A sea route with strong currents toward the League.", "exits": ["sunyshore_city", "sinnoh_victory_road"]},
    "sinnoh_victory_road": {"name": "Victory Road", "kind": "route", "encounter": "sinnoh_victory_road", "desc": "A great cave. Only trainers with eight badges ever see its end.", "exits": ["sinnoh_route_223", "sinnoh_pokemon_league"]},
    "sinnoh_pokemon_league": {"name": "Sinnoh Pokémon League", "kind": "town", "heal": "League lobby", "desc": "The League. Four masters and a Champion wait beyond the doors.", "exits": ["sinnoh_victory_road"]},
}

STARTER_LINES = {
    "grass": ("turtwig", "grotle", "torterra"),
    "fire": ("chimchar", "monferno", "infernape"),
    "water": ("piplup", "prinplup", "empoleon"),
}

GYMS = [
    dict(id="roark", name="Roark", title="Oreburgh City Gym Leader", at="oreburgh_city", badge="Coal Badge",
         team=[("geodude", 12), ("onix", 12), ("cranidos", 14)], coins=800, items={"potion": 3},
         requires={"defeated": "s_rival_1"},
         intro="I'm Roark. I dig for fossils and I battle like I dig: steadily, and all the way down. Show me what you've got.",
         win="You've got what it takes. Please take the Coal Badge."),
    dict(id="gardenia", name="Gardenia", title="Eterna City Gym Leader", at="eterna_city", badge="Forest Badge",
         team=[("cherubi", 20), ("turtwig", 20), ("roserade", 22)], coins=1400, items={"potion": 3},
         intro="I'm Gardenia. My Pokémon grow strong in sunlight and patience. Let me show you how green can hit back.",
         win="Oh, you pruned me right back. The Forest Badge is yours."),
    dict(id="fantina", name="Fantina", title="Hearthome City Gym Leader", at="hearthome_city", badge="Relic Badge",
         team=[("duskull", 24), ("haunter", 24), ("mismagius", 26)], coins=1800, items={"superpotion": 2},
         requires={"defeated": "s_rival_2"},
         intro="I am Fantina. On stage or in battle, I give a performance to remember. Do try to keep up!",
         win="You have bested me. How marvellous. The Relic Badge is yours."),
    dict(id="maylene", name="Maylene", title="Veilstone City Gym Leader", at="veilstone_city", badge="Cobble Badge",
         team=[("meditite", 28), ("machoke", 29), ("lucario", 32)], coins=2400, items={"superpotion": 3},
         requires={"defeated": "fantina"},
         intro="I'm Maylene. I train every day, and I'm not holding back. Give me everything you have!",
         win="I'm beaten... you've earned the Cobble Badge."),
    dict(id="crasher_wake", name="Crasher Wake", title="Pastoria City Gym Leader", at="pastoria_city", badge="Fen Badge",
         team=[("gyarados", 33), ("quagsire", 34), ("floatzel", 37)], coins=3000, items={"hyperpotion": 2},
         requires={"defeated": "maylene"},
         intro="Crasher Wake here! Water or wrestling, I go in hard. Hold on tight!",
         win="Whoa, what a crush! The Fen Badge is yours."),
    dict(id="byron", name="Byron", title="Canalave City Gym Leader", at="canalave_city", badge="Mine Badge",
         team=[("bronzor", 37), ("steelix", 38), ("bastiodon", 41)], coins=3600, items={"hyperpotion": 2},
         requires={"defeated": "s_rival_3"},
         intro="I'm Byron. My Pokémon are as hard as the iron I forged. Can you break them?",
         win="Remarkable. You've forged a bond. The Mine Badge is yours."),
    dict(id="candice", name="Candice", title="Snowpoint City Gym Leader", at="snowpoint_city", badge="Icicle Badge",
         team=[("snover", 38), ("sneasel", 38), ("medicham", 40), ("abomasnow", 42)], coins=4400, items={"hyperpotion": 3},
         requires={"defeated": "byron"},
         intro="I'm Candice! Focus, fun and ice. Let's go all out and freeze the day!",
         win="Wow, you melted me! The Icicle Badge is yours."),
    dict(id="volkner", name="Volkner", title="Sunyshore City Gym Leader", at="sunyshore_city", badge="Beacon Badge",
         team=[("jolteon", 46), ("raichu", 46), ("luxray", 48), ("electivire", 50)], coins=5200, items={"rare_candy": 2},
         requires={"gyms": 7}, perfect=True,
         intro="I'm Volkner. I've been waiting for a battle worth my full power. Show me you're it.",
         win="Finally. A battle that lit me up. The Beacon Badge is yours."),
]

RIVAL_NAME = "Barry"
RIVALS = [
    dict(id="s_rival_1", at="sinnoh_route_202", requires={}, coins=500, items={"potion": 2},
         intro="Hey, you! Let's have a battle right now! My partner and I are ready!",
         win="Whoa, you're quick! I'll beat you next time!"),
    dict(id="s_rival_2", at="sinnoh_route_208", requires={"defeated": "gardenia"}, coins=1800, items={"superpotion": 1},
         intro="I got stronger since the forest! Come on, battle me!",
         win="Argh! I'll be back stronger!"),
    dict(id="s_rival_3", at="sinnoh_route_218", requires={"defeated": "crasher_wake"}, coins=3400, items={"hyperpotion": 2},
         intro="I've been training like crazy! No holding back this time!",
         win="Unbelievable! You're always one step ahead!"),
    dict(id="s_rival_4", at="sinnoh_route_223", requires={"gyms": 8}, coins=5400, items={"maxpotion": 2},
         intro="This is it! Everything I've got goes into this battle!",
         win="I gave it everything... Go on, the League is waiting."),
]
RIVAL_SPECS = {
    "s_rival_1": lambda base, mid, fin: [(base, 5)],
    "s_rival_2": lambda base, mid, fin: [("staravia", 22), ("kadabra", 22), (mid, 24)],
    "s_rival_3": lambda base, mid, fin: [("staravia", 36), ("kadabra", 35), ("buizel", 35), (mid, 38)],
    "s_rival_4": lambda base, mid, fin: [("staraptor", 52), ("alakazam", 51), ("floatzel", 52), ("rapidash", 51), ("roserade", 52), (fin, 55)],
}

STORY_ORDER = ["s_rival_1", "roark", "gardenia", "s_rival_2", "fantina", "maylene", "crasher_wake", "s_rival_3", "byron",
               "candice", "volkner", "s_rival_4", "aaron", "bertha", "flint", "lucian", "sinnoh_champion"]

ELITE_FOUR = [
    dict(id="aaron", name="Aaron", title="Elite Four — Bug", coins=5500,
         team=[("dustox", 53), ("ambipom", 53), ("drapion", 53), ("yanmega", 57), ("heracross", 54)],
         requires={"gyms": 8, "defeated": "s_rival_4"},
         intro="I'm Aaron. I know bugs, and I know battles. Prepare yourself!",
         win="Well fought. I'll pass you on. Go ahead."),
    dict(id="bertha", name="Bertha", title="Elite Four — Ground", coins=5500,
         team=[("whiscash", 55), ("gliscor", 56), ("golem", 56), ("rhyperior", 59), ("hippowdon", 55)],
         requires={"defeated": "aaron"},
         intro="I'm Bertha. Come on, dearie, show an old lady what the young ones can do.",
         win="Well, how about that. You've got spirit. Go on."),
    dict(id="flint", name="Flint", title="Elite Four — Fire", coins=5800,
         team=[("rapidash", 57), ("infernape", 61), ("steelix", 57), ("drifblim", 58), ("lopunny", 55)],
         requires={"defeated": "bertha"},
         intro="I'm Flint. I like my battles hot and my style hotter. Let's burn!",
         win="Whoa! You've put out my flame. Go on through."),
    dict(id="lucian", name="Lucian", title="Elite Four — Psychic", coins=6000,
         team=[("mr-mime", 59), ("espeon", 59), ("bronzong", 63), ("alakazam", 60), ("gallade", 59)],
         requires={"defeated": "flint"},
         intro="I'm Lucian. I would rather be reading, but a battle with a worthy trainer will do.",
         win="I see. You are a worthy challenger. The Champion awaits."),
]
CHAMPION = dict(id="sinnoh_champion", name="Cynthia", title="Sinnoh Pokémon League Champion", coins=12000,
                items={"rare_candy": 5, "exp_all": 1},
                team=[("spiritomb", 61), ("roserade", 60), ("gastrodon", 60), ("lucario", 63), ("milotic", 63), ("garchomp", 66)],
                requires={"defeated": "lucian"},
                intro="I'm Cynthia, the Champion of Sinnoh. I want to see how far your bond with your Pokémon can take you.",
                win="That was a wonderful battle. You are the new Champion of Sinnoh!")

WILD = {
    "sinnoh_route_201": ("Route 201", {"starly": 45, "bidoof": 40, "kricketot": 15}, "shinx", 0.008, (2, 4)),
    "sinnoh_route_202": ("Route 202", {"starly": 35, "bidoof": 30, "kricketot": 20, "shinx": 15}, "pachirisu", 0.01, (3, 5)),
    "sinnoh_route_203": ("Route 203", {"starly": 30, "bidoof": 25, "shinx": 20, "zubat": 15, "geodude": 10}, "abra", 0.01, (6, 9)),
    "sinnoh_route_204": ("Route 204", {"starly": 30, "bidoof": 20, "kricketot": 20, "budew": 15, "shinx": 15}, "roselia", 0.01, (8, 12)),
    "sinnoh_route_205": ("Route 205", {"starly": 25, "bidoof": 20, "shinx": 20, "buizel": 15, "pachirisu": 10, "combee": 10}, "cherubi", 0.01, (12, 16)),
    "eterna_forest": ("Eterna Forest", {"kricketot": 20, "budew": 15, "buneary": 15, "hoothoot": 20, "stunky": 15, "gastly": 15}, "buneary", 0.01, (13, 18)),
    "sinnoh_route_208": ("Route 208", {"bidoof": 20, "staravia": 25, "kricketune": 15, "roselia": 15, "buizel": 15, "ponyta": 10}, "gible", 0.008, (20, 24)),
    "sinnoh_route_215": ("Route 215", {"machop": 20, "staravia": 20, "luxio": 20, "gabite": 5, "girafarig": 15, "meditite": 20}, "riolu", 0.01, (25, 28)),
    "sinnoh_route_214": ("Route 214", {"machoke": 15, "gabite": 5, "girafarig": 20, "geodude": 20, "hippopotas": 20, "ponyta": 20}, "gible", 0.01, (28, 32)),
    "sinnoh_route_218": ("Route 218", {"tentacool": 25, "wingull": 25, "pelipper": 15, "finneon": 20, "buizel": 15}, "magikarp", 0.012, (33, 37)),
    "sinnoh_route_217": ("Route 217", {"snover": 25, "sneasel": 20, "swinub": 20, "snorunt": 20, "piloswine": 15}, "glalie", 0.01, (35, 39)),
    "sinnoh_route_222": ("Route 222", {"luxio": 20, "staraptor": 20, "wingull": 20, "mightyena": 15, "kadabra": 10, "ponyta": 15}, "heracross", 0.01, (42, 47)),
    "sinnoh_route_223": ("Route 223", {"tentacruel": 30, "pelipper": 25, "mantine": 15, "whiscash": 15, "gyarados": 15}, "wailord", 0.01, (44, 50)),
    "sinnoh_victory_road": ("Victory Road", {"golbat": 20, "machoke": 15, "medicham": 15, "onix": 15, "hippowdon": 15, "lucario": 5, "gabite": 15}, "garchomp", 0.008, (48, 54)),
}
