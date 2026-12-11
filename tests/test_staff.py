import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
sys.path.insert(0, os.path.join(root, "tests"))
import fake_supabase as F
fake = F.install(F.GOOD); os.environ["SUPABASE_URL"] = "http://fake"; os.environ["SUPABASE_KEY"] = "k"
import index, staff, admin_system, community
from index import *
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))
def code(fn):
    try: fn(); return 200
    except HTTPException as e: return e.status_code
index.notify_telegram = lambda *a, **k: None
def reg(name):
    u = auth_register(RegisterRequest(username=name, password="secret123")); return u["user_id"], "Bearer " + u["token"]
for v in ("ADMIN_USER_IDS", "ADMIN_USERNAMES"): os.environ.pop(v, None)
admin_system._LEGACY_IDS.clear()
dev_id, dev = reg("Dev_Owner"); old_id, old = reg("Old_Admin"); help_id, helper = reg("Helper_One"); pl_id, player = reg("Plain_Player"); other_id, other = reg("Other_Pal")

# ── owners are the existing environment admins ──
os.environ["ADMIN_USER_IDS"] = f"{dev_id},{old_id}"
ok(staff.role({}, dev_id, "Dev_Owner") == "owner" and staff.role({}, old_id, "Old_Admin") == "owner", "accounts already named as admins are owners")
ok(staff.role({}, pl_id, "Plain_Player") is None, "a plain player has no role")
me = admin_me(dev); ok(me["role"] == "owner" and set(me["perms"]) == set(staff.PERMISSIONS), "an owner has every permission")
me = admin_me(player); ok(me["is_admin"] is False and me["role"] is None and me["perms"] == [], "a player is not staff")
ok(admin_me(None) == {"is_admin": False, "role": None, "perms": []}, "no login, no role")

# ── owner-only endpoints ──
ok(code(lambda: owner_staff(None)) == 401, "the staff list needs a login")
ok(code(lambda: owner_staff(player)) == 403, "a player can't open the staff list")
ok(code(lambda: owner_staff(old)) == 200, "every owner can open the staff list")
ok(owner_staff(dev)["admins"] == [] and "gifts" in owner_staff(dev)["permissions"], "an owner sees no staff yet, and the permission catalogue")
ok(code(lambda: owner_appoint(StaffRequest(username="helper_one", perms=["ideas"]), player)) == 403, "a player can't appoint")

# ── appointing ──
bad = lambda **k: code(lambda: owner_appoint(StaffRequest(**k), dev))
ok(bad(username="helper_one", perms=[]) == 400, "staff need at least one permission")
ok(bad(username="helper_one", perms=["root"]) == 400, "unknown permissions are refused")
ok(bad(username="nobody_here", perms=["ideas"]) in (400, 404), "an unknown account is refused")
ok(bad(username="dev_owner", perms=["ideas"]) == 400, "the owner can't be appointed")
ok(bad(username="old_admin", perms=["ideas"]) == 400, "another owner can't be appointed as staff")
r = owner_appoint(StaffRequest(username="helper_one", perms=["feedback", "ideas", "ideas"]), dev)
ok(r["admins"][0]["name"] == "Helper_One" and r["admins"][0]["perms"] == ["ideas", "feedback"] and r["admins"][0]["by"] == dev_id, "appointed staff are listed with their permissions, in catalogue order, no duplicates")
row = [x for x in fake.rows["site_content"] if x["key"] == "staff"]
ok(len(row) == 1 and str(help_id) in row[0]["value"]["admins"], "it is stored in the database")
ok("staff" not in get_info() and all(k in ("version", "guide", "changelog", "links") for k in get_info()), "the public info endpoint never serves it")

# ── what an appointed admin can and can't do ──
me = admin_me(helper); ok(me["role"] == "staff" and me["perms"] == ["ideas", "feedback"], "a staff member's role and permissions are reported")
ok(code(lambda: admin_ideas(helper)) == 200, "staff with 'ideas' can review ideas")
ok(code(lambda: admin_feedback(authorization=helper)) == 200, "…and read reports")
ok(code(lambda: admin_give(AdminGiveRequest(username="plain_player", coins=5), helper)) == 403, "…but can't give anything")
ok(code(lambda: admin_player(username="plain_player", authorization=helper)) == 403, "…or look up players")
ok(code(lambda: admin_set_asset(AssetRequest(key="route", url="https://example.com/a.png"), helper)) == 403, "…or change scene images")
ok(code(lambda: admin_put_info("links", InfoContentRequest(value={"repo": ""}), helper)) == 403, "…or edit the guide")
ok(code(lambda: admin_db_health(helper)) == 403 and code(lambda: metrics(helper)) == 403, "…or see server health")
ok(code(lambda: owner_staff(helper)) == 403, "…or open the staff list")
ok(code(lambda: owner_appoint(StaffRequest(username="other_pal", perms=["ideas"]), helper)) == 403, "staff can't appoint others")
ok(code(lambda: admin_ideas(player)) == 403 and code(lambda: admin_ideas(None)) == 401, "a player is refused, and no login is 401")

# ── changing permissions ──
r = owner_appoint(StaffRequest(user_id=help_id, perms=["gifts", "players"]), dev)
ok(len(r["admins"]) == 1 and r["admins"][0]["perms"] == ["players", "gifts"], "appointing again replaces the permissions")
ok(code(lambda: admin_ideas(helper)) == 403 and code(lambda: admin_feedback(authorization=helper)) == 403, "the old permissions are gone at once")
ok(code(lambda: admin_player(username="plain_player", authorization=helper)) == 200, "the new one works at once")
ok(code(lambda: admin_give(AdminGiveRequest(username="plain_player", coins=5), helper)) == 200, "…including gifts")
ok(get_or_create_player(pl_id).coins >= 5, "the gift reached the player")

# ── removing ──
ok(code(lambda: owner_revoke(other_id, dev)) == 404, "removing someone who isn't staff is 404")
ok(code(lambda: owner_revoke(help_id, player)) == 403, "a player can't remove staff")
r = owner_revoke(help_id, dev)
ok(r["admins"] == [], "an owner removes staff")
ok(admin_me(helper)["is_admin"] is False and code(lambda: admin_player(username="plain_player", authorization=helper)) == 403, "access ends immediately")
ok(code(lambda: owner_appoint(StaffRequest(username="helper_one", perms=["ideas"] * 1), dev)) == 200, "they can be appointed again")

# ── a limit ──
many = []
for i in range(staff.MAX_STAFF):
    uid = 9000 + i
    many.append(uid)
docs = {"admins": {str(u): {"name": f"x{u}", "perms": ["ideas"]} for u in many}}
try: staff.appoint(docs, 9999, "late", ["ideas"], dev_id); lim = False
except staff.StaffError: lim = True
ok(lim, "the number of staff is capped")
ok(staff.appoint(docs, 9000, "x9000", ["gifts"], dev_id)["admins"]["9000"]["perms"] == ["gifts"], "…but changing an existing one still works at the cap")

# ── persistence across a restart ──
index._staff_cache.invalidate()
fresh = community.CommunityStore("http://fake", "k")
ok(str(help_id) in fresh.staff_get()["admins"], "staff are read back from the database")
print("ALL STAFF TESTS PASSED")
