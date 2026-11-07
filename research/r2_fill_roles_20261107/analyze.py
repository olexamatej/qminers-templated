#!/usr/bin/env python3
"""Describe fill-role changes from existing r2if logs; never runs a replay."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


POLICIES = {
    "hb5": "HB5",
    "tsl0": "TSL0",
    "tc": "TSL0+CAL0",
    "vol21": "TSL0+VOL21",
}
POLICY_ORDER = ["HB5", "TSL0", "TSL0+CAL0", "TSL0+VOL21"]
TRANSITIONS = list(zip(POLICY_ORDER, POLICY_ORDER[1:]))
CLASSES = ["flip", "increase", "reduce"]
BINS = ["low ≤13", "mid (13,28]", "high >28"]
HORIZONS_US = {"mo_1s": 1_000_000, "mo_5s": 5_000_000, "mo_30s": 30_000_000}
DEFAULT_LOGS = Path(
    "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if"
)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def action_class(inv_before: float, sign: float, qty: float) -> str:
    signed_inventory = inv_before * sign
    if signed_inventory < 0:
        return "flip" if qty > abs(inv_before) else "reduce"
    return "increase"


def kind_name(kind: float) -> str:
    if kind == 0:
        return "at_touch"
    if kind == 1:
        return "improve"
    if kind < 0:
        return "behind"
    if kind == 8:
        return "take"
    if kind == 9:
        return "unwind"
    return f"kind_{int(kind)}"


def event_key(row: pd.Series) -> tuple[int, int, int, int, int]:
    """Identity available in these logs; inventory and prediction are attributes, not IDs."""
    return (
        int(round(float(row.t_us))),
        int(round(float(row.sign))),
        int(round(float(row.price))),
        int(round(float(row.qty))),
        int(round(float(row.kind))),
    )


def trailing_volatility(times: np.ndarray, mid: np.ndarray) -> np.ndarray:
    """Causal trailing 10 s sum of absolute consecutive market-only mid changes."""
    cumulative = np.r_[0.0, np.cumsum(np.abs(np.diff(mid)))]
    starts = np.searchsorted(times, times - 10_000_000, side="right") - 1
    return cumulative - cumulative[np.maximum(starts, 0)]


def enrich_run(directory: Path, cohort: str, policy: str, fold: int) -> tuple[pd.DataFrame, dict]:
    fills_path = directory / "fills.csv"
    book_path = directory / "book.csv"
    summary_path = directory / "summary.json"
    for required in (fills_path, book_path, summary_path):
        if not required.is_file():
            raise FileNotFoundError(f"incomplete log directory: missing {required}")

    fills = pd.read_csv(fills_path)
    book = pd.read_csv(book_path)
    summary = json.loads(summary_path.read_text())
    fills["run_id"] = directory.name
    fills["cohort"] = cohort
    fills["policy"] = policy
    fills["fold"] = fold
    fills["source_dir"] = str(directory)

    book = book.sort_values("t_us", kind="stable").reset_index(drop=True)
    valid = (book.b1 > 0) & (book.a1 > book.b1)
    book = book.loc[valid].reset_index(drop=True)
    if book.empty:
        raise ValueError(f"no valid market-only touch rows in {directory}")

    bt = book.t_us.to_numpy(dtype=np.int64)
    mid = (book.b1.to_numpy(dtype=float) + book.a1.to_numpy(dtype=float)) / 2.0
    vol = trailing_volatility(bt, mid)

    fills["action_class"] = [
        action_class(inv, side, qty)
        for inv, side, qty in zip(fills.inv_before, fills.sign, fills.qty)
    ]
    fills["kind_name"] = [kind_name(value) for value in fills.kind]
    ft = fills.t_us.to_numpy(dtype=np.int64)

    # A fill's volatility bin uses the last callback strictly before the fill event.
    prev_callback = np.searchsorted(bt, ft, side="left") - 1
    fill_vol = np.full(len(fills), np.nan, dtype=float)
    has_prev = prev_callback >= 0
    fill_vol[has_prev] = vol[prev_callback[has_prev]]
    fills["vsum10"] = fill_vol
    fills["vol_bin"] = pd.Categorical(
        np.select(
            [fill_vol <= 13.0, fill_vol <= 28.0],
            [BINS[0], BINS[1]],
            default=BINS[2],
        ),
        categories=BINS,
        ordered=True,
    )
    fills.loc[~has_prev, "vol_bin"] = np.nan

    for label, horizon in HORIZONS_US.items():
        asof = np.searchsorted(bt, ft + horizon, side="right") - 1
        valid_asof = asof >= 0
        markout = np.full(len(fills), np.nan, dtype=float)
        markout[valid_asof] = fills.sign.to_numpy(dtype=float)[valid_asof] * (
            mid[asof[valid_asof]] - fills.price.to_numpy(dtype=float)[valid_asof]
        )
        fills[label] = markout

    run_meta = {
        "cohort": cohort,
        "policy": policy,
        "fold": fold,
        "run_id": directory.name,
        "directory": str(directory),
        "summary_window": summary.get("window"),
        "fills_sha256": sha256(fills_path),
        "book_sha256": sha256(book_path),
        "summary_sha256": sha256(summary_path),
        "fill_rows": int(len(fills)),
        "book_rows": int(len(book)),
        "valid_book_rows": int(valid.sum()),
    }
    fills["_book_t_first"] = int(bt[0])
    fills["_book_t_last"] = int(bt[-1])
    fills["_book_last_mid"] = float(mid[-1])
    fills["_book_mid"] = np.nan
    fills.attrs["book_times"] = bt
    fills.attrs["book_mid"] = mid
    fills.attrs["book_vol"] = vol
    fills.attrs["summary"] = summary
    fills.attrs["run_meta"] = run_meta
    return fills, run_meta


def discover(log_root: Path) -> tuple[list[tuple[Path, str, str, int]], list[str]]:
    found: list[tuple[Path, str, str, int]] = []
    skipped: list[str] = []
    fixed_re = re.compile(r"^(hb5|tsl0|tc|vol21)-f([23])$")
    refit_re = re.compile(r"^(hb5|tsl0|tc|vol21)-refit-f([23])$")
    for directory in sorted(p for p in log_root.iterdir() if p.is_dir()):
        match = fixed_re.match(directory.name)
        cohort = "fixed-R1"
        if match is None:
            match = refit_re.match(directory.name)
            cohort = "R2-refit"
        if match is None:
            continue
        alias, fold_s = match.groups()
        required = [directory / name for name in ("fills.csv", "book.csv", "summary.json")]
        if not all(path.is_file() for path in required):
            skipped.append(f"{directory.name}: incomplete; expected fills.csv, book.csv, summary.json")
            continue
        found.append((directory, cohort, POLICIES[alias], int(fold_s)))
    return found, skipped


def weighted_markout(group: pd.DataFrame, column: str) -> tuple[float, int]:
    valid = group[column].notna() & group.qty.notna()
    lots = int(group.loc[valid, "qty"].sum())
    if lots == 0:
        return float("nan"), 0
    value = np.average(group.loc[valid, column], weights=group.loc[valid, "qty"])
    return float(value), lots


def summarize_groups(frame: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    rows = []
    if frame.empty:
        return pd.DataFrame(columns=keys + ["fills", "lots", "mo_1s", "mo_1s_lots", "mo_5s", "mo_5s_lots", "mo_30s", "mo_30s_lots"])
    for key, group in frame.groupby(keys, observed=False, dropna=False, sort=True):
        if not isinstance(key, tuple):
            key = (key,)
        row = dict(zip(keys, key))
        row["fills"] = int(len(group))
        row["lots"] = int(group.qty.sum())
        for column in HORIZONS_US:
            row[column], row[f"{column}_lots"] = weighted_markout(group, column)
        rows.append(row)
    return pd.DataFrame(rows)


def stable_id_rows(frame: pd.DataFrame) -> dict[tuple, list[int]]:
    result: dict[tuple, list[int]] = defaultdict(list)
    for idx, row in frame.iterrows():
        result[event_key(row)].append(idx)
    return result


def record_from_fill(row: pd.Series, comparison: str, direction: str) -> dict:
    keys = [
        "cohort", "fold", "run_id", "policy", "t_us", "sign", "price", "qty", "kind",
        "kind_name", "inv_before", "pred", "b1", "a1", "action_class", "vsum10", "vol_bin",
        "mo_1s", "mo_5s", "mo_30s",
    ]
    result = {key: row[key] for key in keys if key in row.index}
    result.update(comparison=comparison, direction=direction)
    return result


def compare_pair(left: pd.DataFrame, right: pd.DataFrame, from_policy: str, to_policy: str):
    comparison = f"{from_policy} → {to_policy}"
    lmap = stable_id_rows(left)
    rmap = stable_id_rows(right)
    unmatched_left: list[dict] = []
    unmatched_right: list[dict] = []
    reclasses: list[dict] = []
    matched = 0
    for key in sorted(set(lmap) | set(rmap)):
        li = lmap.get(key, [])
        ri = rmap.get(key, [])
        paired = min(len(li), len(ri))
        matched += paired
        for lidx, ridx in zip(li[:paired], ri[:paired]):
            lrow, rrow = left.loc[lidx], right.loc[ridx]
            if lrow.action_class != rrow.action_class:
                reclasses.append({
                    "cohort": lrow.cohort,
                    "fold": int(lrow.fold),
                    "comparison": comparison,
                    "t_us": int(round(float(lrow.t_us))),
                    "sign": int(round(float(lrow.sign))),
                    "price": int(round(float(lrow.price))),
                    "qty": int(round(float(lrow.qty))),
                    "kind_name": lrow.kind_name,
                    "from_class": lrow.action_class,
                    "to_class": rrow.action_class,
                    "from_inv_before": lrow.inv_before,
                    "to_inv_before": rrow.inv_before,
                })
        for idx in li[paired:]:
            unmatched_left.append(record_from_fill(left.loc[idx], comparison, "removed"))
        for idx in ri[paired:]:
            unmatched_right.append(record_from_fill(right.loc[idx], comparison, "added"))

    removed_lots = int(sum(float(record["qty"]) for record in unmatched_left))
    added_lots = int(sum(float(record["qty"]) for record in unmatched_right))
    totals = {
        "cohort": left.iloc[0].cohort,
        "fold": int(left.iloc[0].fold),
        "from_policy": from_policy,
        "to_policy": to_policy,
        "comparison": comparison,
        "from_fills": int(len(left)),
        "to_fills": int(len(right)),
        "matched_fills": matched,
        "removed_fills": len(unmatched_left),
        "removed_lots": removed_lots,
        "added_fills": len(unmatched_right),
        "added_lots": added_lots,
        "net_fills": len(unmatched_right) - len(unmatched_left),
        "net_lots": added_lots - removed_lots,
    }
    return totals, unmatched_left, unmatched_right, reclasses


def time_share(rows: list[tuple[tuple, pd.DataFrame]]) -> list[dict]:
    output = []
    for (cohort, policy, fold), frame in rows:
        if policy != "TSL0+VOL21":
            continue
        bt = frame.attrs["book_times"]
        vol = frame.attrs["book_vol"]
        summary = frame.attrs["summary"]
        end = int(summary.get("engine_final_us", summary.get("end_us_exclusive", bt[-1])))
        end = max(end, int(bt[-1]))
        dt = np.diff(np.r_[bt, end]).astype(float)
        total = float(dt.sum())
        active = float(dt[vol > 21.0].sum())
        output.append({
            "cohort": cohort,
            "policy": policy,
            "fold": fold,
            "widening_rule": "trailing 10 s sum|Δmid| > 21",
            "active_us": int(active),
            "observed_us": int(total),
            "active_seconds": active / 1_000_000,
            "observed_seconds": total / 1_000_000,
            "time_share": active / total if total else float("nan"),
            "book_start_us": int(bt[0]),
            "book_end_us": end,
        })
    return output


def md_value(value) -> str:
    if pd.isna(value):
        return "—"
    if isinstance(value, (np.integer, int)):
        return f"{int(value)}"
    if isinstance(value, (np.floating, float)):
        return f"{float(value):.2f}"
    return str(value)


def markdown_table(frame: pd.DataFrame, columns: list[str] | None = None) -> str:
    if columns is not None:
        frame = frame.loc[:, columns]
    if frame.empty:
        return "_No rows._"
    headers = [str(column) for column in frame.columns]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in frame.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(md_value(value) for value in row) + " |")
    return "\n".join(lines)


def cohort_readme(cohort: str, runs: list[tuple[tuple, pd.DataFrame]], takes: pd.DataFrame,
                  passive: pd.DataFrame, transitions: pd.DataFrame, details: pd.DataFrame,
                  removed: pd.DataFrame, passive_delta: pd.DataFrame, shares: pd.DataFrame,
                  reclasses: pd.DataFrame) -> str:
    cohort_runs = [(key, frame) for key, frame in runs if key[0] == cohort]
    if not cohort_runs:
        return ""
    out = [f"## {cohort}", ""]
    run_index = pd.DataFrame([
        {"policy": key[1], "fold": key[2], "log directory": frame.iloc[0].run_id, "fills": len(frame)}
        for key, frame in cohort_runs
    ]).sort_values(
        ["fold", "policy"],
        key=lambda s: s.map({p: i for i, p in enumerate(POLICY_ORDER)}) if s.name == "policy" else s,
    )
    out += ["### Inputs", "", markdown_table(run_index, ["fold", "policy", "log directory", "fills"]), ""]

    t = transitions[transitions.cohort == cohort] if not transitions.empty else transitions
    out += ["### Policy progression: exact fill events added and removed", "",
            "Event identity is `(t_us, sign, price, qty, kind)` as a multiset. `inv_before` and `pred` are attributes. Rows matched on that identity may still be reclassified if inventory before the fill changed.", "",
            markdown_table(t, ["fold", "comparison", "matched_fills", "removed_fills", "removed_lots", "added_fills", "added_lots", "net_lots"] if not t.empty else None), ""]
    d = details[details.cohort == cohort] if not details.empty else details
    if not d.empty:
        out += ["Added/removed fills grouped by fill kind and inventory action class (counts and lots):", "",
                markdown_table(d, ["fold", "comparison", "direction", "kind_name", "action_class", "fills", "lots"]), ""]
    r = reclasses[reclasses.cohort == cohort] if not reclasses.empty else reclasses
    if not r.empty:
        out += ["Matched execution events whose inventory action class changed:", "",
                markdown_table(r, ["fold", "comparison", "kind_name", "from_class", "to_class", "fills", "lots"]), ""]

    tk = takes[takes.cohort == cohort]
    out += ["### Takes (`kind=8`), by policy, fold, and inventory action class", "",
            "Markout is `sign × (market-only mid at as-of horizon − fill price)`, lot-weighted. Values are ticks per lot; `lots` is filled volume.", "",
            markdown_table(tk, ["fold", "policy", "action_class", "fills", "lots", "mo_1s", "mo_5s", "mo_30s"]), ""]

    ps = passive[passive.cohort == cohort]
    out += ["### Passive fills by trailing-volatility tercile and inventory action class", "",
            "Passive means `kind<8` (touch, improve, or behind); tercile boundaries are fixed at 13 and 28. The fill uses the last logged callback strictly before its event. Markouts are per lot.", "",
            markdown_table(ps, ["fold", "policy", "vol_bin", "action_class", "fills", "lots", "mo_1s", "mo_5s"]), ""]

    rd = removed[removed.cohort == cohort] if not removed.empty else removed
    pdlt = passive_delta[passive_delta.cohort == cohort] if not passive_delta.empty else passive_delta
    vol_pairs = set(zip(pdlt.fold, pdlt.vol_bin)) if not pdlt.empty else set()
    if vol_pairs:
        out += ["### Passive fills changed by VOL21 versus TSL0", "",
                "For each bin/class, `Δ lots` is VOL21 minus TSL0. `removed TSL0` contains unmatched exact fill events; its 1 s/5 s markout is computed from the TSL0 book. Added and removed event volumes can exceed the net volume change.", "",
                markdown_table(pdlt.merge(rd, on=["cohort", "fold", "vol_bin", "action_class"], how="left").fillna({
                    "removed_fills": 0, "removed_lots": 0, "removed_mo_1s": np.nan, "removed_mo_5s": np.nan,
                }), ["fold", "vol_bin", "action_class", "tsl0_lots", "vol21_lots", "delta_lots", "removed_fills", "removed_lots", "removed_mo_1s", "removed_mo_5s"]), ""]

    sh = shares[shares.cohort == cohort] if not shares.empty else shares
    if not sh.empty:
        out += ["### Share of time VOL21 widening condition is active", "",
                "Duration-weighted across consecutive `book.csv` callbacks; each callback's condition is held until the next callback, with the last interval ending at `engine_final_us`.", "",
                markdown_table(sh, ["fold", "active_seconds", "observed_seconds", "time_share"]), ""]
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--logs", type=Path, default=DEFAULT_LOGS, help="read-only r2if log root")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    found, skipped = discover(args.logs)
    if not found:
        raise SystemExit(f"no complete recognized logs found under {args.logs}")

    runs: list[tuple[tuple, pd.DataFrame]] = []
    manifest_runs = []
    for directory, cohort, policy, fold in found:
        fills, meta = enrich_run(directory, cohort, policy, fold)
        key = (cohort, policy, fold)
        if any(existing == key for existing, _ in runs):
            raise SystemExit(f"duplicate cohort/policy/fold: {key}; check log naming")
        runs.append((key, fills))
        manifest_runs.append(meta)
    runs.sort(key=lambda item: (item[0][0], item[0][2], POLICY_ORDER.index(item[0][1])))

    concat_frames = []
    for _, frame in runs:
        copy = frame.copy()
        copy.attrs = {}
        concat_frames.append(copy)
    all_fills = pd.concat(concat_frames, ignore_index=True)
    take_data = all_fills[all_fills.kind == 8]
    passive_data = all_fills[all_fills.kind < 8]
    takes = summarize_groups(take_data, ["cohort", "fold", "policy", "action_class"])
    passive = summarize_groups(passive_data, ["cohort", "fold", "policy", "vol_bin", "action_class"])

    transition_rows = []
    unmatched_rows = []
    reclass_rows = []
    by_cohort_fold = defaultdict(dict)
    for key, frame in runs:
        by_cohort_fold[(key[0], key[2])][key[1]] = frame
    for (cohort, fold), by_policy in sorted(by_cohort_fold.items()):
        # Keep the requested progression, plus a direct TSL0 comparison for
        # the explicit VOL21 removed-fill diagnostic.
        comparisons = TRANSITIONS + [("TSL0", "TSL0+VOL21")]
        for from_policy, to_policy in comparisons:
            if from_policy not in by_policy or to_policy not in by_policy:
                continue
            totals, removed_rows, added_rows, reclasses = compare_pair(
                by_policy[from_policy], by_policy[to_policy], from_policy, to_policy
            )
            transition_rows.append(totals)
            unmatched_rows.extend(removed_rows)
            unmatched_rows.extend(added_rows)
            reclass_rows.extend(reclasses)
    transitions = pd.DataFrame(transition_rows)
    unmatched = pd.DataFrame(unmatched_rows)
    reclasses = pd.DataFrame(reclass_rows)

    if unmatched.empty:
        details = pd.DataFrame(columns=["cohort", "fold", "comparison", "direction", "kind_name", "action_class", "vol_bin", "fills", "lots"])
    else:
        details = summarize_groups(
            unmatched,
            ["cohort", "fold", "comparison", "direction", "kind_name", "action_class"],
        )
    if not reclasses.empty:
        reclass_group = reclasses.groupby(
            ["cohort", "fold", "comparison", "kind_name", "from_class", "to_class"], as_index=False
        ).agg(fills=("qty", "size"), lots=("qty", "sum"))
        reclasses = reclass_group

    vol21_removed = unmatched[
        (unmatched.policy == "TSL0")
        & (unmatched.comparison == "TSL0 → TSL0+VOL21")
        & (unmatched.direction == "removed")
        & (unmatched.kind < 8)
    ].copy() if not unmatched.empty else pd.DataFrame()
    if vol21_removed.empty:
        removed_summary = pd.DataFrame(columns=["cohort", "fold", "vol_bin", "action_class", "removed_fills", "removed_lots", "removed_mo_1s", "removed_mo_5s"])
    else:
        removed_summary = summarize_groups(
            vol21_removed,
            ["cohort", "fold", "vol_bin", "action_class"],
        ).rename(columns={
            "fills": "removed_fills", "lots": "removed_lots", "mo_1s": "removed_mo_1s", "mo_1s_lots": "removed_mo_1s_lots",
            "mo_5s": "removed_mo_5s", "mo_5s_lots": "removed_mo_5s_lots", "mo_30s": "removed_mo_30s", "mo_30s_lots": "removed_mo_30s_lots",
        })

    delta_rows = []
    for cohort, fold in sorted(by_cohort_fold):
        by_policy = by_cohort_fold[(cohort, fold)]
        if "TSL0" not in by_policy or "TSL0+VOL21" not in by_policy:
            continue
        for vol_bin in BINS:
            for action in CLASSES:
                old = by_policy["TSL0"]
                new = by_policy["TSL0+VOL21"]
                old_group = old[(old.kind < 8) & (old.vol_bin.astype(str) == vol_bin) & (old.action_class == action)]
                new_group = new[(new.kind < 8) & (new.vol_bin.astype(str) == vol_bin) & (new.action_class == action)]
                delta_rows.append({
                    "cohort": cohort, "fold": fold, "vol_bin": vol_bin, "action_class": action,
                    "tsl0_fills": len(old_group), "tsl0_lots": int(old_group.qty.sum()),
                    "vol21_fills": len(new_group), "vol21_lots": int(new_group.qty.sum()),
                    "delta_fills": len(new_group) - len(old_group),
                    "delta_lots": int(new_group.qty.sum() - old_group.qty.sum()),
                })
    passive_delta = pd.DataFrame(delta_rows).rename(columns={
        "tsl0_lots": "tsl0_lots", "vol21_lots": "vol21_lots", "delta_lots": "delta_lots"
    })

    share_rows = time_share(runs)
    shares = pd.DataFrame(share_rows)

    files = {
        "takes": "takes.csv",
        "passive": "passive_by_volatility.csv",
        "transitions": "transition_totals.csv",
        "transition_detail": "transition_detail.csv",
        "unmatched": "unmatched_fills.csv",
        "reclasses": "matched_reclassifications.csv",
        "vol21_removed": "vol21_removed_passive.csv",
        "passive_delta": "vol21_passive_bin_delta.csv",
        "shares": "vol21_time_share.csv",
    }
    frames = {
        "takes": takes,
        "passive": passive,
        "transitions": transitions,
        "transition_detail": details,
        "unmatched": unmatched,
        "reclasses": reclasses,
        "vol21_removed": removed_summary,
        "passive_delta": passive_delta,
        "shares": shares,
    }
    for name, filename in files.items():
        frames[name].to_csv(args.out / filename, index=False)

    manifest = {
        "analysis": "post-hoc fill-role description; no replay",
        "log_root": str(args.logs),
        "output_root": str(args.out.resolve()),
        "policy_aliases": POLICIES,
        "cohorts_detected": sorted(set(meta["cohort"] for meta in manifest_runs)),
        "runs": manifest_runs,
        "skipped": skipped,
    }
    (args.out / "input_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    cohort_blocks = [
        cohort_readme(cohort, runs, takes, passive, transitions, details, removed_summary,
                      passive_delta.rename(columns={"tsl0_lots": "tsl0_lots", "vol21_lots": "vol21_lots", "delta_lots": "delta_lots"}),
                      shares, reclasses)
        for cohort in ["fixed-R1", "R2-refit"]
    ]
    availability = pd.DataFrame([
        {"cohort": cohort, "runs": sum(1 for key, _ in runs if key[0] == cohort)}
        for cohort in ["fixed-R1", "R2-refit"]
    ])
    readme = [
        "# Fill-role diagnostics: HB5 → TSL0 → TSL0+CAL0 → TSL0+VOL21",
        "",
        "**Research-only post-hoc analysis; no replay was run.** The existing `logs/r2if/*-f*` records are fixed R1-weight diagnostic logs. They describe fill mechanics and are **not the current R2-refit benchmark**. Current scope permits economic conclusions only from R2-refit runs; this fixed-weight report is mechanism-only. Any `*-refit-f*` directories are analyzed separately under their own cohort and are never pooled with fixed weights.",
        "",
        "Analyst attribution: Dominik Huml / gpt-6-luna / xhigh (as requested).",
        "",
        f"Input root: `{args.logs}`. Output generation is reproducible with `python analyze.py --logs {args.logs} --out {args.out.resolve()}`.",
        "",
        "## Definitions and limits",
        "",
        "- Policies remain separate throughout; F2 and F3 are never pooled. `tc` maps to TSL0+CAL0. Cohorts separate the existing fixed R1 weights from R2 refit logs.",
        "- Fill action class: if `inv_before × sign < 0`, `qty > |inv_before|` is `flip`, otherwise `reduce` (equality reaches flat); if the product is zero or positive, it is `increase`.",
        "- Takes are `kind=8`; `kind=9` unwind is reported in transition changes but excluded from takes and passive summaries. Passive fills are `kind<8`: at touch (0), improve (1), and behind (<0).",
        "- Markout per lot is `sign × (market-only mid at the last book row ≤ t+h − fill price)`; aggregation weights by `qty`. The market-only mid is `(b1+a1)/2`. Markout is not realized PnL.",
        "- Volatility is the causal trailing 10 s sum of absolute consecutive market-only mid changes, computed from `book.csv` with the same cumulative/searchsorted method as the existing VOL21 verification. Fill bins use the last callback strictly before the fill: low ≤13, mid (13,28], high >28.",
        "- VOL21 widening time share is duration-weighted: each callback's `sum|Δmid|>21` state is held until the next callback; the final interval ends at `engine_final_us`.",
        "- Event matching uses the available multiset key `(t_us, sign, price, qty, kind)`; these logs have no order ID. `inv_before` and `pred` are not identity fields. Matched events whose action class changes are listed separately. Added/removed unmatched records describe observed log differences, not causal effects of a policy change.",
        "- The tercile thresholds are fixed at 13 and 28 as specified by the prior diagnostic pattern, not re-estimated per policy/fold. The VOL21 removed-fill table gives the removed events' markout measured in TSL0's book.",
        "",
        "## Cohort availability",
        "",
        markdown_table(availability),
        "",
    ]
    if skipped:
        readme += ["Skipped incomplete directories: " + "; ".join(skipped), ""]
    readme += cohort_blocks
    readme += [
        "## Machine-readable outputs",
        "",
        "- [Input manifest and SHA-256 hashes](input_manifest.json)",
        "- [Take markouts](takes.csv)",
        "- [Passive markouts by volatility bin and class](passive_by_volatility.csv)",
        "- [Transition totals](transition_totals.csv), [grouped added/removed rows](transition_detail.csv), [unmatched fill records](unmatched_fills.csv), [matched class changes](matched_reclassifications.csv)",
        "- [Exact passive fills removed by VOL21, marked using TSL0](vol21_removed_passive.csv), [net passive lot deltas by bin/class](vol21_passive_bin_delta.csv)",
        "- [VOL21 widening time share](vol21_time_share.csv)",
        "",
    ]
    if not any(key[0] == "R2-refit" for key, _ in runs):
        readme += ["No complete `*-refit-f*` logs were present when this report was generated. Rerun `analyze.py` after they are supplied; the script will detect and analyze them as a separate R2-refit cohort.", ""]
    (args.out / "README.md").write_text("\n".join(str(part) for part in readme).rstrip() + "\n")
    print(json.dumps({
        "out": str(args.out.resolve()),
        "runs": len(runs),
        "cohorts": manifest["cohorts_detected"],
        "transitions": len(transitions),
        "take_rows": len(takes),
        "passive_rows": len(passive),
        "unmatched_rows": len(unmatched),
        "skipped": skipped,
    }, indent=2))


if __name__ == "__main__":
    main()
