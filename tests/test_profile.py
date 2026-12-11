import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import random, index
from index import *
random.seed(2)
UID=91
index.choose_starter(index.StarterRequest(user_id=UID, region='kanto', species='charmander'))
ok=lambda c,m: print(("PASS " if c else "FAIL ")+m) or (c or sys.exit(1))
pr=trainer_profile(UID)
ok(pr["name"] and pr["best"]["species"]=="charmander" and pr["best"]["dex_id"]==4,"the best Pokémon is the highest level one")
ok(len(pr["badges"])==8 and not any(b["earned"] for b in pr["badges"]),"eight badge slots, none earned yet")
ok(pr["most_used"]==[] and pr["battles_won"]==0,"nothing tallied before the first win")
p=get_or_create_player(UID); import boss_battle
boss_battle.award_battle_xp(p,p.active_team[0],50); boss_battle.award_battle_xp(p,p.active_team[0],50); persist_player(p)
pr=trainer_profile(UID)
ok(pr["battles_won"]==2 and pr["most_used"][0]["species"]=="charmander" and pr["most_used"][0]["count"]==2,"each win is tallied against the species that won it")
p=get_or_create_player(UID); p.story.setdefault("defeated",[]).append("brock"); persist_player(p)
pr=trainer_profile(UID); ok(sum(b["earned"] for b in pr["badges"])==1 and pr["badges"][0]["earned"],"a defeated gym leader earns the first badge")
ok(pr["favorite_type"]=="fire" and pr["owned"]==1,"favourite type and collection size come from what you own")
print("ALL PROFILE TESTS PASSED")
