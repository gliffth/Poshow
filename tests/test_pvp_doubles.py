import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
# Doubles: two Pokémon a side, targets, spread moves, replacements, timers, end-of-turn effects.
import random, time
import index
from index import *
import pvp_formats as F
import pvp_system as P
import pvp_doubles as D
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))
def code(fn):
    try: fn(); return 200
    except HTTPException as e: return e.status_code
    except P.PvpError: return 400
index.notify_telegram = lambda *a, **k: None
random.seed(21)
def user(name, mons):
    u = auth_register(RegisterRequest(username=name, password="secret123")); uid = u["user_id"]
    p = get_or_create_player(uid)
    for sp, lv in mons: p.add_pokemon_to_team(PokemonInstance(sp, lv, uid))
    persist_player(p); return uid
ua = user("Dbl_A", [("charmander", 30), ("pidgey", 30), ("rattata", 30), ("geodude", 30), ("zubat", 30), ("machop", 30)])
ub = user("Dbl_B", [("bulbasaur", 30), ("pikachu", 30), ("eevee", 30), ("abra", 30), ("gastly", 30), ("growlithe", 30)])
ida = [m.id for m in get_or_create_player(ua).active_team]; idb = [m.id for m in get_or_create_player(ub).active_team]
def clean():
    for uid in (ua, ub):
        for d in index._pvp.for_user(uid, ["active", "pending", "queued", "finished", "abandoned"]): index._pvp.delete(d["id"])
def new_match(pick_a=(0, 1, 2, 3), pick_b=(0, 1, 2, 3)):
    clean()
    pvp_queue_join(PvpQueueRequest(user_id=ua, format_id="doubles", ids=ida))
    m = pvp_queue_join(PvpQueueRequest(user_id=ub, format_id="doubles", ids=idb))["match"]
    mid = m["id"]
    pvp_action(PvpActionRequest(user_id=ua, match_id=mid, action={"type": "pick", "order": list(pick_a)}))
    pvp_action(PvpActionRequest(user_id=ub, match_id=mid, action={"type": "pick", "order": list(pick_b)}))
    return mid
def turn(mid, a, b, **kw):
    pvp_action(PvpActionRequest(user_id=ua, match_id=mid, action={"type": "turn", "slots": a}, **kw))
    return pvp_action(PvpActionRequest(user_id=ub, match_id=mid, action={"type": "turn", "slots": b}))
mv = lambda name, t=0: {"type": "move", "move": name, "target": t}
doc = lambda mid: index._pvp.load(mid)

# ── format ──
f = F.get("doubles")
ok(f.active == 2 and f.bring == 6 and f.pick == 4 and f.rated and f.queue, "Doubles: bring six, use four, two on the field, rated, queued")
pa = get_or_create_player(ua)
try: F.check_selection(pa, f, ida[:1]); one = False
except F.FormatError as e: one = "at least 2" in str(e)
ok(one, "a doubles team needs at least two Pokémon")

# ── match setup ──
mid = new_match()
v = pvp_state(ua)["active"]
ok(v["phase"] == "choose" and v["format"]["id"] == "doubles" and v["slots"] == [0, 1], "after team preview both sides have two Pokémon on the field")
ok(v["me"]["active"] == [0, 1] and v["foe"]["active"] == [0, 1] and len(v["me"]["team"]) == 4, "the view lists the active slots and the picked four")
ok(all(r["moves"] == [] for r in v["foe"]["team"]) and v["me"]["team"][0]["moves"], "the opponent's moves stay hidden")

# ── validation ──
act = lambda uid, action, **kw: pvp_action(PvpActionRequest(user_id=uid, match_id=mid, action=action, **kw))
names = lambda side, s: doc(mid)["state"]["sides"][side]["team"][doc(mid)["state"]["sides"][side]["active"][s]]["moves"]
m00, m01 = names("a", 0)[0], names("a", 1)[0]
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": mv(m00)}})) == 400, "one action for two Pokémon is refused")
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": mv(m00), "1": mv("splash-xyz")}})) == 400, "a move the Pokémon doesn't know is refused")
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": mv(m00, 5), "1": mv(m01)}})) == 400, "a bad target is refused")
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": {"type": "switch", "to": 1}, "1": mv(m01)}})) == 400, "switching to a Pokémon already on the field is refused")
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": {"type": "switch", "to": 2}, "1": {"type": "switch", "to": 2}}})) == 400, "two switches to the same Pokémon are refused")
ok(code(lambda: act(ua, {"type": "move", "move": m00})) == 400, "a singles-style action is refused")
ok(code(lambda: act(ua, {"type": "replace", "to": [2]})) == 400, "replacements only count in the replacement phase")

# ── a full turn, and a retry ──
turn0 = v["turn"]
t = lambda: doc(mid)["state"]["turn"]
act(ua, {"type": "turn", "slots": {"0": mv(m00, 0), "1": mv(m01, 1)}}, request_id="d1", turn=turn0)
ok(pvp_state(ua)["active"]["waiting"], "the choice is acknowledged and shows waiting")
ok(act(ua, {"type": "turn", "slots": {"0": mv(m00, 0), "1": mv(m01, 1)}}, request_id="d1", turn=turn0)["waiting"], "the same request twice is harmless")
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": mv(m00, 0), "1": mv(m01, 1)}}, request_id="d2", turn=turn0)) == 400, "a different second choice is refused")
res = act(ub, {"type": "turn", "slots": {"0": mv(names("b", 0)[0], 0), "1": mv(names("b", 1)[0], 1)}})
st = doc(mid)["state"]
ok(st["turn"] == turn0 + 1 and st["phase"] == "choose", "both chose -> the turn resolved and the next began")
used = [l for l in st["log"] if " used " in l]
ok(len(used) >= 3, "up to four attackers acted (%d moves in the log)" % len(used))
ok(res["me"]["active"] == [0, 1], "no one fainted, the field is unchanged")
ok(code(lambda: act(ua, {"type": "turn", "slots": {"0": mv(m00), "1": mv(m01)}}, request_id="d9", turn=turn0)) == 400, "a choice for a turn that already resolved is refused")

# ── spread moves ──
mid = new_match()
def setup(mid, quake=True):
    d = doc(mid); s = d["state"]
    a0 = s["sides"]["a"]["team"][0]
    a0["moves"] = ["earthquake", "tackle"]; a0["nickname"] = "Quaker"
    a0["bt"] = None
    for k in "ab":
        for m in s["sides"][k]["team"]: m["current_hp"] = m["max_hp"] = 999; m["status"] = None; m["held_item"] = None; m["ability"] = None
    for m in s["sides"]["b"]["team"]: m["types"] = ["normal"]; m["api_data"] = {**(m.get("api_data") or {}), "types": ["normal"]}; m["level"] = 100
    if not quake: s["sides"]["b"]["team"][1]["current_hp"] = 0
    index._pvp.save(d); return d
import battle_system as BS
def hit(quake_move, with_second_foe):
    setup(mid, with_second_foe)
    d = doc(mid); s = d["state"]
    s["sides"]["a"]["choice"] = {"type": "turn", "slots": {"0": mv(quake_move, 0), "1": mv("tackle", 0)}}
    s["sides"]["b"]["choice"] = {"type": "turn", "slots": {"0": mv("tackle", 0), "1": mv("tackle", 0)}}
    s["sides"]["a"]["team"][1]["moves"] = ["tackle"]
    random.seed(77)
    turn_obj = D._Turn(s)
    D._enter(turn_obj)
    before = [turn_obj.mon("b", i).current_hp for i in (0, 1)]
    D._move_step(turn_obj, "a", 0, s["sides"]["a"]["choice"]["slots"]["0"])
    after = [turn_obj.mon("b", i).current_hp for i in (0, 1)]
    pp = turn_obj.mon("a", 0).bt["pp"].get(quake_move)
    return before, after, pp
b2, a2, pp2 = hit("earthquake", True)
b1, a1, pp1 = hit("earthquake", False)
d_spread, d_single = b2[0] - a2[0], b1[0] - a1[0]
ok(a2[0] < b2[0] and a2[1] < b2[1], "a spread move hits both opponents")
ok(a1[1] == b1[1] or a1[1] == 0, "with one foe down only the standing one is hit")
ok(d_single > 0 and abs(d_spread - 0.75 * d_single) <= 2, "with two targets each takes 75%% of the single-target damage (%d vs %d)" % (d_spread, d_single))
ok(pp2 == pp1, "hitting two targets spends one use of the move, not two (PP %s vs %s)" % (pp2, pp1))

# ── redirect to the remaining foe ──
setup(mid, False)
d = doc(mid); s = d["state"]
s["sides"]["a"]["choice"] = {"type": "turn", "slots": {"0": mv("tackle", 1), "1": mv("tackle", 1)}}
s["sides"]["b"]["choice"] = {"type": "turn", "slots": {"0": mv("tackle", 0), "1": mv("tackle", 0)}}
for m in s["sides"]["a"]["team"]: m["moves"] = ["tackle"]
hp0 = s["sides"]["b"]["team"][0]["current_hp"]
s["log"] = []
log = D.resolve_turn(s)
ok(s["sides"]["b"]["team"][0]["current_hp"] < hp0, "a move aimed at a fainted slot goes to the opponent still standing")

# ── faint, replacement phase, victory ──
mid = new_match()
d = doc(mid); s = d["state"]
for m in s["sides"]["b"]["team"][:2]: m["current_hp"] = 1
for k in "ab":
    for m in s["sides"][k]["team"]: m["moves"] = ["tackle"]; m["ability"] = None; m["held_item"] = None; m["bt"] = None
index._pvp.save(d)
turn(mid, {"0": mv("tackle", 0), "1": mv("tackle", 1)}, {"0": mv(names("b", 0)[0], 0), "1": mv(names("b", 1)[0], 1)})
v = pvp_state(ub)["active"]
ok(v["phase"] == "switch" and v["needs_switch"] and v["replace"] == 2, "both of a side's Pokémon fainted -> that side must send in two")
va = pvp_state(ua)["active"]
ok(va["phase"] == "switch" and not va["needs_switch"], "the other side just waits")
ok(code(lambda: act(ub, {"type": "replace", "to": [2]})) == 400, "the wrong number of replacements is refused")
ok(code(lambda: act(ub, {"type": "replace", "to": [0, 2]})) == 400, "a fainted Pokémon can't be sent in")
ok(code(lambda: act(ub, {"type": "turn", "slots": {}})) == 400, "moves aren't accepted in the replacement phase")
act(ub, {"type": "replace", "to": [2, 3]})
v = pvp_state(ub)["active"]
ok(v["phase"] == "choose" and v["me"]["active"] == [2, 3], "replacements fill the empty slots and play resumes")
d = doc(mid); s = d["state"]
for m in s["sides"]["b"]["team"]: m["current_hp"] = 1
for m in s["sides"]["b"]["team"][:2]: m["current_hp"] = 0
for m in s["sides"]["b"]["team"][2:]: m["current_hp"] = 1
index._pvp.save(d)
before_elo = P.rating_of(get_or_create_player(ua), "doubles")["elo"]
turn(mid, {"0": mv("tackle", 0), "1": mv("tackle", 1)}, {"0": mv(names("b", 0)[0], 0), "1": mv(names("b", 1)[0], 1)})
fin = pvp_state(ua)["active"]
ok(fin["status"] == "finished" and fin["winner"] == "a", "the last two fainted -> the other side wins")
ok(P.rating_of(get_or_create_player(ua), "doubles")["elo"] > before_elo, "a rated Doubles win moves the Doubles rating")

# ── a draw ──
mid = new_match()
d = doc(mid)
for k in "ab":
    for m in d["state"]["sides"][k]["team"]: m["current_hp"] = 0
D.after_turn(d, P._finish, {})
ok(d["status"] == "abandoned" and "draw" in d["state"]["log"][-1], "both teams down at once is a draw with no rating change")

# ── switching during a turn ──
mid = new_match()
d = doc(mid); s = d["state"]
benched_name = s["sides"]["a"]["team"][2]["nickname"].upper()
index._pvp.save(d)
turn(mid, {"0": {"type": "switch", "to": 2}, "1": mv(names("a", 1)[0], 0)}, {"0": mv(names("b", 0)[0], 0), "1": mv(names("b", 1)[0], 1)})
s = doc(mid)["state"]
ok(s["sides"]["a"]["active"] == [2, 1] and any("sent out " + benched_name in l for l in s["log"]), "a switch replaces the slot and is logged")

# ── end of turn: status and weather hit all four, the clock moves once ──
mid = new_match()
d = doc(mid); s = d["state"]
for k in "ab":
    for m in s["sides"][k]["team"]:
        m["status"] = "brn"; m["current_hp"] = m["max_hp"] = 160; m["ability"] = None; m["held_item"] = None; m["types"] = ["normal"]
        m["api_data"] = {**(m.get("api_data") or {}), "types": ["normal"]}
        m["moves"] = ["growl"]
s["weather"] = ["sand", 5]
index._pvp.save(d)
g = lambda name: mv("growl", 0)
turn(mid, {"0": g(0), "1": g(1)}, {"0": g(0), "1": g(1)})
s = doc(mid)["state"]
hp = [s["sides"][k]["team"][i]["current_hp"] for k in "ab" for i in (0, 1)]
ok(all(h < 160 for h in hp), "burn and sandstorm hurt all four Pokémon on the field (%s)" % hp)
ok(s["weather"] and s["weather"][1] == 4, "the weather clock moved once, not four times")

# ── timers ──
mid = new_match()
act(ua, {"type": "turn", "slots": {"0": mv(names("a", 0)[0], 0), "1": mv(names("a", 1)[0], 1)}})
ok(D.owing(doc(mid)["state"]) == ["b"], "the match is waiting for the side that hasn't chosen")
d = doc(mid); d["state"]["last_move_at"] -= 10_000; index._pvp.save(d)
r = pvp_state(ua)["active"]
ok(r["status"] == "finished" and r["winner"] == "a", "a silent Doubles player loses once the timer runs out")
mid = new_match()
d = doc(mid); d["state"]["last_move_at"] -= 10_000; index._pvp.save(d)
ok(pvp_state(ua)["active"]["status"] == "abandoned", "both silent -> abandoned")
print("ALL DOUBLES TESTS PASSED")
