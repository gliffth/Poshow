import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import time
sys.path.insert(0, os.path.join(root, "tests"))
import fake_supabase as F
fake = F.install(F.GOOD)
import doc_store
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))
DAY = 86400
dbs = doc_store.DocStore("pvp_matches", "http://fake", "k")
now = int(time.time())
fake.rows["pvp_matches"] = [{"id": "o1", "user_a": 1, "user_b": 2, "status": "finished", "state": {}, "ts": now - 40 * DAY},
                            {"id": "n1", "user_a": 1, "user_b": 2, "status": "finished", "state": {}, "ts": now - DAY},
                            {"id": "a1", "user_a": 1, "user_b": 2, "status": "active", "state": {}, "ts": now - 90 * DAY}]
ok(dbs.purge(["finished"], 30 * DAY) == 1 and sorted(r["id"] for r in fake.rows["pvp_matches"]) == ["a1", "n1"], "against the database: only the old finished record goes")
print("ALL RETENTION DB TESTS PASSED")
