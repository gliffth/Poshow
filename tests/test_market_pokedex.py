import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
sys.path.insert(0, os.path.join(root, "tests"))
import fake_supabase as F
fake = F.install(F.GOOD)
os.environ["SUPABASE_URL"] = "http://fake"; os.environ["SUPABASE_KEY"] = "k"
import index, market_system
from index import *
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))
def mk(name, sp):
    r = auth_register(RegisterRequest(username=name, password="secret123")); u = r["user_id"]
    choose_starter(StarterRequest(user_id=u, region="kanto", species=sp)); return u
def row(u): return next(r for r in fake.rows["players"] if r["user_id"] == u)

seller, buyer = mk("Dex_Seller", "charmander"), mk("Dex_Buyer", "squirtle")
ps = get_or_create_player(seller)
ps.add_pokemon_to_team(PokemonInstance("eevee", 12, seller)); persist_player(ps)
eevee = next(m for m in get_or_create_player(seller).active_team if m.species_name == "eevee")
pb = get_or_create_player(buyer); pb.coins = 2000; persist_player(pb)
ok("eevee" not in (row(buyer)["story"] or {}).get("caught", []), "the buyer has never owned an Eevee")
lst = market_list(MarketListRequest(user_id=seller, pokemon_id=eevee.id, price=300))
bought = market_buy(MarketBuyRequest(user_id=buyer, listing_id=lst["listing"]["listing_id"]))
ok(bought["ok"], "the purchase goes through")
ok("eevee" in row(buyer)["story"]["caught"], "the saved record of the buyer lists Eevee as caught")
dex = (get_or_create_player(buyer).pokemon_collection + get_or_create_player(buyer).active_team)
eid = next(m for m in dex if m.species_name == "eevee").api_data["id"]
ok(eid in (row(buyer).get("pokedex_seen") or []), "…and as seen in the Pokédex (saved in the database row, not just in memory)")

# a purchase that doesn't save leaves the Pokédex as it was
s2, b2 = mk("Dex_Seller2", "bulbasaur"), mk("Dex_Buyer2", "charmander")
p2 = get_or_create_player(s2); p2.add_pokemon_to_team(PokemonInstance("abra", 9, s2)); persist_player(p2)
abra = next(m for m in get_or_create_player(s2).active_team if m.species_name == "abra")
q = get_or_create_player(b2); q.coins = 900; persist_player(q)
lst2 = market_list(MarketListRequest(user_id=s2, pokemon_id=abra.id, price=200))
store, buyer_obj, seller_obj = index._market, get_or_create_player(b2), get_or_create_player(s2)
def failing_commit(players, doc): raise market_system.ListingNotActive("taken")
try: market_system.buy(store, buyer_obj, lst2["listing"]["listing_id"], seller_obj, failing_commit)
except market_system.MarketError: pass
ok("abra" not in buyer_obj.story.get("caught", []), "a failed purchase doesn't leave the species marked as caught")
ok(abra.api_data["id"] not in buyer_obj.pokedex_seen, "…or in the Pokédex")
print("ALL MARKET POKEDEX TESTS PASSED")
