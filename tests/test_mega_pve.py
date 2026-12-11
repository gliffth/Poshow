import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import random, index
from index import *
ok=lambda c,m: print(("PASS " if c else "FAIL ")+m) or (c or sys.exit(1))
random.seed(4)
UID=501
index.choose_starter(index.StarterRequest(user_id=UID, region='kanto', species='charmander'))
p=get_or_create_player(UID)
lead=PokemonInstance("gyarados",60,UID); lead.held_item="gyaradosite"; lead.moves=["tackle","scratch"]
p.active_team=[lead]+p.active_team[:1]; persist_player(p)
wild=PokemonInstance("chansey",100,0); wild.moves=["tackle","scratch"]; wild.bt={"loc":{}, "turn":0}
bid="b-mega-1"; index._sessions.save(bid, UID, lead.to_dict(), wild.to_dict())
def move(mega=False, rid=None):
    return battle_move(MoveRequest(battle_id=bid, move_name="tackle", mega=mega, request_id=rid))
r=move(mega=False,rid="r1")
ok(r["player_pokemon"].get("mega_ready")=="Mega Gyarados" and "mega" not in r["player_pokemon"],"the battle offers Mega Gyarados before it happens")
r=move(mega=True,rid="r2")
pm=r["player_pokemon"]
ok(pm["mega"]=="Mega Gyarados" and pm["types"]==["water","dark"] and pm["pokedex_id"]==MG.FORMS["gyarados-mega"]["form_id"],"the turn Mega Evolves and reports the Mega form, types and sprite id")
ok(r["log"][0].startswith("GYARADOS Mega Evolved into MEGA GYARADOS"),"the log shows it first")
ok("mega_ready" not in pm,"nothing more is offered after the Mega")
r=move(mega=False,rid="r3")
ok(r["player_pokemon"].get("mega")=="Mega Gyarados" and r["player_pokemon"]["types"]==["water","dark"],"it stays Mega on the next turn")
try: move(mega=True,rid="r4"); ok(False,"a second Mega refused")
except HTTPException as e: ok(e.status_code==400 and "already" in str(e.detail).lower(),"a second Mega in one battle is refused: "+str(e.detail))
ok(get_or_create_player(UID).active_team[0].held_item=="gyaradosite","the stone stays on the Pokémon")
# a Pokémon without the stone
wild2=PokemonInstance("alakazam",40,0); wild2.moves=["tackle"]; wild2.bt={"loc":{},"turn":0}
other=PokemonInstance("pidgeot",40,UID); other.moves=["tackle"]
index._sessions.save("b-mega-2",UID,other.to_dict(),wild2.to_dict())
try: battle_move(MoveRequest(battle_id="b-mega-2",move_name="tackle",mega=True)); ok(False,"no stone refused")
except HTTPException as e: ok(e.status_code==400 and "can't mega evolve" in str(e.detail).lower(),"no stone, no Mega: "+str(e.detail))
st=mega_stones()["stones"]; ok(len(st)==87 and st["gyaradosite"]=={"name":"Gyaradosite","species":"gyarados","form":"Mega Gyarados"},"the stone list the app uses: 87 playable stones")
print("ALL MEGA PVE TESTS PASSED")
