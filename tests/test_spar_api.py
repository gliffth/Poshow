import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import random, index
from index import *
random.seed(9)
UID=77
index.choose_starter(index.StarterRequest(user_id=UID, region='kanto', species='charmander'))
ok=lambda c,m: print(("PASS " if c else "FAIL ")+m) or (c or sys.exit(1))
def http_err(fn):
    try: fn(); return None
    except HTTPException as e: return e
    except Exception as e: return e

s=spar_state(UID); ok(s["name"]=="Battle AI" and s["mastery"]==1 and s["title"]=="Rookie" and s["games"]==0,"a fresh Battle AI is a Rookie")
ok(s["can_rename"] is False,"a player can't rename it")
ok(http_err(lambda: spar_rename(SparRenameRequest(name="Nova"),None)).status_code in (401,403),"renaming needs the owner")
ids=[m.id for m in get_or_create_player(UID).active_team]
v=spar_start(SparStartRequest(user_id=UID,mode="own",ids=ids))
mid=v["id"]; ok(v["status"]=="active" and v["foe"]["name"]=="Battle AI","sparring starts an active match against the AI")
st=pvp_state(UID); ok(st["active"] and st["active"]["id"]==mid,"the arena finds it through the normal PvP state")
n=0
while v["status"]=="active" and n<200:
    n+=1
    if v["phase"]=="switch":
        alive=[i for i,m in enumerate(v["me"]["team"]) if m["hp"]>0]
        a={"type":"switch","to":alive[0]}
    else:
        a={"type":"move","move":v["me"]["team"][v["me"]["active"]]["moves"][0]["id"]}
    v=pvp_action(PvpActionRequest(user_id=UID,match_id=mid,action=a,turn=v["turn"]))
ok(v["status"]=="finished","the match finishes through the normal action endpoint")
s=spar_state(UID); ok(s["games"]==1 and s["mastery"]>=1,"the AI learned from that battle")
ok(get_or_create_player(UID).wins==0,"the player's record is untouched")
c=spar_start(SparStartRequest(user_id=UID,mode="custom",species=["bulbasaur","squirtle"],level=30,gens=[1]))
ok(c["status"]=="active" and len(c["me"]["team"])==2,"a custom fight starts")
e=http_err(lambda: spar_start(SparStartRequest(user_id=UID,mode="custom",species=["pikachu"],level=30)))
ok(e is not None,"a second fight while one is running is refused")
print("ALL SPAR API TESTS PASSED")
