"""
Paldea campaign data (Pokémon Scarlet and Violet, the Victory Road path): map, wild tables, gym leaders, rival,
Elite Four, Champion. Pure data — journey.py turns it into trainers and routes. Same shape as region_hoenn.py.

Paldea is open: the eight gyms have no fixed order (each has no prerequisite) and the whole map can be walked from the
start, so a trainer can take them in any order. The rival's fights unlock by badge count instead. The other two
stories (Starfall Street and the Path of Legends) and Terastallization are not modelled. Gym levels stay fixed
whatever the order, and the League levels are eased to this campaign's curve. Authored from the games' rosters and
level curve without a data source to check against; check them against the games before relying on exact teams.
"""

REGION = "paldea"
START = "mesagoza"
LEAGUE_AT = "paldea_pokemon_league"

MAP = {
    "mesagoza": {"name": "Mesagoza", "kind": "town", "heal": "Pokémon Center", "desc": "The great city at the centre of Paldea, with the Academy on its hill.", "exits": ["south_province_1", "east_province_1", "west_province_1", "north_province_1", "paldea_champion_road"]},
    "south_province_1": {"name": "South Province (Area One)", "kind": "route", "encounter": "south_province_1", "desc": "Open grassland south of the city, full of wandering Pokémon.", "exits": ["mesagoza", "cortondo", "south_province_2"]},
    "cortondo": {"name": "Cortondo", "kind": "town", "heal": "Pokémon Center", "desc": "A small town in a flower-filled valley, with a Bug-type Gym.", "exits": ["south_province_1"]},
    "south_province_2": {"name": "South Province (Area Two)", "kind": "route", "encounter": "south_province_2", "desc": "Rolling hills and farmland.", "exits": ["south_province_1", "artazon", "asado_desert"]},
    "artazon": {"name": "Artazon", "kind": "town", "heal": "Pokémon Center", "desc": "A town of gardens and art, with a Grass-type Gym.", "exits": ["south_province_2"]},
    "asado_desert": {"name": "Asado Desert", "kind": "route", "encounter": "asado_desert", "desc": "A hot, windswept desert with ruins half buried in sand.", "exits": ["south_province_2"]},
    "east_province_1": {"name": "East Province (Area One)", "kind": "route", "encounter": "east_province_1", "desc": "Green hills and a long road to the coast.", "exits": ["mesagoza", "levincia", "east_province_2"]},
    "levincia": {"name": "Levincia", "kind": "town", "heal": "Pokémon Center", "desc": "A bright, modern city, home of an Electric-type Gym.", "exits": ["east_province_1"]},
    "east_province_2": {"name": "East Province (Area Two)", "kind": "route", "encounter": "east_province_2", "desc": "Cliffs and open plains along the sea.", "exits": ["east_province_1", "medali"]},
    "medali": {"name": "Medali", "kind": "town", "heal": "Pokémon Center", "desc": "A busy town of markets and hot food, with a Normal-type Gym.", "exits": ["east_province_2"]},
    "west_province_1": {"name": "West Province (Area One)", "kind": "route", "encounter": "west_province_1", "desc": "Sandy trails and low scrub.", "exits": ["mesagoza", "cascarrafa", "west_province_2"]},
    "cascarrafa": {"name": "Cascarrafa", "kind": "town", "heal": "Pokémon Center", "desc": "A city of canals and bridges, with a Water-type Gym.", "exits": ["west_province_1"]},
    "west_province_2": {"name": "West Province (Area Two)", "kind": "route", "encounter": "west_province_2", "desc": "Dry cliffs and old stone paths.", "exits": ["west_province_1", "alfornada", "casseroya_lake"]},
    "alfornada": {"name": "Alfornada", "kind": "town", "heal": "Pokémon Center", "desc": "A cliff-top town of stained glass, with a Psychic-type Gym.", "exits": ["west_province_2"]},
    "casseroya_lake": {"name": "Casseroya Lake", "kind": "route", "encounter": "casseroya_lake", "desc": "A wide, quiet lake ringed by reeds.", "exits": ["west_province_2"]},
    "north_province_1": {"name": "North Province (Area One)", "kind": "route", "encounter": "north_province_1", "desc": "Cold, open plains at the foot of the mountains.", "exits": ["mesagoza", "montenevera", "north_province_2"]},
    "montenevera": {"name": "Montenevera", "kind": "town", "heal": "Pokémon Center", "desc": "A town of old stone and grey mist, with a Ghost-type Gym.", "exits": ["north_province_1"]},
    "north_province_2": {"name": "North Province (Area Two)", "kind": "route", "encounter": "north_province_2", "desc": "A snowy trail that climbs toward the peaks.", "exits": ["north_province_1", "glaseado_mountain"]},
    "glaseado_mountain": {"name": "Glaseado Mountain", "kind": "route", "encounter": "glaseado_mountain", "desc": "A frozen peak with a lonely Ice-type Gym at the top.", "exits": ["north_province_2"]},
    "paldea_champion_road": {"name": "Champion Road", "kind": "route", "encounter": "paldea_champion_road", "req": {"gyms": 8}, "desc": "The road to the League, open only to trainers with eight badges.", "exits": ["mesagoza", "paldea_pokemon_league"]},
    "paldea_pokemon_league": {"name": "Paldea Pokémon League", "kind": "town", "heal": "League lobby", "desc": "The League, where the Elite Four and the Champion wait.", "exits": ["paldea_champion_road"]},
}

STARTER_LINES = {
    "grass": ("sprigatito", "floragato", "meowscarada"),
    "fire": ("fuecoco", "crocalor", "skeledirge"),
    "water": ("quaxly", "quaxwell", "quaquaval"),
}

GYMS = [
    dict(id="katy", name="Katy", title="Cortondo Gym Leader", at="cortondo", badge="Cortondo Badge",
         team=[("nymble", 14), ("tarountula", 14), ("teddiursa", 15)], coins=800, items={"potion": 3}, requires={},
         intro="I'm Katy, a baker and a Gym Leader. Let's see if you can handle a little sweetness and a lot of bugs!",
         win="Oh, you're good! The Cortondo Badge is yours."),
    dict(id="brassius", name="Brassius", title="Artazon Gym Leader", at="artazon", badge="Artazon Badge",
         team=[("petilil", 16), ("smoliv", 16), ("sudowoodo", 17)], coins=1400, items={"potion": 3}, requires={},
         intro="I'm Brassius, an artist! Every battle is a canvas. Let's make something wonderful.",
         win="A masterpiece! The Artazon Badge is yours."),
    dict(id="iono", name="Iono", title="Levincia Gym Leader", at="levincia", badge="Levincia Badge",
         team=[("wattrel", 23), ("bellibolt", 23), ("luxio", 23), ("mismagius", 24)], coins=2000, items={"superpotion": 2}, requires={},
         intro="Hi, everyone! It's Iono, and today we're going LIVE with a battle! Smash that like button!",
         win="You totally crushed me! The Levincia Badge is yours!"),
    dict(id="kofu", name="Kofu", title="Cascarrafa Gym Leader", at="cascarrafa", badge="Cascarrafa Badge",
         team=[("veluza", 29), ("wugtrio", 29), ("crabominable", 30)], coins=2600, items={"superpotion": 3}, requires={},
         intro="I'm Kofu, a chef and a Gym Leader. Let's cook up a good battle!",
         win="Ha ha, delicious! The Cascarrafa Badge is yours."),
    dict(id="larry", name="Larry", title="Medali Gym Leader", at="medali", badge="Medali Badge",
         team=[("komala", 35), ("dunsparce", 35), ("staraptor", 36)], coins=3200, items={"hyperpotion": 2}, requires={},
         intro="I'm Larry. I'm just an ordinary office worker... but I'll fight you all the same.",
         win="Well, that's that. The Medali Badge is yours."),
    dict(id="ryme", name="Ryme", title="Montenevera Gym Leader", at="montenevera", badge="Montenevera Badge",
         team=[("mimikyu", 41), ("houndstone", 41), ("banette", 42)], coins=3900, items={"hyperpotion": 2}, requires={},
         intro="Yo, I'm Ryme. Let's drop some bars and some battles. Come on!",
         win="You've got flow. The Montenevera Badge is yours."),
    dict(id="tulip", name="Tulip", title="Alfornada Gym Leader", at="alfornada", badge="Alfornada Badge",
         team=[("farigiraf", 44), ("gardevoir", 44), ("espathra", 45), ("florges", 44)], coins=4600, items={"hyperpotion": 3}, requires={},
         intro="I'm Tulip, a makeup artist and a Gym Leader. Let's see if you can keep your cool while I turn up the pressure.",
         win="You look good, darling. The Alfornada Badge is yours."),
    dict(id="grusha", name="Grusha", title="Glaseado Gym Leader", at="glaseado_mountain", badge="Glaseado Badge",
         team=[("frosmoth", 47), ("beartic", 47), ("cetitan", 47), ("altaria", 48)], coins=5400, items={"rare_candy": 2},
         requires={"gyms": 7}, perfect=True,
         intro="I'm Grusha. I used to be a snowboarder. Winter taught me to be patient and to strike when it counts.",
         win="Cold and clean. The Glaseado Badge is yours."),
]

RIVAL_NAME = "Nemona"
RIVALS = [
    dict(id="n_rival_1", at="mesagoza", requires={}, coins=500, items={"potion": 2},
         intro="You made it! I've been dying to battle you ever since the Academy. Let's go!",
         win="Whoa, that was fun! You're going to be great."),
    dict(id="n_rival_2", at="east_province_1", requires={"gyms": 2}, coins=2000, items={"superpotion": 1},
         intro="Hey, you've been busy! Let's see how far you've come!",
         win="Yes! That's the energy I was looking for!"),
    dict(id="n_rival_3", at="west_province_1", requires={"gyms": 5}, coins=3600, items={"hyperpotion": 2},
         intro="Five badges already? Okay, now I'm really excited. Don't hold back!",
         win="Amazing! Now I'm even more fired up!"),
    dict(id="n_rival_4", at="paldea_champion_road", requires={"gyms": 8}, coins=5600, items={"maxpotion": 2},
         intro="Eight badges! The League is right there. Let's have the battle of our lives!",
         win="That was the best battle ever! Go show them what you've got!"),
]
RIVAL_SPECS = {
    "n_rival_1": lambda base, mid, fin: [(base, 5)],
    "n_rival_2": lambda base, mid, fin: [("lucario", 22), ("pawmot", 22), (mid, 24)],
    "n_rival_3": lambda base, mid, fin: [("lucario", 36), ("corviknight", 35), ("pawmot", 35), (mid, 38)],
    "n_rival_4": lambda base, mid, fin: [("lucario", 50), ("corviknight", 49), ("pawmot", 49), ("staraptor", 50), ("tauros", 49), (fin, 53)],
}

STORY_ORDER = ["n_rival_1", "katy", "brassius", "n_rival_2", "iono", "kofu", "larry", "n_rival_3", "ryme", "tulip", "grusha",
               "n_rival_4", "rika", "poppy", "larry_elite", "hassel", "paldea_champion"]

ELITE_FOUR = [
    dict(id="rika", name="Rika", title="Elite Four — Ground", coins=5500,
         team=[("whiscash", 50), ("camerupt", 50), ("donphan", 51), ("dugtrio", 51), ("clodsire", 52)],
         requires={"gyms": 8, "defeated": "n_rival_4"},
         intro="I'm Rika. I'm calm, I'm patient, and I don't move an inch. Come at me.",
         win="You moved me. Go on to the next."),
    dict(id="poppy", name="Poppy", title="Elite Four — Steel", coins=5500,
         team=[("copperajah", 50), ("magnezone", 51), ("bronzong", 51), ("corviknight", 52), ("tinkaton", 53)],
         requires={"defeated": "rika"},
         intro="I'm Poppy! I may be small, but my Pokémon are tough as steel! Let's battle!",
         win="You did it! You're really strong! Go on!"),
    dict(id="larry_elite", name="Larry", title="Elite Four — Flying", coins=5800,
         team=[("altaria", 52), ("staraptor", 52), ("flamigo", 53), ("tropius", 53), ("skarmory", 54)],
         requires={"defeated": "poppy"},
         intro="I'm Larry again, and this time I'm on the clock for the League. Let's get it over with.",
         win="Well, that's my shift done. On you go."),
    dict(id="hassel", name="Hassel", title="Elite Four — Dragon", coins=6000,
         team=[("noivern", 53), ("dragalge", 53), ("flapple", 54), ("haxorus", 54), ("baxcalibur", 55)],
         requires={"defeated": "larry_elite"},
         intro="I'm Hassel. I teach art, and I fight with passion. Let's see yours.",
         win="Now that was art. The Champion awaits."),
]
CHAMPION = dict(id="paldea_champion", name="Geeta", title="Paldea Pokémon League Champion", coins=12000,
                items={"rare_candy": 5, "exp_all": 1},
                team=[("espathra", 56), ("gogoat", 56), ("veluza", 56), ("avalugg", 56), ("kingambit", 56), ("glimmora", 58)],
                requires={"defeated": "hassel"},
                intro="I'm Geeta, the Top Champion of Paldea. I've been waiting for a trainer like you. Show me everything.",
                win="Magnificent. You are the new Champion of Paldea!")

WILD = {
    "south_province_1": ("South Province (Area One)", {"lechonk": 25, "pawmi": 25, "tarountula": 20, "fidough": 15, "smoliv": 15}, "tandemaus", 0.008, (2, 6)),
    "south_province_2": ("South Province (Area Two)", {"lechonk": 20, "pawmi": 20, "tarountula": 15, "nymble": 15, "flittle": 15, "wooper": 15}, "fidough", 0.01, (6, 12)),
    "asado_desert": ("Asado Desert", {"wiglett": 20, "orthworm": 5, "capsakid": 25, "flittle": 20, "rellor": 15, "bombirdier": 15}, "klawf", 0.01, (14, 22)),
    "east_province_1": ("East Province (Area One)", {"pawmi": 20, "tadbulb": 20, "wattrel": 15, "smoliv": 20, "pachirisu": 15, "bellibolt": 10}, "wattrel", 0.01, (10, 20)),
    "east_province_2": ("East Province (Area Two)", {"finizen": 20, "tadbulb": 20, "wiglett": 20, "nacli": 20, "psyduck": 20}, "veluza", 0.01, (18, 28)),
    "west_province_1": ("West Province (Area One)", {"nacli": 20, "mabosstiff": 20, "shroodle": 20, "toedscool": 20, "flittle": 20, "klawf": 20}, "toedscruel", 0.01, (22, 32)),
    "west_province_2": ("West Province (Area Two)", {"toedscool": 20, "toedscruel": 10, "capsakid": 20, "charcadet": 20, "bramblin": 20, "greavard": 10}, "glimmet", 0.01, (28, 38)),
    "casseroya_lake": ("Casseroya Lake", {"veluza": 15, "finizen": 20, "psyduck": 20, "wiglett": 20, "dondozo": 5, "tadbulb": 20}, "dondozo", 0.01, (30, 40)),
    "north_province_1": ("North Province (Area One)", {"greavard": 20, "cetoddle": 20, "bramblin": 20, "tinkatink": 20, "rellor": 20}, "cetitan", 0.01, (34, 42)),
    "north_province_2": ("North Province (Area Two)", {"cetoddle": 25, "cetitan": 10, "frosmoth": 15, "beartic": 15, "bombirdier": 15, "glimmet": 20}, "frigibax", 0.01, (38, 46)),
    "glaseado_mountain": ("Glaseado Mountain", {"cetitan": 20, "frosmoth": 20, "beartic": 20, "snom": 20, "baxcalibur": 5, "arctibax": 15}, "baxcalibur", 0.01, (42, 50)),
    "paldea_champion_road": ("Champion Road", {"altaria": 15, "kingambit": 10, "glimmora": 10, "gogoat": 15, "avalugg": 15, "hydreigon": 5, "noivern": 15, "flapple": 15}, "dragonite", 0.008, (46, 52)),
}
