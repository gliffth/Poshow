import os, sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'harness.py')).read())
# Team battles: the harness follows the game's rules (a switch costs the turn, a faint is replaced for free), is
# reproducible, and the team policy starts out playing exactly like the rule-based AI.
sys.path.insert(0, os.path.join(root, "tools"))
import json, random
import team_battle as TB
import train_team_ai as TT
import learned_ai as LA
from battle_system import BattleSystem, Combatant
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))

TEAMS = TB.TRAIN_TEAMS + TB.HOLDOUT_TEAMS

# ── reproducible ──
a = [TB.play_team(t, s) for t in TEAMS for s in range(12)]
b = [TB.play_team(t, s) for t in TEAMS for s in range(12)]
ok(a == b, "the same seeds give the same battles")
ok(True in a and False in a, "the baseline wins some team battles and loses others")

# ── the engine rules ──
class Probe:
    """Switches once on the first turn, then fights; records what the engine did to each Pokémon."""
    def __init__(self, switch_first=True):
        self.log, self.switch_first, self.n = [], switch_first, 0
    def choose_action(self, bs, usable, mover, target, bench):
        assert all(m.current_hp > 0 for m in bench) and all(m is not mover.mon for m in bench), "the bench holds only other, standing Pokémon"
        self.n += 1
        self.log.append(("act", mover.mon.species_name, mover.hp, mover.max_hp, target.hp, target.max_hp))
        if self.n == 1 and self.switch_first and bench:
            return "switch", bench[0]
        return "move", max(usable, key=lambda m: m.power)
    def pick_forced(self, bs, bench, target):
        self.log.append(("forced", bench[0].species_name, bench[0].current_hp, bench[0].max_hp))
        return bench[0]

free_hit = full_opp = 0
for t in TB.TRAIN_TEAMS:
    for s in range(15):
        p = Probe()
        TB.play_team(t, s, p)
        first, second = p.log[0], p.log[1]
        if second[0] != "act":
            continue
        ok(second[1] != first[1], "after a voluntary switch the new Pokémon is on the field")
        full_opp += second[4] == second[5] and second[4] == first[4]       # the switch used the turn: we dealt no damage
        free_hit += second[2] < second[3]                                  # and the opponent's free hit landed
ok(full_opp > 0 and free_hit > 0, "a switch costs the turn: the opponent hits the newcomer and takes no damage")

forced_checked = 0
for t in TEAMS:
    for s in range(20):
        p = Probe(switch_first=False)
        TB.play_team(t, s, p)
        for i, e in enumerate(p.log[:-1]):
            if e[0] == "forced" and p.log[i + 1][0] == "act":
                ok(p.log[i + 1][2] == e[2], "a replacement after a faint arrives untouched (no free hit)")
                forced_checked += 1
ok(forced_checked > 0, "forced replacements were exercised")

# ── information the switch scorer may use ──
random.seed(3)
mine = [TB._mon(s, l) for s, l in TB.TRAIN_TEAMS[0][0]]
theirs = [TB._mon(s, l) for s, l in TB.TRAIN_TEAMS[0][1]]
bs = BattleSystem(mine[0], theirs[0], smart=True)
cand = Combatant(mine[1], mine[1].current_hp)
before = LA.switch_features(bs, cand, bs.o, bs.p)
bs.o.attack, bs.o.defense, bs.o.speed = 999, 1, 999
bs.o.real.moves = ["hyper-beam"]
bs.o.real.iv = {k: 31 for k in bs.o.real.iv}
ok(LA.switch_features(bs, cand, bs.o, bs.p) == before, "switch features ignore the opponent's hidden stats, IVs and moveset")
ok(len(before) == len(LA.SWITCH_FEATURES), "one value per named switch feature")
forced = LA.switch_features(bs, cand, bs.o, None)
ok(forced[4] == 0.0 and forced[5] == 0.0, "a forced switch has no current Pokémon to compare against")

# ── the team policy ──
zero = TT.make_policy(TT.initial_theta(), "linear")
ok(all(w == 0.0 for w in zero.move_policy.weights), "the starting move correction is zero")
same = [TB.play_team(t, s, zero) for t in TEAMS for s in range(12)]
ok(same == a, "zero weights play exactly like the rule-based AI")
ok(TT.switch_rate(zero, TB.TRAIN_TEAMS, range(10)) == 0.0, "and never switch voluntarily at the start")

eager = LA.TeamPolicy(LA.LinearPolicy([0.0] * len(LA.FEATURES)), [0, 0, 0, 0, 0, 0, 5.0])
ok(TT.switch_rate(eager, TB.TRAIN_TEAMS, range(5)) > 0, "a policy that scores switching highly does switch")

text = eager.to_json()
back = LA.TeamPolicy.from_json(text)
ok(back.switch_weights == eager.switch_weights and back.move_policy.weights == eager.move_policy.weights, "a team policy survives a save and load")
bad = json.loads(text); bad["switch_features"] = bad["switch_features"][:-1]
try:
    LA.TeamPolicy.from_json(json.dumps(bad)); refused = False
except ValueError:
    refused = True
ok(refused, "weights trained on a different switch feature list are refused")
bad = json.loads(text); bad["residual_scale"] = 1.0
try:
    LA.TeamPolicy.from_json(json.dumps(bad)); refused = False
except ValueError:
    refused = True
ok(refused, "weights trained with a different score scale are refused")
try:
    LA.TeamPolicy(LA.LinearPolicy([0.0] * len(LA.FEATURES)), [0.0]); refused = False
except ValueError:
    refused = True
ok(refused, "a wrong number of switch weights is refused")

# ── the gate's statistics ──
mean, lo, hi, n = TT.paired_diff(zero, TB.HOLDOUT_TEAMS, range(10))
ok(mean == 0.0 and lo == 0.0 and hi == 0.0 and n == 40, "an identical policy has a zero difference, so it cannot pass the gate")

# ── trainers that swap ──
import battle_ai
random.seed(4)
sq, ch, bu = TB._mon("squirtle", 30), TB._mon("charmander", 30), TB._mon("pikachu", 30)
bsw = BattleSystem(sq, ch, smart=True)                       # we play the squirtle; the trainer holds the charmander
pick = battle_ai.choose_switch(bsw, bsw.o, bsw.p, [bu])
ok(pick is bu, "a trainer swaps a badly matched Pokémon for one that handles the foe (charmander -> pikachu against squirtle)")
ok(battle_ai.choose_switch(bsw, bsw.o, bsw.p, [bu], done=battle_ai.SWITCH_LIMIT) is None, "…but never more than the limit")
ok(battle_ai.choose_switch(bsw, bsw.o, bsw.p, [bu], just_switched=True) is None, "…never twice in a row")
ok(battle_ai.choose_switch(bsw, bsw.o, bsw.p, []) is None, "…and not with an empty bench")
good = BattleSystem(TB._mon("pikachu", 30), TB._mon("squirtle", 30), smart=True)
ok(battle_ai.choose_switch(good, good.o, good.p, [ch]) is None, "a trainer keeps a Pokémon that is winning the matchup")
st = {}
r1 = [TB.play_team(t, s, None, True, st) for t in TB.TRAIN_TEAMS for s in range(15)]
r2 = [TB.play_team(t, s, None, True) for t in TB.TRAIN_TEAMS for s in range(15)]
ok(r1 == r2, "battles against switching trainers are reproducible")
ok(st.get("opp_switches", 0) > 0, "trainers do switch in team battles (%d switches in 60 battles)" % st.get("opp_switches", 0))
no = [TB.play_team(t, s) for t in TB.TRAIN_TEAMS for s in range(15)]
ok(no != r1, "…and it changes how battles go")

# ── the generated matchup battery ──
train, hold = TB.load_matchups()
ok((len(train), len(hold)) == (80, 60), "80 training and 60 held-out matchups are stored")
_, conf = TB.load_matchups("confirm")
ok(len(conf) == 80 and not ({str(m) for m in conf} & ({str(m) for m in train} | {str(m) for m in hold})), "the confirmation set is separate from training and held-out")
ok(not ({str(m) for m in train} & {str(m) for m in hold}), "no matchup is in both sets")
unseen = set(TB.UNSEEN_POOL)
ok(not any(sp in unseen for a, b in train for sp, _ in a + b), "training teams never contain a species reserved for the held-out set")
ok(all(any(sp in unseen for sp, _ in a + b) for a, b in hold), "every held-out matchup has at least one species the policy never trained on")
ok(all(len(a) == 3 and len(b) == 3 and all(5 <= lv <= 60 for _, lv in a + b) for a, b in train + hold), "teams are three Pokémon with sensible levels")
# The matchups were balanced against the real species data; the test harness swaps in simplified data, so the balance
# check runs in a clean process.
import subprocess, json
code_ = (
    "import sys, random, json; sys.path.insert(0, 'tools'); import team_battle as TB\n"
    "tr, ho = TB.load_matchups(); sample = random.Random(1).sample(tr + ho, 12)\n"
    "print(json.dumps([sum(TB.play_team(m, 50000 + i) for i in range(30)) / 30 for m in sample]))")
out = subprocess.run([sys.executable, "-c", code_], cwd=root, capture_output=True, text=True,
                     env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": os.path.join(root, "api") + os.pathsep + os.path.join(root, "api", "_lib")}).stdout
rates = json.loads(out.strip().splitlines()[-1])
ok(all(0.1 <= r <= 0.9 for r in rates), "stored matchups are still contests for the rule-based AI on fresh seeds (%.2f to %.2f)" % (min(rates), max(rates)))
print("ALL TEAM BATTLE TESTS PASSED")
