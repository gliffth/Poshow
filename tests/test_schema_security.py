import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sql = open(os.path.join(ROOT, "database", "schema.sql"), encoding="utf-8").read()
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))

tables = re.findall(r"^create table if not exists (\w+)", sql, re.M | re.I)
ok(len(tables) >= 14, f"the schema creates {len(tables)} tables")
for t in tables:
    ok(re.search(rf"alter table {t} enable row level security;", sql, re.I) is not None, f"row level security is on for {t}")
ok(not re.search(r"create policy", sql, re.I), "no policy opens any table to anon or authenticated")
revoked = re.search(r"revoke all on table ([^;]*) from anon, authenticated;", sql, re.I | re.S).group(1)
for t in tables:
    ok(re.search(rf"\b{t}\b", revoked) is not None, f"table privileges are taken from anon and authenticated for {t}")

funcs = set(re.findall(r"create or replace function public\.(\w+)\(", sql, re.I))
block = re.search(r"do \$acl\$(.*?)\$acl\$;", sql, re.S).group(1)
listed = set(re.findall(r"'(\w+)'", re.search(r"p\.proname in \((.*?)\)", block, re.S).group(1)))
ok(len(funcs) >= 9, f"the schema creates {len(funcs)} functions")
ok(funcs <= listed, "every function is in the access-control block" + ("" if funcs <= listed else f" (missing: {sorted(funcs - listed)})"))
ok("revoke execute on function %s from public, anon, authenticated" in block and "grant execute on function %s to service_role" in block,
   "the block revokes public, anon and authenticated and grants only service_role")
ok(sql.rstrip().endswith("$acl$;"), "the access-control block comes last, after every function exists")
print("ALL SCHEMA SECURITY TESTS PASSED")
