import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
import time
import retention, doc_store
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))
DAY = 86400
def store(rows):
    st = doc_store.DocStore("pvp_matches")
    for i, (status, age) in enumerate(rows):
        st.save({"id": f"d{i}", "a": 1, "b": 2, "status": status, "state": {}})
        st._mem[f"d{i}"]["ts"] = int(time.time()) - age
    return st
pv = store([("finished", 40 * DAY), ("finished", 5 * DAY), ("active", 90 * DAY), ("queued", 3 * DAY), ("queued", 60), ("pending", 5 * DAY), ("pending", 3600), ("abandoned", 31 * DAY), ("declined", 8 * DAY)])
tr = doc_store.DocStore("trades"); mk = doc_store.DocStore("market_listings")
for st_, rows in ((tr, [("done", 40 * DAY), ("pending", 90 * DAY), ("declined", 20 * DAY)]), (mk, [("sold", 70 * DAY), ("active", 99 * DAY), ("expired", 15 * DAY), ("sold", DAY)])):
    for i, (status, age) in enumerate(rows):
        st_.save({"id": f"x{i}", "a": 1, "b": 2, "status": status, "state": {}}); st_._mem[f"x{i}"]["ts"] = int(time.time()) - age
out = retention.purge({"pvp": pv, "trades": tr, "market": mk})
left = {i: d["status"] for i, d in pv._mem.items()}
ok(out == {"pvp": 5, "trades": 2, "market": 2}, f"old finished records are removed ({out})")
ok(set(left.values()) == {"finished", "active", "queued", "pending"} and len(left) == 4, "recent ones are kept")
ok("d2" in left, "an active match is never removed, however old")
ok("d1" in left and "d4" in left and "d6" in left, "a recent finished match, a fresh queue entry and a fresh invitation stay")
ok(any(d["status"] == "pending" for d in tr._mem.values()) and any(d["status"] == "active" for d in mk._mem.values()), "an unanswered trade and an open listing are never removed")
ok(retention.purge({"pvp": pv, "trades": tr, "market": mk}) == {"pvp": 0, "trades": 0, "market": 0}, "a second run finds nothing more")
retention._last_run = 0.0
pv2 = store([("finished", 99 * DAY)]); retention.maybe_purge({"pvp": pv2}); ok(len(pv2._mem) == 0, "the opportunistic cleanup runs")
pv3 = store([("finished", 99 * DAY)]); retention.maybe_purge({"pvp": pv3}); ok(len(pv3._mem) == 1, "…but only once every few hours")
retention._last_run = 0.0
class Broken:
    def purge(self, *a): raise RuntimeError("down")
retention.maybe_purge({"pvp": Broken()}); ok(True, "a failing cleanup never raises")

print("ALL RETENTION TESTS PASSED")
