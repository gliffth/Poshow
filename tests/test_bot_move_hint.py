import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import types
os.environ["BOT_TOKEN"] = "x"
class Btn:
    def __init__(s, text, callback_data=None, **k): s.text = text; s.callback_data = callback_data
tg = types.ModuleType("telegram"); tg.Update = object; tg.InlineKeyboardButton = Btn; tg.InlineKeyboardMarkup = lambda rows: rows
class IMP:
    def __init__(s, media=None, caption=None): pass
tg.InputMediaPhoto = IMP
tge = types.ModuleType("telegram.ext")
class _Ctx: DEFAULT_TYPE = object
tge.Application = object; tge.CommandHandler = object; tge.CallbackQueryHandler = object; tge.ContextTypes = _Ctx
sys.modules["telegram"] = tg; sys.modules["telegram.ext"] = tge
import database
class FakeDB:
    url = "http://fake"; key = "k"
    def load_player(s, uid): return None
    def save_player(s, p): return True
database.db = FakeDB()
adm = types.ModuleType("admin_panel"); adm.admin = object(); sys.modules["admin_panel"] = adm
sys.path.insert(0, './telegram-bot')
import bot
from player_model import PlayerInstance
from pokemon_model import PokemonInstance
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))

p = PlayerInstance(1, "Hint_T")
mon = PokemonInstance("charmander", 20, 1); p.add_pokemon_to_team(mon)
ok(bot._pending_move_note(p) == "", "no waiting moves -> no extra line")
mon.moves = ["scratch", "growl", "ember", "smokescreen"]
mon.pending_moves = ["flame-burst"]
note = bot._pending_move_note(p)
ok("wants to learn FLAME BURST" in note and "Open the app" in note and note.startswith("\n"), "a waiting move is announced and the player is sent to the app")
other = PokemonInstance("pidgey", 20, 1); other.pending_moves = ["gust", "wing-attack", "quick-attack"]; p.pokemon_collection.append(other)
note = bot._pending_move_note(p)
ok("(+2 more)" in note and note.count("wants to learn") == 2, "several waiting moves are summarised, not listed in full")
ok(not hasattr(bot, "MoveUnlocker"), "the unused move-unlocker import is gone")
print("ALL BOT MOVE HINT TESTS PASSED")
