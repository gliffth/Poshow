"""
Who may do what in the admin tools.

  owner  the accounts already named as admins in the environment (ADMIN_USERNAMES, ADMIN_USER_IDS, and the bot's list).
         They can do everything, and they appoint staff.
  staff  accounts the owner appointed from the app, each with the permissions the owner ticked. Kept in the database,
         so no extra environment setting is needed.
  player everyone else.

All of it is decided on the server from the signed login token; the website only hides what you can't use.
"""

import os
import time
from typing import Dict, List, Optional, Set

import admin_system

PERMISSIONS: Dict[str, str] = {
    "content": "Edit the guide, updates and links",
    "ideas": "Review and sort community ideas",
    "feedback": "Read player reports",
    "metrics": "See server health and timings",
    "players": "Look up players",
    "gifts": "Give coins, items and Pokémon",
    "assets": "Change scene images",
}
MAX_STAFF = 25


class StaffError(ValueError):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.message, self.status = message, status


def is_owner(uid: Optional[int], name: Optional[str]) -> bool:
    return admin_system.is_admin(uid, name)


def _appointed(docs: Dict, uid: Optional[int]) -> Optional[Dict]:
    return (docs.get("admins") or {}).get(str(uid)) if uid is not None else None


def role(docs: Dict, uid: Optional[int], name: Optional[str]) -> Optional[str]:
    if is_owner(uid, name):
        return "owner"
    return "staff" if _appointed(docs, uid) else None


def permissions(docs: Dict, uid: Optional[int], name: Optional[str]) -> Set[str]:
    if is_owner(uid, name):
        return set(PERMISSIONS)
    entry = _appointed(docs, uid)
    return {p for p in (entry or {}).get("perms", []) if p in PERMISSIONS}


def clean_perms(perms) -> List[str]:
    if not isinstance(perms, list) or not perms:
        raise StaffError("Choose at least one permission.")
    bad = [p for p in perms if p not in PERMISSIONS]
    if bad:
        raise StaffError(f"Unknown permission: {bad[0]}.")
    return [p for p in PERMISSIONS if p in perms]


def appoint(docs: Dict, target_uid: int, target_name: str, perms, by_uid: int) -> Dict:
    """Returns the new staff document with `target_uid` appointed as staff (or their permissions replaced)."""
    perms = clean_perms(perms)
    if is_owner(target_uid, target_name):
        raise StaffError("That account is an owner; it already can do everything.")
    admins = dict(docs.get("admins") or {})
    if str(target_uid) not in admins and len(admins) >= MAX_STAFF:
        raise StaffError(f"At most {MAX_STAFF} staff.")
    admins[str(target_uid)] = {"name": target_name, "perms": perms, "by": by_uid, "ts": int(time.time())}
    return {"admins": admins}


def revoke(docs: Dict, target_uid: int) -> Dict:
    admins = dict(docs.get("admins") or {})
    if str(target_uid) not in admins:
        raise StaffError("That account isn't staff.", 404)
    del admins[str(target_uid)]
    return {"admins": admins}


def listing(docs: Dict) -> List[Dict]:
    out = [{"user_id": int(uid), "name": e.get("name"), "perms": e.get("perms", []), "by": e.get("by"), "ts": e.get("ts")}
           for uid, e in (docs.get("admins") or {}).items()]
    return sorted(out, key=lambda r: (r["name"] or "").lower())
