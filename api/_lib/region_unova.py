"""
Unova campaign data (Pokémon Black and White order): map, wild tables, gym leaders, rival, Elite Four, Champion.
Pure data — journey.py turns it into trainers and routes. Same shape as region_hoenn.py.
Authored from the games' rosters and level curve without a data source to check against; check them against the
games before relying on exact teams. Levels of the League are eased to match this campaign's curve.
"""

REGION = "unova"
START = "nuvema_town"
LEAGUE_AT = "unova_pokemon_league"

MAP = {
    "nuvema_town": {"name": "Nuvema Town", "kind": "town", "heal": "Your house", "desc": "A small, quiet town at the edge of the sea.", "exits": ["unova_route_1"]},
    "unova_route_1": {"name": "Route 1", "kind": "route", "encounter": "unova_route_1", "desc": "A short grassy path to the next town.", "exits": ["nuvema_town", "accumula_town"]},
    "accumula_town": {"name": "Accumula Town", "kind": "town", "heal": "Pokémon Center", "desc": "A town of old streets and a lively plaza.", "exits": ["unova_route_1", "unova_route_2"]},
    "unova_route_2": {"name": "Route 2", "kind": "route", "encounter": "unova_route_2", "desc": "A bright road of tall grass and short trees.", "exits": ["accumula_town", "striaton_city"]},
    "striaton_city": {"name": "Striaton City", "kind": "town", "heal": "Pokémon Center", "desc": "A city with a restaurant that doubles as a Gym.", "exits": ["unova_route_2", "unova_route_3"]},
    "unova_route_3": {"name": "Route 3", "kind": "route", "encounter": "unova_route_3", "req": {"defeated": "cilan"}, "desc": "A dry road across open fields.", "exits": ["striaton_city", "nacrene_city"]},
    "nacrene_city": {"name": "Nacrene City", "kind": "town", "heal": "Pokémon Center", "desc": "A city of warehouses turned museum, with a Gym inside.", "exits": ["unova_route_3", "pinwheel_forest"]},
    "pinwheel_forest": {"name": "Pinwheel Forest", "kind": "route", "encounter": "pinwheel_forest", "req": {"defeated": "lenora"}, "desc": "A forest of wooden bridges and thick leaves.", "exits": ["nacrene_city", "castelia_city"]},
    "castelia_city": {"name": "Castelia City", "kind": "town", "heal": "Pokémon Center", "desc": "The region's biggest city, all towers and traffic.", "exits": ["pinwheel_forest", "unova_route_4"]},
    "unova_route_4": {"name": "Route 4", "kind": "route", "encounter": "unova_route_4", "req": {"defeated": "burgh"}, "desc": "A desert road of hot sand and old ruins.", "exits": ["castelia_city", "nimbasa_city"]},
    "nimbasa_city": {"name": "Nimbasa City", "kind": "town", "heal": "Pokémon Center", "desc": "An amusement-park city of Ferris wheels and music.", "exits": ["unova_route_4", "unova_route_5"]},
    "unova_route_5": {"name": "Route 5", "kind": "route", "encounter": "unova_route_5", "req": {"defeated": "elesa"}, "desc": "A road beneath a huge suspension bridge.", "exits": ["nimbasa_city", "driftveil_city"]},
    "driftveil_city": {"name": "Driftveil City", "kind": "town", "heal": "Pokémon Center", "desc": "A harbour town of markets and cargo.", "exits": ["unova_route_5", "unova_route_6"]},
    "unova_route_6": {"name": "Route 6", "kind": "route", "encounter": "unova_route_6", "req": {"defeated": "clay"}, "desc": "A damp road through an old mining valley.", "exits": ["driftveil_city", "chargestone_cave"]},
    "chargestone_cave": {"name": "Chargestone Cave", "kind": "route", "encounter": "chargestone_cave", "desc": "A cave of floating, crackling stones.", "exits": ["unova_route_6", "unova_route_7"]},
    "unova_route_7": {"name": "Route 7", "kind": "route", "encounter": "unova_route_7", "desc": "A windswept road toward the airport town.", "exits": ["chargestone_cave", "mistralton_city"]},
    "mistralton_city": {"name": "Mistralton City", "kind": "town", "heal": "Pokémon Center", "desc": "An airport town where cargo planes come and go.", "exits": ["unova_route_7", "twist_mountain"]},
    "twist_mountain": {"name": "Twist Mountain", "kind": "route", "encounter": "twist_mountain", "req": {"defeated": "skyla"}, "desc": "A snowy cave that twists up through the rock.", "exits": ["mistralton_city", "icirrus_city"]},
    "icirrus_city": {"name": "Icirrus City", "kind": "town", "heal": "Pokémon Center", "desc": "A cold city of ice and frozen waterfalls.", "exits": ["twist_mountain", "unova_route_9"]},
    "unova_route_9": {"name": "Route 9", "kind": "route", "encounter": "unova_route_9", "req": {"defeated": "brycen"}, "desc": "A bridge-lined road through snow and wind.", "exits": ["icirrus_city", "opelucid_city"]},
    "opelucid_city": {"name": "Opelucid City", "kind": "town", "heal": "Pokémon Center", "desc": "A city of white towers where dragons are said to sleep.", "exits": ["unova_route_9", "unova_route_10"]},
    "unova_route_10": {"name": "Route 10", "kind": "route", "encounter": "unova_route_10", "req": {"gyms": 8}, "desc": "A rugged road to the gate of the League.", "exits": ["opelucid_city", "unova_victory_road"]},
    "unova_victory_road": {"name": "Victory Road", "kind": "route", "encounter": "unova_victory_road", "desc": "A great cave. Only trainers with eight badges ever see its end.", "exits": ["unova_route_10", "unova_pokemon_league"]},
    "unova_pokemon_league": {"name": "Unova Pokémon League", "kind": "town", "heal": "League lobby", "desc": "The League. Four masters and a Champion wait beyond the doors.", "exits": ["unova_victory_road"]},
}

STARTER_LINES = {
    "grass": ("snivy", "servine", "serperior"),
    "fire": ("tepig", "pignite", "emboar"),
    "water": ("oshawott", "dewott", "samurott"),
}

GYMS = [
    dict(id="cilan", name="Cilan", title="Striaton City Gym Leader", at="striaton_city", badge="Trio Badge",
         team=[("lillipup", 12), ("pansage", 14)], coins=800, items={"potion": 3},
         requires={"defeated": "u_rival_1"},
         intro="I'm Cilan, a connoisseur of Pokémon and flavours alike. Allow me to test your palate for battle.",
         win="Splendid. The Trio Badge is yours."),
    dict(id="lenora", name="Lenora", title="Nacrene City Gym Leader", at="nacrene_city", badge="Basic Badge",
         team=[("herdier", 18), ("watchog", 20)], coins=1400, items={"potion": 3},
         intro="I'm Lenora. I study Pokémon at the museum, and I fight like I research: thoroughly.",
         win="Fascinating. You've earned the Basic Badge."),
    dict(id="burgh", name="Burgh", title="Castelia City Gym Leader", at="castelia_city", badge="Insect Badge",
         team=[("whirlipede", 21), ("dwebble", 21), ("leavanny", 23)], coins=1900, items={"superpotion": 2},
         requires={"defeated": "lenora"},
         intro="I'm Burgh. Bugs inspire my art. Will you inspire me with a good battle?",
         win="Magnificent! The Insect Badge is yours."),
    dict(id="elesa", name="Elesa", title="Nimbasa City Gym Leader", at="nimbasa_city", badge="Bolt Badge",
         team=[("emolga", 25), ("emolga", 25), ("zebstrika", 27)], coins=2500, items={"superpotion": 3},
         requires={"defeated": "u_rival_2"},
         intro="I'm Elesa. I model, and I battle with a spark. Don't blink.",
         win="You shocked me. The Bolt Badge is yours."),
    dict(id="clay", name="Clay", title="Driftveil City Gym Leader", at="driftveil_city", badge="Quake Badge",
         team=[("krokorok", 29), ("palpitoad", 29), ("excadrill", 31)], coins=3100, items={"hyperpotion": 2},
         requires={"defeated": "elesa"},
         intro="I'm Clay. I built this city, and nobody gets past me. Let's see if you can dig deeper.",
         win="Well I'll be! The Quake Badge is yours."),
    dict(id="skyla", name="Skyla", title="Mistralton City Gym Leader", at="mistralton_city", badge="Jet Badge",
         team=[("swoobat", 33), ("swanna", 33), ("skarmory", 35)], coins=3700, items={"hyperpotion": 2},
         requires={"defeated": "u_rival_3"},
         intro="I'm Skyla, a pilot and a Gym Leader. Buckle up!",
         win="What a flight! The Jet Badge is yours."),
    dict(id="brycen", name="Brycen", title="Icirrus City Gym Leader", at="icirrus_city", badge="Freeze Badge",
         team=[("vanillish", 37), ("cryogonal", 37), ("beartic", 39)], coins=4400, items={"hyperpotion": 3},
         requires={"defeated": "skyla"},
         intro="I'm Brycen. I train in the cold so my Pokémon and I stay sharp. Let's begin.",
         win="Your spirit melts the ice. The Freeze Badge is yours."),
    dict(id="drayden", name="Drayden", title="Opelucid City Gym Leader", at="opelucid_city", badge="Legend Badge",
         team=[("druddigon", 41), ("flygon", 41), ("haxorus", 43)], coins=5200, items={"rare_candy": 2},
         requires={"gyms": 7}, perfect=True,
         intro="I'm Drayden, the Mayor of Opelucid and a student of dragons. Show me a trainer worth the League.",
         win="Remarkable. The Legend Badge is yours."),
]

RIVAL_NAME = "Cheren"
RIVALS = [
    dict(id="u_rival_1", at="unova_route_2", requires={}, coins=500, items={"potion": 2},
         intro="There you are! Let's see how strong our partners have become.",
         win="You're good. I'll keep training!"),
    dict(id="u_rival_2", at="unova_route_4", requires={"defeated": "burgh"}, coins=1900, items={"superpotion": 1},
         intro="I've been working hard since Castelia. This time, I won't lose!",
         win="Hm. You're still ahead. I'll close the gap."),
    dict(id="u_rival_3", at="unova_route_6", requires={"defeated": "clay"}, coins=3300, items={"hyperpotion": 2},
         intro="A trainer must keep improving. Let's see if I have!",
         win="Even now you beat me... I'll beat you at the League."),
    dict(id="u_rival_4", at="unova_route_10", requires={"gyms": 8}, coins=5400, items={"maxpotion": 2},
         intro="This is the last test before the League. I'm giving it everything!",
         win="I gave it my all... Go on. The League is waiting."),
]
RIVAL_SPECS = {
    "u_rival_1": lambda base, mid, fin: [(base, 5)],
    "u_rival_2": lambda base, mid, fin: [("herdier", 22), ("tranquill", 22), (mid, 24)],
    "u_rival_3": lambda base, mid, fin: [("stoutland", 32), ("unfezant", 31), ("zebstrika", 31), (mid, 33)],
    "u_rival_4": lambda base, mid, fin: [("stoutland", 49), ("unfezant", 48), ("zoroark", 49), ("reuniclus", 48), ("ferrothorn", 48), (fin, 52)],
}

STORY_ORDER = ["u_rival_1", "cilan", "lenora", "burgh", "u_rival_2", "elesa", "clay", "u_rival_3", "skyla", "brycen",
               "drayden", "u_rival_4", "shauntal", "marshal", "grimsley", "caitlin", "unova_champion"]

ELITE_FOUR = [
    dict(id="shauntal", name="Shauntal", title="Elite Four — Ghost", coins=5500,
         team=[("cofagrigus", 49), ("jellicent", 49), ("golurk", 49), ("chandelure", 51)],
         requires={"gyms": 8, "defeated": "u_rival_4"},
         intro="I'm Shauntal. I write stories, and I'd like you to be in my next chapter. Shall we?",
         win="Wonderful. You've earned your place in the story."),
    dict(id="marshal", name="Marshal", title="Elite Four — Fighting", coins=5500,
         team=[("throh", 49), ("sawk", 49), ("mienshao", 49), ("conkeldurr", 51)],
         requires={"defeated": "shauntal"},
         intro="I'm Marshal. Strength comes from hard training. Let's see how much you have.",
         win="Impressive. Go on, trainer."),
    dict(id="grimsley", name="Grimsley", title="Elite Four — Dark", coins=5800,
         team=[("scrafty", 49), ("krookodile", 49), ("liepard", 49), ("bisharp", 51)],
         requires={"defeated": "marshal"},
         intro="I'm Grimsley. Battles are gambles. Let's see how lucky you are.",
         win="The dice fell your way. On you go."),
    dict(id="caitlin", name="Caitlin", title="Elite Four — Psychic", coins=6000,
         team=[("musharna", 49), ("gothitelle", 49), ("sigilyph", 49), ("reuniclus", 51)],
         requires={"defeated": "grimsley"},
         intro="I'm Caitlin. I seek a trainer who can stir my calm. Do you think you're the one?",
         win="You stirred me after all. The Champion is waiting."),
]
CHAMPION = dict(id="unova_champion", name="Alder", title="Unova Pokémon League Champion", coins=12000,
                items={"rare_candy": 5, "exp_all": 1},
                team=[("accelgor", 54), ("bouffalant", 54), ("druddigon", 54), ("vanilluxe", 54), ("escavalier", 54), ("volcarona", 56)],
                requires={"defeated": "caitlin"},
                intro="I'm Alder, the Champion of Unova. I want to feel the bond between you and your Pokémon.",
                win="What a battle! You are the new Champion of Unova!")

WILD = {
    "unova_route_1": ("Route 1", {"patrat": 40, "lillipup": 40, "purrloin": 20}, "pidove", 0.008, (2, 4)),
    "unova_route_2": ("Route 2", {"patrat": 30, "lillipup": 30, "purrloin": 20, "pidove": 20}, "pansage", 0.01, (3, 5)),
    "unova_route_3": ("Route 3", {"lillipup": 25, "purrloin": 25, "pidove": 20, "sewaddle": 15, "roggenrola": 15}, "timburr", 0.01, (8, 11)),
    "pinwheel_forest": ("Pinwheel Forest", {"sewaddle": 20, "venipede": 20, "timburr": 20, "tympole": 15, "cottonee": 10, "petilil": 15}, "pansear", 0.01, (13, 17)),
    "unova_route_4": ("Route 4", {"sandile": 30, "darumaka": 20, "scraggy": 20, "maractus": 15, "dwebble": 15}, "archen", 0.008, (18, 22)),
    "unova_route_5": ("Route 5", {"minccino": 25, "liepard": 20, "gothita": 15, "solosis": 15, "munna": 10, "zebstrika": 15}, "elgyem", 0.01, (23, 26)),
    "unova_route_6": ("Route 6", {"deerling": 20, "sawsbuck": 5, "swadloon": 20, "tranquill": 20, "karrablast": 15, "shelmet": 15, "ferroseed": 5}, "zorua", 0.01, (27, 31)),
    "chargestone_cave": ("Chargestone Cave", {"boldore": 25, "joltik": 25, "ferroseed": 15, "klink": 20, "tynamo": 15}, "elgyem", 0.01, (30, 34)),
    "unova_route_7": ("Route 7", {"tranquill": 20, "swoobat": 15, "gurdurr": 15, "mandibuzz": 5, "vullaby": 15, "rufflet": 15, "karrablast": 15}, "braviary", 0.01, (32, 35)),
    "twist_mountain": ("Twist Mountain", {"boldore": 20, "gurdurr": 15, "cubchoo": 20, "vanillite": 20, "duosion": 10, "beartic": 5, "klang": 10}, "axew", 0.01, (36, 40)),
    "unova_route_9": ("Route 9", {"cinccino": 20, "scolipede": 15, "mienshao": 15, "foongus": 20, "lilligant": 15, "amoonguss": 15}, "lampent", 0.01, (38, 42)),
    "unova_route_10": ("Route 10", {"gurdurr": 20, "mienshao": 15, "throh": 15, "sawk": 15, "scrafty": 20, "bisharp": 15}, "druddigon", 0.01, (44, 48)),
    "unova_victory_road": ("Victory Road", {"boldore": 15, "gurdurr": 15, "fraxure": 15, "eelektrik": 15, "druddigon": 15, "zoroark": 5, "krookodile": 20}, "haxorus", 0.008, (46, 52)),
}
