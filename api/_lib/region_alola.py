"""
Alola campaign data (Pokémon Sun and Moon order): map, wild tables, trials and Kahunas, rival, Elite Four, Champion.
Pure data — journey.py turns it into trainers and routes. Same shape as region_hoenn.py.

Alola has no gyms. Its Island Challenge is modelled with the same eight "gym" battles the rest of the game counts:
on each of the four islands, one Totem trial (the lead is the Totem Pokémon, a level or two above the rest) and then the
island's Kahuna, each awarding a stamp that counts as a badge. The other trials of each island, Totem auras and Z-Moves
are not modelled. Authored from the games' rosters and level curve without a data source to check against; check them
against the games before relying on exact teams.
"""

REGION = "alola"
START = "iki_town"
LEAGUE_AT = "alola_pokemon_league"

MAP = {
    "iki_town": {"name": "Iki Town", "kind": "town", "heal": "Your house", "desc": "A small village on Melemele Island where the festival drums are never far away.", "exits": ["alola_route_1"]},
    "alola_route_1": {"name": "Route 1", "kind": "route", "encounter": "alola_route_1", "desc": "A sunny path of tall grass and flowers.", "exits": ["iki_town", "hauoli_city"]},
    "hauoli_city": {"name": "Hau'oli City", "kind": "town", "heal": "Pokémon Center", "desc": "A bright harbour city where the boats leave for the other islands.", "exits": ["alola_route_1", "alola_route_2", "alola_route_3"]},
    "alola_route_2": {"name": "Route 2", "kind": "route", "encounter": "alola_route_2", "desc": "A coastal road of white sand and low palms.", "exits": ["hauoli_city", "verdant_cavern"]},
    "verdant_cavern": {"name": "Verdant Cavern", "kind": "route", "encounter": "verdant_cavern", "desc": "A cave of sweet-smelling moss, where a Totem Pokémon waits.", "exits": ["alola_route_2"]},
    "alola_route_3": {"name": "Route 3", "kind": "route", "encounter": "alola_route_3", "req": {"defeated": "hala"}, "desc": "A sea route to Akala Island, bright with surf.", "exits": ["hauoli_city", "heahea_city"]},
    "heahea_city": {"name": "Heahea City", "kind": "town", "heal": "Pokémon Center", "desc": "A relaxed beach city of flower-print shirts and open sea.", "exits": ["alola_route_3", "alola_route_4"]},
    "alola_route_4": {"name": "Route 4", "kind": "route", "encounter": "alola_route_4", "desc": "A winding road under tall trees.", "exits": ["heahea_city", "lush_jungle", "paniola_town"]},
    "lush_jungle": {"name": "Lush Jungle", "kind": "route", "encounter": "lush_jungle", "req": {"defeated": "hala"}, "desc": "A thick jungle where a Totem Pokémon guards the trial.", "exits": ["alola_route_4"]},
    "paniola_town": {"name": "Paniola Town", "kind": "town", "heal": "Pokémon Center", "desc": "A ranch town of fences, grass and a famous Pokémon ranch.", "exits": ["alola_route_4", "alola_route_8"]},
    "alola_route_8": {"name": "Route 8", "kind": "route", "encounter": "alola_route_8", "req": {"defeated": "olivia"}, "desc": "A long road of hot, hard ground to Ula'ula Island.", "exits": ["paniola_town", "malie_city"]},
    "malie_city": {"name": "Malie City", "kind": "town", "heal": "Pokémon Center", "desc": "A quiet city of lanterns and gardens, built in an old style.", "exits": ["alola_route_8", "alola_route_10"]},
    "alola_route_10": {"name": "Route 10", "kind": "route", "encounter": "alola_route_10", "desc": "A mountain road toward the stars.", "exits": ["malie_city", "hokulani_observatory"]},
    "hokulani_observatory": {"name": "Hokulani Observatory", "kind": "route", "encounter": "hokulani_observatory", "desc": "A mountain observatory where a Totem Pokémon crackles with power.", "exits": ["alola_route_10", "poni_wilds"]},
    "poni_wilds": {"name": "Poni Wilds", "kind": "route", "encounter": "poni_wilds", "req": {"defeated": "nanu"}, "desc": "A wild stretch of cliffs and surf on the last island.", "exits": ["hokulani_observatory", "vast_poni_canyon"]},
    "vast_poni_canyon": {"name": "Vast Poni Canyon", "kind": "route", "encounter": "vast_poni_canyon", "desc": "A great canyon of red stone, home of the last Totem.", "exits": ["poni_wilds", "poni_grove"]},
    "poni_grove": {"name": "Poni Grove", "kind": "town", "heal": "Pokémon Center", "desc": "A wild grove on the far island, where the last Kahuna waits.", "exits": ["vast_poni_canyon", "mount_lanakila"]},
    "mount_lanakila": {"name": "Mount Lanakila", "kind": "route", "encounter": "mount_lanakila", "req": {"gyms": 8}, "desc": "A snowy mountain. Only trainers who have finished the Island Challenge may climb it.", "exits": ["poni_grove", "alola_pokemon_league"]},
    "alola_pokemon_league": {"name": "Alola Pokémon League", "kind": "town", "heal": "League lobby", "desc": "The League at the top of the mountain. Four masters and a Champion wait inside.", "exits": ["mount_lanakila"]},
}

STARTER_LINES = {
    "grass": ("rowlet", "dartrix", "decidueye"),
    "fire": ("litten", "torracat", "incineroar"),
    "water": ("popplio", "brionne", "primarina"),
}

GYMS = [
    dict(id="hala_trial", name="Captain Ilima", title="Verdant Cavern Trial", at="verdant_cavern", badge="Verdant Stamp",
         team=[("yungoos", 10), ("gumshoos", 12)], coins=800, items={"potion": 3},
         requires={"defeated": "a_rival_1"},
         intro="I'm Ilima. This is your first trial. Face the Totem Pokémon at the heart of the cave!",
         win="Well done. You've cleared the Verdant Cavern trial. The Kahuna awaits you."),
    dict(id="hala", name="Kahuna Hala", title="Melemele Island Kahuna", at="iki_town", badge="Melemele Stamp",
         team=[("makuhita", 14), ("mankey", 14), ("crabrawler", 15)], coins=1400, items={"potion": 3},
         requires={"defeated": "hala_trial"},
         intro="I'm Hala, Kahuna of Melemele. Show me the heart of an island challenger!",
         win="Hm! A fine battle. You've earned the Melemele stamp."),
    dict(id="mallow_trial", name="Captain Mallow", title="Lush Jungle Trial", at="lush_jungle", badge="Jungle Stamp",
         team=[("fomantis", 22), ("steenee", 22), ("lurantis", 24)], coins=2000, items={"superpotion": 2},
         requires={"defeated": "a_rival_2"},
         intro="I'm Mallow! The trial's Totem is waiting deep in the jungle. Let's go!",
         win="You did it! The Totem's aura has faded. Go see the Kahuna!"),
    dict(id="olivia", name="Kahuna Olivia", title="Akala Island Kahuna", at="paniola_town", badge="Akala Stamp",
         team=[("nosepass", 26), ("boldore", 26), ("rockruff", 28)], coins=2600, items={"superpotion": 3},
         requires={"defeated": "mallow_trial"},
         intro="I'm Olivia, Kahuna of Akala. Prepare yourself!",
         win="Wonderful. You've earned the Akala stamp."),
    dict(id="sophocles_trial", name="Captain Sophocles", title="Hokulani Observatory Trial", at="hokulani_observatory", badge="Observatory Stamp",
         team=[("charjabug", 33), ("togedemaru", 33), ("vikavolt", 35)], coins=3200, items={"hyperpotion": 2},
         requires={"defeated": "a_rival_3"},
         intro="I'm Sophocles. The Totem here is charged. Let's see if you can handle the voltage!",
         win="Whoa. You powered through! Nanu is waiting for you in Malie."),
    dict(id="nanu", name="Kahuna Nanu", title="Ula'ula Island Kahuna", at="malie_city", badge="Ula'ula Stamp",
         team=[("persian", 38), ("krokorok", 38), ("sableye", 39), ("gengar", 41)], coins=3800, items={"hyperpotion": 2},
         requires={"defeated": "sophocles_trial"},
         intro="I'm Nanu. I don't have patience for long battles. Come on, kid.",
         win="Hm. Not bad. Take the Ula'ula stamp."),
    dict(id="kommo_trial", name="Totem Kommo-o", title="Vast Poni Canyon Trial", at="vast_poni_canyon", badge="Canyon Stamp",
         team=[("jangmo-o", 41), ("hakamo-o", 42), ("kommo-o", 44)], coins=4600, items={"hyperpotion": 3},
         requires={"defeated": "nanu"},
         intro="The Totem of the Vast Poni Canyon rises before you, roaring with a dragon's pride.",
         win="The canyon's Totem bows to you. The last Kahuna is waiting in Poni Grove."),
    dict(id="hapu", name="Kahuna Hapu", title="Poni Island Kahuna", at="poni_grove", badge="Poni Stamp",
         team=[("dugtrio", 47), ("mudsdale", 48), ("flygon", 48), ("golem", 50)], coins=5400, items={"rare_candy": 2},
         requires={"gyms": 7}, perfect=True,
         intro="I'm Hapu, Kahuna of Poni. I'll show you what the wild island has made of me.",
         win="You've done it. You've finished the Island Challenge. The Poni stamp is yours."),
]

RIVAL_NAME = "Hau"
RIVALS = [
    dict(id="a_rival_1", at="alola_route_1", requires={}, coins=500, items={"potion": 2},
         intro="Hey! Let's have a battle, you and me! Alola!",
         win="Whoa, nice one! That was awesome!"),
    dict(id="a_rival_2", at="alola_route_4", requires={"defeated": "hala"}, coins=2000, items={"superpotion": 1},
         intro="I've been training since Melemele! Come on, let's battle again!",
         win="Aw, you won again! But I'm getting stronger!"),
    dict(id="a_rival_3", at="alola_route_10", requires={"defeated": "olivia"}, coins=3400, items={"hyperpotion": 2},
         intro="I'm not holding back this time! Show me what you've got!",
         win="Wow! You're so strong! I want to keep up with you!"),
    dict(id="a_rival_4", at="mount_lanakila", requires={"gyms": 8}, coins=5400, items={"maxpotion": 2},
         intro="This is it! The League is right there! Let's give it everything!",
         win="That was incredible! Go on, the Champion is waiting for you!"),
]
RIVAL_SPECS = {
    "a_rival_1": lambda base, mid, fin: [(base, 5)],
    "a_rival_2": lambda base, mid, fin: [("pikipek", 20), ("magnemite", 20), (mid, 24)],
    "a_rival_3": lambda base, mid, fin: [("trumbeak", 34), ("raichu", 35), ("kadabra", 34), (mid, 37)],
    "a_rival_4": lambda base, mid, fin: [("toucannon", 52), ("raichu", 52), ("alakazam", 51), ("tauros", 52), ("snorlax", 52), (fin, 55)],
}

STORY_ORDER = ["a_rival_1", "hala_trial", "hala", "a_rival_2", "mallow_trial", "olivia", "a_rival_3", "sophocles_trial", "nanu",
               "kommo_trial", "hapu", "a_rival_4", "elite_hala", "elite_olivia", "acerola", "kahili", "alola_champion"]

ELITE_FOUR = [
    dict(id="elite_hala", name="Hala", title="Elite Four — Fighting", coins=5500,
         team=[("hariyama", 54), ("primeape", 54), ("bewear", 54), ("poliwrath", 55), ("crabominable", 55)],
         requires={"gyms": 8, "defeated": "a_rival_4"},
         intro="I'm Hala again, and this time I'm not holding back. Let's see how far you've come!",
         win="Hm! You've grown strong. Go on."),
    dict(id="elite_olivia", name="Olivia", title="Elite Four — Rock", coins=5500,
         team=[("relicanth", 54), ("carbink", 54), ("golem", 55), ("probopass", 55), ("rockruff", 56)],
         requires={"defeated": "elite_hala"},
         intro="I'm Olivia. Let's see if the Island Challenge truly made you strong.",
         win="Wonderful. On you go."),
    dict(id="acerola", name="Acerola", title="Elite Four — Ghost", coins=5800,
         team=[("sableye", 54), ("drifblim", 54), ("dhelmise", 55), ("froslass", 55), ("palossand", 56)],
         requires={"defeated": "elite_olivia"},
         intro="Hi, I'm Acerola! I'm the youngest of the four, but I'm not going easy on you!",
         win="Oh no! You're really strong! Go on to the next one."),
    dict(id="kahili", name="Kahili", title="Elite Four — Flying", coins=6000,
         team=[("skarmory", 54), ("crobat", 54), ("mandibuzz", 55), ("pelipper", 55), ("toucannon", 57)],
         requires={"defeated": "acerola"},
         intro="I'm Kahili. Golf and battling both demand focus. Show me yours.",
         win="Bravo. The Champion awaits."),
]
CHAMPION = dict(id="alola_champion", name="Professor Kukui", title="Alola Pokémon League Champion", coins=12000,
                items={"rare_candy": 5, "exp_all": 1},
                team=[("rockruff", 56), ("braviary", 56), ("magnezone", 56), ("snorlax", 56), ("ninetales", 56), ("incineroar", 58)],
                requires={"defeated": "kahili"},
                intro="I'm Kukui, the first Champion of Alola. Let's make this the battle of a lifetime. Alola!",
                win="You did it! You are the Champion of Alola!")

WILD = {
    "alola_route_1": ("Route 1", {"pikipek": 30, "yungoos": 30, "grubbin": 20, "rattata": 20}, "cutiefly", 0.008, (2, 4)),
    "alola_route_2": ("Route 2", {"pikipek": 25, "yungoos": 25, "grubbin": 15, "crabrawler": 15, "mankey": 10, "cutiefly": 10}, "mudbray", 0.01, (3, 6)),
    "verdant_cavern": ("Verdant Cavern", {"rattata": 25, "zubat": 25, "diglett": 20, "yungoos": 15, "grubbin": 15}, "makuhita", 0.01, (6, 9)),
    "alola_route_3": ("Route 3", {"wingull": 30, "tentacool": 25, "pelipper": 15, "crabrawler": 15, "mareanie": 15}, "mareanie", 0.01, (12, 16)),
    "alola_route_4": ("Route 4", {"pikipek": 20, "trumbeak": 20, "yungoos": 15, "bounsweet": 15, "mudbray": 15, "ledyba": 15}, "bounsweet", 0.01, (14, 19)),
    "lush_jungle": ("Lush Jungle", {"fomantis": 25, "bounsweet": 20, "steenee": 10, "morelull": 20, "paras": 15, "ledyba": 10}, "comfey", 0.01, (20, 24)),
    "alola_route_8": ("Route 8", {"mudbray": 20, "mankey": 20, "stufful": 20, "rockruff": 20, "trumbeak": 20}, "oranguru", 0.01, (24, 28)),
    "alola_route_10": ("Route 10", {"stufful": 20, "bewear": 5, "passimian": 15, "oranguru": 10, "mudsdale": 15, "boldore": 15, "salandit": 20}, "togedemaru", 0.01, (30, 34)),
    "hokulani_observatory": ("Hokulani Observatory", {"magnemite": 25, "charjabug": 20, "togedemaru": 20, "cutiefly": 15, "rattata": 20}, "vikavolt", 0.01, (32, 36)),
    "poni_wilds": ("Poni Wilds", {"mareanie": 20, "wingull": 20, "pelipper": 15, "stufful": 15, "mudsdale": 15, "lurantis": 15}, "drampa", 0.01, (36, 40)),
    "vast_poni_canyon": ("Vast Poni Canyon", {"jangmo-o": 25, "hakamo-o": 10, "golem": 15, "graveler": 20, "mudsdale": 15, "dugtrio": 15}, "komala", 0.01, (38, 44)),
    "mount_lanakila": ("Mount Lanakila", {"crabominable": 20, "ninetales": 15, "golbat": 20, "persian": 15, "bewear": 15, "sneasel": 15}, "turtonator", 0.01, (44, 50)),
}
