"""
How long finished records are kept. Open items (active matches, open listings, waiting queue entries, pending offers
that can still be answered) are never touched here; only records that are over and old enough.
"""

import logging
import time
from typing import Dict

logger = logging.getLogger(__name__)

DAY = 86400
# status -> how long after its last write a record is kept
PVP = {"finished": 30 * DAY, "abandoned": 30 * DAY, "declined": 7 * DAY, "pending": 2 * DAY, "queued": DAY}
TRADES = {"done": 30 * DAY, "declined": 14 * DAY, "cancelled": 14 * DAY, "expired": 14 * DAY}
MARKET = {"sold": 60 * DAY, "cancelled": 14 * DAY, "expired": 14 * DAY}
RUN_EVERY_S = 6 * 3600

_last_run = 0.0


def purge(stores: Dict[str, object], now: float = None) -> Dict[str, int]:
    """stores: {"pvp": store, "trades": store, "market": store}. Returns how many records were removed per store."""
    del now
    policy = {"pvp": PVP, "trades": TRADES, "market": MARKET}
    out: Dict[str, int] = {}
    for name, rules in policy.items():
        store = stores.get(name)
        if store is None:
            continue
        removed = 0
        for status, keep in rules.items():
            removed += store.purge([status], keep)
        out[name] = removed
    return out


def maybe_purge(stores: Dict[str, object]) -> None:
    """Run the cleanup at most every few hours per process, whenever something calls this. Never raises."""
    global _last_run
    if time.time() - _last_run < RUN_EVERY_S:
        return
    _last_run = time.time()
    try:
        counts = purge(stores)
        if any(counts.values()):
            logger.info(f"retention removed {counts}")
    except Exception as e:
        logger.warning(f"retention skipped: {e}")
