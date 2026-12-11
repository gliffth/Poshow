import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import random
import pvp_system as P
import sparring as S
import battle_ai
from player_model import PlayerInstance
from pokemon_model import PokemonInstance
ok=lambda c,m: print(("PASS " if c else "FAIL ")+m) or (c or sys.exit(1))
def raises(fn,label,contains=None):
    try: fn(); ok(False,label+" (no error)")
    except S.SparError as e: ok(contains is None or contains.lower() in str(e).lower(),f"{label}: {e}")
random.seed(7)
def human(uid=11,mons=(("charmander",12),("pidgey",10),("rattata",8))):
    p=PlayerInstance(uid,"Ash")
    for sp,lv in mons: p.add_pokemon_to_team(PokemonInstance(sp,lv,uid))
    return p

# profile and strength
pr=S.load(None); ok(pr["name"]==S.DEFAULT_NAME and S.mastery(pr)==1 and S.title(1)=="Rookie","a new AI is a Rookie called "+S.DEFAULT_NAME)
ok(S.clean_name("  Nova  Prime ")=="Nova Prime","names are tidied")
raises(lambda: S.clean_name(""),"empty name refused","name must be")
raises(lambda: S.clean_name("x"*21),"long name refused","name must be")
raises(lambda: S.clean_name("<script>"),"odd characters refused","name must be")
pr["xp"]=9801; ok(S.mastery(pr)==100 and S.title(100)=="Master","enough experience makes a Master")
ok(S.effective_skill(pr,10)<S.effective_skill(pr,40)<S.effective_skill(pr,60)==100 or S.effective_skill(pr,60)>=95,"a master holds back against a weak team and ramps up with its levels")
ok(S.effective_skill(pr,10)==21,"vs a Lv.10 team the master plays at 21")
rk=S.load(None); ok(S.effective_skill(rk,90)==1,"a rookie never plays above its own mastery")
before=pr["xp"]; S.record(pr,True,30); w=pr["xp"]-before; before=pr["xp"]; S.record(pr,False,30); l=pr["xp"]-before
ok(l>w and pr["games"]==2 and pr["wins"]==1 and pr["losses"]==1,"it learns more from a loss than a win")
before=pr["xp"]; S.record(pr,True,30,vs_staff=True); ok(pr["xp"]-before==2*w,"a battle against staff counts double")
# skill changes how it plays
random.seed(1); ok(battle_ai.blunder_chance(100)<0.01 and battle_ai.blunder_chance(10)>0.2,"low skill blunders often, high skill almost never")
ok(battle_ai.skill_noise(100)<battle_ai.skill_noise(50)<battle_ai.skill_noise(1),"noise falls as skill rises")

# own team
store=P.new_store(); h=human(); pr=S.load(None)
raises(lambda: S.start(store,h,{"mode":"nope"},pr,P._build),"unknown mode refused","choose a mode")
raises(lambda: S.start(store,h,{"mode":"own","ids":[]},pr,P._build),"needs at least one Pokémon","between one and six")
raises(lambda: S.start(store,h,{"mode":"own","ids":["nope"]},pr,P._build),"ids must be yours")
ids=[m.id for m in h.active_team]
doc=S.start(store,h,{"mode":"own","ids":ids},pr,P._build)
st=doc["state"]; ok(doc["status"]=="active" and doc["b"]==S.AI_UID and st["ai"]["mode"]=="own","an own-team match is active with the AI in seat b")
ok(len(st["sides"]["a"]["team"])==3 and len(st["sides"]["b"]["team"])==3,"the AI brings as many as you do")
ok(all(abs(b["level"]-a["level"])<=2 for a,b in zip(st["sides"]["a"]["team"],st["sides"]["b"]["team"])),"its team is at your levels")
raises(lambda: S.start(store,h,{"mode":"own","ids":ids},pr,P._build),"one duel at a time","finish your current duel")
ok(P.settles_players(doc) is False,"a sparring match never touches ratings")
def play(doc,uid,players,cap=300):
    n=0
    while doc["status"]=="active" and n<cap:
        n+=1; st=doc["state"]; me=st["sides"]["a"]; act=me["team"][me["active"]]
        if st["phase"]=="switch":
            alive=[i for i,m in enumerate(me["team"]) if m["current_hp"]>0]
            if act["current_hp"]<=0: doc=P.submit(store,doc["id"],uid,{"type":"switch","to":alive[0]},players)
            else: raise AssertionError("human is waiting on an AI that never answered")
        else:
            doc=P.submit(store,doc["id"],uid,{"type":"move","move":act["moves"][0]},players)
    return doc,n
ai=S.AI_UID; players={"a":h}
doc,n=play(doc,h.user_id,players)
ok(doc["status"]=="finished" and doc["state"]["winner"] in ("a","b"),f"the match plays to the end without stalling ({n} actions)")
ok(h.elo==PlayerInstance(1,"x").elo and h.wins==0,"no rating or record change for the player")

# custom fight, gen 1 pool, fixed level
random.seed(3); store=P.new_store(); h=human(12)
doc=S.start(store,h,{"mode":"custom","species":["pikachu","charizard"],"level":50,"gens":[1]},pr,P._build)
st=doc["state"]
ok([m["species_name"] for m in st["sides"]["a"]["team"]]==["pikachu","charizard"],"you fight with exactly the species you chose")
import species_data
ok(all(species_data.SPECIES[m["species_name"]]["id"]<=151 for m in st["sides"]["b"]["team"]),"the AI picks only from Generation 1")
ok(all(m["level"]>=50 for m in st["sides"]["a"]["team"]+st["sides"]["b"]["team"]),"both teams are at the chosen level")
ok(h.active_team[0].species_name=="charmander","your own team was not touched by a custom fight")
store=P.new_store()
raises(lambda: S.start(store,h,{"mode":"custom","species":["pikachu"],"level":4},pr,P._build),"level too low refused","level must be")
raises(lambda: S.start(store,h,{"mode":"custom","species":["notamon"],"level":50},pr,P._build),"unknown species refused","unknown")
raises(lambda: S.start(store,h,{"mode":"custom","species":["pikachu","pikachu"],"level":50},pr,P._build),"no duplicates","once")
# the AI doesn't pick a legendary for a Lv.10 fight
random.seed(4); pool=S.candidates(None,None)
team=S.pick_ai_species(pool,[["fire"]],6,10,60,random.Random(4))
ok(all(sum(species_data.SPECIES[t]["s"])<=360 for t in team),"at low levels it only brings Pokémon that fit the level")
print("ALL SPARRING TESTS PASSED")
