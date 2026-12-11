import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import json, random
import mega as MG
import species_data
from pokemon_model import PokemonInstance
from battle_system import BattleSystem, Move
ok=lambda c,m: print(("PASS " if c else "FAIL ")+m) or (c or sys.exit(1))
random.seed(5)

# ── the table is explicit and complete ──
ok(len(MG.FORMS)==97 and len(MG.STONES)==92,"97 Mega forms and 92 stones")
ok(all(set(s["forms"])<=set(MG.FORMS) for s in MG.STONES.values()),"every stone points at real forms")
used={f["stone"] for f in MG.FORMS.values() if f["stone"]}
ok(used==set(MG.STONES),"every stone is used by at least one form (bijection with the forms that have one)")
ok([n for n,f in MG.FORMS.items() if not f["stone"]]==["rayquaza-mega"],"only Rayquaza Mega has no stone")
ok(MG.FORMS["latias-mega"]["stone"]=="latiasite" and MG.FORMS["latios-mega"]["stone"]=="latiosite","Latias/Latios aren't mixed up")
ok(MG.FORMS["starmie-mega"]["stone"]=="starminite" and MG.FORMS["crabominable-mega"]["stone"]=="crabominite","Starmie and Crabominable are right")
ok(all(MG.STONES[f["stone"]]["default"] in MG.STONES[f["stone"]]["forms"] for f in MG.FORMS.values() if f["stone"]),"each shared stone has one playable form")
# data came from the dump unchanged
x=MG.FORMS["charizard-mega-x"]; ok(x["types"]==["fire","dragon"] and x["ability"]=="tough-claws" and x["stats"]==[78,130,111,130,85,100],"Charizard X: type, ability and stats from the data")
ok(MG.label("charizard-mega-x")=="Mega Charizard X" and MG.label("venusaur-mega")=="Mega Venusaur","labels")
bad=sorted(n for n,f in MG.FORMS.items() if f["problem"]); ok(len(bad)==9,"9 forms are held back, each with a reason: "+", ".join(bad))
ok(all(MG.FORMS[n]["problem"] for n in ("darkrai-mega","zeraora-mega","zygarde-mega")),"forms without ability data stay disabled")

# ── who can Mega Evolve ──
c=PokemonInstance("charizard",50,1)
ok(MG.form_for("charizard","charizardite-x",[])=="charizard-mega-x" and MG.form_for("charizard","charizardite-y",[])=="charizard-mega-y","the right stone gives the right form")
ok(MG.form_for("charizard","venusaurite",[]) is None and MG.form_for("charizard",None,[]) is None,"the wrong or no stone does nothing")
ok(MG.form_for("blastoise","charizardite-x",[]) is None,"a stone only works on its own species")
ok(MG.form_for("rayquaza",None,["dragon-ascent"])=="rayquaza-mega" and MG.form_for("rayquaza",None,["tackle"]) is None,"Rayquaza needs Dragon Ascent, not a stone")
c.held_item="charizardite-x"; ok(MG.check(c,False)[0]=="charizard-mega-x","check: allowed")
ok(MG.check(c,True)[0] is None and "already" in MG.check(c,True)[1],"check: only one Mega per battle")

# ── the battle changes, and nothing is saved ──
random.seed(2); a=PokemonInstance("gyarados",50,1); a.held_item="gyaradosite"; b=PokemonInstance("alakazam",50,2)
before=dict(a.actual_stats); hp=a.max_hp
bs=BattleSystem(a,b,smart=False)
ok(bs.p.types==["water","flying"],"before: Water/Flying")
bs.mega_evolve("player","gyarados-mega")
ok(bs.p.types==["water","dark"] and bs.p.ab=="mold_breaker","after: Water/Dark with Mold Breaker")
ok(bs.p.stats["atk"]>before["atk"] and bs.p.stats["def"]>before["def"] and bs.p.max_hp==hp,"attack and defense rise, HP does not change")
ok(bs.p.stats["spe"]==MG.base_stats(a,"gyarados-mega")["spe"],"stats use the Mega form's base stats with this Pokémon's own level, IVs, EVs and nature")
r=bs.execute_turn(Move.from_name("tackle"),Move.from_name("tackle"))
ok(r["log"][0].startswith("GYARADOS Mega Evolved into MEGA GYARADOS"),"the log opens with the transformation")
ok(a.actual_stats==before,"the Pokémon itself is untouched (it reverts when the battle ends)")
bs2=BattleSystem(a,b,smart=False); ok(bs2.p.types==["water","flying"] and bs2.p.mega is None,"a new battle starts as the normal form")
# types are used for damage: Dark is immune to Psychic, so Alakazam's Psychic does nothing to Mega Gyarados
ok(Move.from_name("psychic").get_type_effectiveness(bs.p.types)==0 and Move.from_name("psychic").get_type_effectiveness(bs2.p.types)>0,"the new typing changes damage (Psychic can't touch a Dark type)")

# ── in a PvP match ──
import pvp_system as P
from player_model import PlayerInstance
def trainer(uid, name, mons):
    pl=PlayerInstance(uid,name)
    for sp,lv,item in mons:
        m=PokemonInstance(sp,lv,uid); m.held_item=item; m.moves=["tackle","scratch"]; pl.add_pokemon_to_team(m)
    return pl
def start_match(A,B):
    st=P.new_store(); d=P.challenge(st,A,B.user_id,B.username); P.respond(st,d["id"],B,True); d=P.start(st,d["id"],A,B); return st,d["id"]
def raises(fn,label,contains):
    try: fn(); ok(False,label+" (no error)")
    except P.PvpError as e: ok(contains.lower() in str(e).lower(),f"{label}: {e}")
A=trainer(1,"Ash",[("gyarados",50,"gyaradosite"),("pidgeot",50,None),("alakazam",50,None)])
B=trainer(2,"Gary",[("alakazam",50,"alakazite"),("pidgeot",50,None),("gyarados",50,None)])
store,mid=start_match(A,B); players={"a":A,"b":B}
v=P.view(store.load(mid),1); ok(v["me"]["mega"]=={"used":False,"available":"Mega Gyarados"},"your view says Mega Gyarados is available")
P.submit(store,mid,1,{"type":"move","move":"tackle","mega":True},players)
P.submit(store,mid,2,{"type":"move","move":"tackle"},players)
d=store.load(mid); sides=d["state"]["sides"]
ok(sides["a"]["mega"]=={"i":0,"form":"gyarados-mega"} and not sides["b"].get("mega"),"only the side that chose it evolved")
ok(any("Mega Evolved into MEGA GYARADOS" in l for l in d["state"]["log"]),"the duel log shows the transformation")
v2=P.view(d,2); ok(v2["foe"]["team"][0]["mega"]=="Mega Gyarados" and v2["foe"]["team"][0]["dex_id"]==MG.FORMS["gyarados-mega"]["form_id"],"the opponent sees the Mega form and its sprite id")
ok(v2["me"]["mega"]["available"]=="Mega Alakazam","Gary can still Mega Evolve his own")
v1=P.view(d,1); ok(v1["me"]["mega"]=={"used":True,"available":None},"you've used yours")
raises(lambda: P.submit(store,mid,1,{"type":"move","move":"tackle","mega":True},players),"a second Mega in the same battle is refused","already")
P.submit(store,mid,1,{"type":"move","move":"tackle"},players); P.submit(store,mid,2,{"type":"move","move":"tackle","mega":True},players)
d=store.load(mid); ok(d["state"]["sides"]["b"]["mega"]["form"]=="alakazam-mega","the other trainer evolves a turn later")
ok(d["state"]["sides"]["a"]["team"][0]["species_name"]=="gyarados" and A.active_team[0].held_item=="gyaradosite","stored copies and your real Pokémon keep their normal form")
# no stone / no pokemon for it
C=trainer(3,"Misty",[("pidgeot",50,None),("gyarados",50,"gyaradosite")]); D=trainer(4,"Brock",[("alakazam",50,None)])
store2,mid2=start_match(C,D); pl2={"a":C,"b":D}
raises(lambda: P.submit(store2,mid2,3,{"type":"move","move":"tackle","mega":True},pl2),"no stone, no Mega","can't Mega Evolve")
ok(P.view(store2.load(mid2),3)["me"]["mega"]["available"] is None,"nothing offered when it isn't possible")

# ── held items and admin grants ──
import held_items as HI, admin_system as AD
ok(HI.is_held_item("gyaradosite") and HI.is_held_item("charizardite-x") and not HI.is_held_item("tatsugirinite"),"stones with a playable form are held items; others aren't")
pl=PlayerInstance(9,"Gift"); lead=PokemonInstance("gyarados",30,9); pl.add_pokemon_to_team(lead)
AD.give(pl,items={"gyaradosite":1,"life-orb":1}); ok(pl.inventory.get("gyaradosite")==1 and pl.inventory.get("life-orb")==1,"an admin grant keeps the hyphenated held-item names")
ok(HI.equip(pl,lead,"gyaradosite")["ok"] and lead.held_item=="gyaradosite" and MG.form_for("gyarados",lead.held_item,[])=="gyarados-mega","a granted stone can be held and enables the Mega")
print("ALL MEGA TESTS PASSED")
