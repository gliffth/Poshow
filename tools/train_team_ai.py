"""
Train a battle policy that can also switch, on 3-against-3 team battles (tools/team_battle.py).

    python tools/train_team_ai.py                      # train, judge on held-out teams, report
    python tools/train_team_ai.py --out candidate.json # where to write the weights if the policy passes the gate

Method as in train_learned_ai.py: evolution strategies, common seeds, antithetic pairs. The baseline is the
rule-based AI with no voluntary switches. A policy passes only if, on held-out teams, it beats the baseline with a
paired 95% interval above zero. The game does not load these weights: the trainers in the game never switch, so
using a switching policy would need an engine change first.
"""

import argparse
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import team_battle as TB                       # noqa: E402
import learned_ai                              # noqa: E402
import train_learned_ai as T1                  # noqa: E402

DEFAULT_OUT = os.path.join(TB.ROOT, "docs", "ai", "team_policy_candidate.json")


# Zero move weights play exactly like the rule-based AI. The switch weights pick the best-damage Pokémon on a
# forced switch (as the baseline does). "never" starts far below the move scores, so voluntary switching has to be
# learned from scratch; "some" starts with a mild preference for switching to a Pokémon that is better placed.
SWITCH_STARTS = {
    "never": {"hp": 0.0, "threat": 0.0, "best_hit": 1.0, "race": 0.0, "gain": 0.0, "cur_threat": 0.0, "bias": -2.5},
    "some": {"hp": 0.0, "threat": -1.0, "best_hit": 1.0, "race": 0.5, "gain": 1.5, "cur_threat": 0.5, "bias": -2.0},
}


def initial_theta(model_rng=None, model="linear", start="never"):
    sw = SWITCH_STARTS[start]
    switch = [sw[f] for f in learned_ai.SWITCH_FEATURES]
    n = learned_ai.MLPPolicy.size() if model == "mlp" else len(learned_ai.FEATURES)
    move = [model_rng.gauss(0, 0.02) for _ in range(n)] if model == "mlp" else [0.0] * n
    return move + switch


def make_policy(theta, model, meta=None):
    return learned_ai.TeamPolicy.from_theta(theta, learned_ai.MLPPolicy if model == "mlp" else learned_ai.LinearPolicy, meta)


def win_rate(policy, teams, seeds, opp_switch=False):
    wins = total = 0
    for t in teams:
        for s in seeds:
            total += 1
            wins += TB.play_team(t, s, policy, opp_switch)
    return wins / max(1, total)


def paired_diff(policy, teams, seeds, opp_switch=False):
    diffs = [int(TB.play_team(t, s, policy, opp_switch)) - int(TB.play_team(t, s, None, opp_switch)) for t in teams for s in seeds]
    n = len(diffs)
    mean = sum(diffs) / n
    var = sum((d - mean) ** 2 for d in diffs) / max(1, n - 1)
    half = 1.96 * math.sqrt(var / n)
    return mean, mean - half, mean + half, n


def evolve(theta, model, generations, pop, sigma, lr, rng, seeds_per_candidate, pool=None, per_gen=None, opp_switch=False,
           start_gen=0, on_gen=None):
    """Each generation every candidate plays the same sample of matchups with the same seeds, so candidates are
    compared fairly, and the sample changes from generation to generation, so no one matchup can be memorised."""
    pool = pool or TB.TRAIN_TEAMS
    for gen in range(start_gen, generations):
        seeds = [10_000 + gen * 1000 + i for i in range(seeds_per_candidate)]
        teams = rng.sample(pool, min(per_gen or len(pool), len(pool)))
        eps = [[rng.gauss(0, 1) for _ in theta] for _ in range(pop // 2)]
        eps += [[-e for e in ep] for ep in eps]
        fits = [win_rate(make_policy([t + sigma * x for t, x in zip(theta, e)], model), teams, seeds, opp_switch) for e in eps]
        mean_f = sum(fits) / len(fits)
        std_f = math.sqrt(sum((f - mean_f) ** 2 for f in fits) / len(fits)) or 1e-9
        grad = [0.0] * len(theta)
        for f, e in zip(fits, eps):
            a = (f - mean_f) / std_f
            for j, x in enumerate(e):
                grad[j] += a * x
        theta = [t + lr / (len(eps) * sigma) * g for t, g in zip(theta, grad)]
        print(f"gen {gen + 1:3d}  mean win rate {mean_f * 100:5.1f}%  best {max(fits) * 100:5.1f}%", flush=True)
        if on_gen:
            on_gen(gen + 1, theta)
    return theta


def switch_rate(policy, teams, seeds, opp_switch=False):
    """How often the policy switches voluntarily, per battle: a check that it uses the new action at all."""
    count = battles = 0

    class Counting:
        def choose_action(self, bs, usable, mover, target, bench):
            nonlocal count
            kind, choice = policy.choose_action(bs, usable, mover, target, bench)
            count += kind == "switch"
            return kind, choice

        def pick_forced(self, bs, bench, target):
            return policy.pick_forced(bs, bench, target)

    for t in teams:
        for s in seeds:
            battles += 1
            TB.play_team(t, s, Counting(), opp_switch)
    return count / max(1, battles)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--generations", type=int, default=40)
    ap.add_argument("--pop", type=int, default=16)
    ap.add_argument("--sigma", type=float, default=0.15)
    ap.add_argument("--lr", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--seeds-per-candidate", type=int, default=5)
    ap.add_argument("--model", choices=["linear", "mlp"], default="linear")
    ap.add_argument("--start", choices=sorted(SWITCH_STARTS), default="never", help="initial switch weights")
    ap.add_argument("--matchups", choices=["small", "generated"], default="generated",
                    help="4+4 hand-picked matchups, or the 80+60 generated ones in tools/team_matchups.json")
    ap.add_argument("--per-gen", type=int, default=24, help="matchups sampled per generation")
    ap.add_argument("--holdout-seeds", type=int, default=12, help="battles per held-out matchup")
    ap.add_argument("--opp-switch", action="store_true", help="the trainer may swap badly matched Pokémon out")
    ap.add_argument("--evaluate", metavar="WEIGHTS", help="don't train: judge saved weights on the confirmation matchups")
    ap.add_argument("--confirm-seeds", type=int, default=30, help="battles per confirmation matchup")
    ap.add_argument("--checkpoint", help="file to save progress to after every generation, and to resume from if it exists")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args(argv)

    if args.evaluate:
        with open(args.evaluate, encoding="utf-8") as f:
            policy = learned_ai.TeamPolicy.from_json(f.read())
        _, confirm = TB.load_matchups("confirm")
        seeds = [700_000 + i for i in range(args.confirm_seeds)]
        for opp in (False, True):
            mean, lo, hi, n = paired_diff(policy, confirm, seeds, opp)
            print(f"confirmation matchups, {'trainers that switch' if opp else 'trainers that never switch'} "
                  f"({len(confirm)} matchups, {n} paired battles): learned minus baseline = {mean * 100:+.1f} points "
                  f"[{lo * 100:+.1f}, {hi * 100:+.1f}] (95%)")
        print(f"voluntary switches per battle: {switch_rate(policy, confirm, seeds[:3]):.2f}")
        return 0
    if args.matchups == "generated":
        pool, holdout = TB.load_matchups()
    else:
        pool, holdout = TB.TRAIN_TEAMS, TB.HOLDOUT_TEAMS
    rng = random.Random(args.seed)
    theta, start_gen = initial_theta(rng, args.model, args.start), 0
    if args.checkpoint and os.path.exists(args.checkpoint):
        import json
        with open(args.checkpoint, encoding="utf-8") as f:
            ck = json.load(f)
        theta, start_gen = ck["theta"], ck["gen"]
        rng.setstate((ck["rng"][0], tuple(ck["rng"][1]), ck["rng"][2]))
        print(f"resuming from generation {start_gen}", flush=True)

    def save(gen, th):
        if args.checkpoint:
            import json
            with open(args.checkpoint + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"gen": gen, "theta": th, "rng": [rng.getstate()[0], list(rng.getstate()[1]), rng.getstate()[2]]}, f)
            os.replace(args.checkpoint + ".tmp", args.checkpoint)

    theta = evolve(theta, args.model, args.generations, args.pop, args.sigma, args.lr, rng,
                   args.seeds_per_candidate, pool, args.per_gen, args.opp_switch, start_gen, save)
    policy = make_policy(theta, args.model, {"trained_seed": args.seed, "generations": args.generations, "model": args.model,
                                             "start": args.start, "matchups": args.matchups, "opp_switch": args.opp_switch})

    seeds = [900_000 + i for i in range(args.holdout_seeds)]
    mean, lo, hi, n = paired_diff(policy, holdout, seeds, args.opp_switch)
    sw = switch_rate(policy, holdout, seeds[:3], args.opp_switch)
    tag = "trainers that switch" if args.opp_switch else "trainers that never switch"
    print(f"\nheld-out matchups, {tag} ({len(holdout)} matchups, {n} paired battles): learned minus baseline = "
          f"{mean * 100:+.1f} points [{lo * 100:+.1f}, {hi * 100:+.1f}] (95%)")
    print(f"voluntary switches per battle on held-out teams: {sw:.2f}")
    m2, l2, h2, n2 = paired_diff(policy, holdout, seeds, not args.opp_switch)
    print(f"same policy against {'trainers that never switch' if args.opp_switch else 'trainers that switch'}: "
          f"{m2 * 100:+.1f} points [{l2 * 100:+.1f}, {h2 * 100:+.1f}] ({n2} paired battles)")
    if lo > 0:
        policy.meta.update({"holdout_diff_mean": mean, "holdout_diff_ci": [lo, hi], "holdout_battles": n})
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(policy.to_json())
        print(f"PASSED the gate: weights written to {args.out} (the game does not load them yet)")
        return 0
    print("DID NOT PASS the gate: no weights written.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
