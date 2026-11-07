"""Recompute registered criteria r6, r9, r12, r13 and K1 decompositions from runs.json.

Usage: python3 -I recompute_criteria.py runs.json
"""
import json
import sys

runs = {r["run"][-12:]: r for r in json.load(open(sys.argv[1]))["runs"]}


def f(k):
    return runs[k]["fold_pnl"]


def delta(a, b):
    return [round(x - y, 2) for x, y in zip(f(a), f(b))]


def line(name, a, b):
    d = delta(a, b)
    print(f"{name}: total {runs[a]['total']} vs {runs[b]['total']} (Δ {runs[a]['total'] - runs[b]['total']:+.2f}); "
          f"Δfold {d}; wins {sum(x > 0 for x in d)}/5; F4+F5 {d[3] + d[4]:+.2f}; F1+F4+F5 {d[0] + d[3] + d[4]:+.2f}; "
          f"penalty {runs[a]['penalty']} vs {runs[b]['penalty']}; worst {min(f(a))} vs {min(f(b))}; "
          f"maxDD {max(runs[a]['fold_dd'])} vs {max(runs[b]['fold_dd'])}")
    return d


print("# timing: hypothesis created_utc <= candidate <= run; run git.head = registering commit; tracked changes empty")
for k in ["bfdb92a2692a", "cacbe697918a", "2581dacea96a", "575900e47ab0", "283e0ac760ad", "f4362ab1a83e",
          "8c457a36963d", "f76ae8ee306f", "2606e9e4d4b5", "07a8e40ec06a", "9384d1d9921f", "b9b484338227"]:
    r = runs[k]
    ok = r["hyp_created_utc"] <= r["candidate_created_utc"] <= r["run_created_utc"] and r["git_tracked_changes_empty"] \
        and r["criterion_snapshot_matches_registry"] and r["git_head_commit_utc"][:19] <= r["run_created_utc"][:19]
    print(k, r["hypothesis_revision"][-3:], r["protocol"][:9], r["fit"], "hyp", r["hyp_created_utc"][11:23],
          "cand", r["candidate_created_utc"][11:23], "run", r["run_created_utc"][11:23], "head", r["git_head"][:8],
          r["git_head_commit_utc"][11:19], "OK" if ok else "CHECK")

print("\n# r6")
d = line("VOL21 fixed - TSL0 fixed", "bfdb92a2692a", "b97c04caa0f2")
print("  PASS fixed:", runs["bfdb92a2692a"]["total"] > 27052.35 and sum(x > 0 for x in d) >= 3
      and min(f("bfdb92a2692a")) >= -20411.65 and runs["bfdb92a2692a"]["penalty"] <= 545.13)
d = line("VOL21 refit - TSL0 refit", "cacbe697918a", "856547763c07")
print("  PASS refit:", runs["cacbe697918a"]["total"] > 31497.52 and sum(x > 0 for x in d) >= 3
      and runs["cacbe697918a"]["penalty"] <= 1125.48)
print("\n# r9")
d = line("C - A", "f4362ab1a83e", "283e0ac760ad")
print("  PASS:", sum(x > 0 for x in d) >= 4 and d[0] + d[3] + d[4] > 0)
line("VOL21 - A (Opus A wording, not registered)", "cacbe697918a", "283e0ac760ad")
line("C - TSL0", "f4362ab1a83e", "856547763c07")
print("\n# r12")
d = line("NOFLIP - TSL0 (expanding)", "f76ae8ee306f", "856547763c07")
dB = runs["f76ae8ee306f"]["total"] - runs["856547763c07"]["total"]
ca = runs["5d361cd5c752"]["total"] - runs["856547763c07"]["total"]
print(f"  dB {dB:.2f}; PASS>= {0.6 * ca:.2f}; FAIL<= {0.3 * ca:.2f}; verdict",
      "PASS" if dB >= 0.6 * ca and sum(x > 0 for x in d) >= 4 else ("FAIL" if dB <= 0.3 * ca else "INCONCLUSIVE"),
      "; F4+F5 check", d[3] + d[4] >= -2000)
for k, n in [("2606e9e4d4b5", "PK NOFLIP"), ("07a8e40ec06a", "PK NOIMP")]:
    d = line(f"{n} - PK TSL0", k, "d80db8b68069")
    print("  blocks 1,2 positive:", d[0] > 0 and d[1] > 0)
print("\n# r13")
d = line("K1 - noimp", "9384d1d9921f", "54d732f88709")
print("  PASS:", runs["9384d1d9921f"]["total"] > max(56524.41, 49032.95) and sum(x > 0 for x in d) >= 3, end="")
dp = delta("b9b484338227", "d80db8b68069")
print(" and PK blocks 1,2:", dp[0] > 0 and dp[1] > 0, dp)
line("K1 - NOFLIP", "9384d1d9921f", "f76ae8ee306f")
line("K1 - TSL0", "9384d1d9921f", "856547763c07")
line("noimp - TSL0", "54d732f88709", "856547763c07")
line("VOL21 - TSL0", "cacbe697918a", "856547763c07")
print("K1 folds", f("9384d1d9921f"), "abs_inv_q50", runs["9384d1d9921f"]["fold_inv_q50"],
      "penalty/fold", runs["9384d1d9921f"]["fold_penalty"])
