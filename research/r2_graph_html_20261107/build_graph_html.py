#!/usr/bin/env python3
"""Build the offline R2 hypothesis graph and decision dashboard."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any


SOURCE_ROOT_DEFAULT = Path(
    "/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first"
)
GRAPH_RELATIVE = Path("experiments/r2-20261107-193000z-information-first/graph.json")
README_RELATIVE = Path("experiments/r2-20261107-193000z-information-first/README.md")
RUN_REF_RE = re.compile(r"(?:20\d{6}T\d{12}Z-[0-9a-f]{12}|…[0-9a-f]{12})")

CURRENT_ORDER = [
    "HB5",
    "TSL0",
    "TSL0+VOL21",
    "VOL red-only",
    "inc-only",
    "RAND20",
    "VOL18",
    "VOL36.5",
    "A = TSL0+EDGE2 1.5",
    "C = A+VOL21",
    "TSL0+MAX_IMPROVE 0",
    "TSL0+NOFLIP_HI",
    "K1 = TSL0+MAX_IMPROVE 0+NOFLIP_HI",
]

# Revisions 9-13 (lead, 20:28-20:44 UTC): explicit run IDs, R2 refit expanding WF.
EXPLICIT_CURRENT = {
    "A = TSL0+EDGE2 1.5": "20261107T202913430924Z-283e0ac760ad",
    "C = A+VOL21": "20261107T202913449699Z-f4362ab1a83e",
    "TSL0+MAX_IMPROVE 0": "20261107T203420243873Z-54d732f88709",
    "TSL0+NOFLIP_HI": "20261107T203702510241Z-f76ae8ee306f",
    "K1 = TSL0+MAX_IMPROVE 0+NOFLIP_HI": "20261107T203857195521Z-9384d1d9921f",
}

# Fixed-R1 runs live only in the collapsible historical section. The IDs are
# full paths from the report; resolving them through run folders keeps totals
# and provenance tied to the recorded fold outcomes.
HISTORY_RUNS = [
    ("HB5", "20261107T193230405380Z-56e89ae94031", "Referenční fixed-R1 baseline"),
    ("TSL0", "20261107T195628249786Z-b97c04caa0f2", "Předchozí TSL varianta"),
    ("TSL0+CAL0", "20261107T200006509819Z-b38a80e7a648", "Zisk se nepřenesl na refit"),
    ("TSL0+VOL21", "20261107T200914760734Z-bfdb92a2692a", "Fixed váhy; vývojová historie"),
    ("VOL18", "20261107T201043729251Z-72e5c9f7b4e1", "Citlivost prahu, fixed váhy"),
    ("VOL36.5", "20261107T201043729007Z-578727910e56", "Citlivost prahu, fixed váhy"),
]

DECISION_NOTES = {
    "HB5": "Matched refit baseline pro aktuální srovnání.",
    "TSL0": "Součet je výš než HB5, ale vlastní kritérium neprošlo: 2/5 výher a vyšší penalta.",
    "TSL0+VOL21": "Všech pět foldů kladných, 63 % přírůstku proti TSL0 leží ve dvou blocích F2.",
    "VOL red-only": "Nese 82 % souhrnného přírůstku; ve F4/F5 je výsledek proti TSL0 záporný.",
    "inc-only": "Menší samostatný přírůstek; užitečný rozklad směru efektu.",
    "RAND20": "Srovnatelný objem v součtu; VOL21 vede 5/5, ale F4/F5 nemají srovnatelný objem.",
    "VOL18": "Sousední práh také překonává TSL0; ověřuje citlivost nastavení.",
    "VOL36.5": "Sousední práh také překonává TSL0; stále jde o exponovaný train.",
    "A = TSL0+EDGE2 1.5": "Statické EDGE2 dá ~52 % zisku VOL21; Opus D: převážně škrcení účasti při spread≥2.",
    "C = A+VOL21": "Nejvyšší součet, ale C−A neprošlo out-of-discovery kritériem (revize 9); PK blok 2 záporný.",
    "TSL0+MAX_IMPROVE 0": "Placebo E PASS: Δ +25 026.89 vs medián +4 264; shoda objemu jen v součtu pěti foldů. Post-hoc vývojová evidence.",
    "TSL0+NOFLIP_HI": "Test Opus B nerozhodný; placebo E MATCHING_INVALID (objem +10.43 % nad cílem). Mechanismus nepotvrzen.",
    "K1 = TSL0+MAX_IMPROVE 0+NOFLIP_HI": "Revize 13 prošla; placebo E MATCHING_INVALID (redukční objem +13.07 %). K1 nepotvrzené. A1 100/150 kalibračních foldů; testovací seedy neběžely.",
}

# Keep displayed graph notes focused on the current R2-refit read. Fixed-R1
# headline PnL is collected in HISTORY_RUNS instead of being mixed into nodes.
OBSERVATION_OVERRIDES = {
    "M0": "Ztrátová okna se shodují mezi původními a refit vahami: F2 a F3 jsou ztrátové, F4 a F5 ziskové. Kontinuální účet a WF reset nejsou párový test; výsledky s fixed R1 vahami jsou oddělené v historii.",
    "F1": "R2 OOS R² HB25-R1: −0.8 až +2.7 %, nejvyšší ve ztrátových foldech. Nulové forecastové chování bylo horší v 5/5; to měří marginální hodnotu forecast-závislého chování, ale nevylučuje chybnou predikci jako částečný zdroj ztrát.",
    "T1": "Take fills mají kladné 1s/5s markouty; TSL0 po refitu zlepšuje baseline. Markout je diagnostika fillů, ne výsledek celé politiky. Fixed-R1 část srovnání je v historii.",
    "H8": "HB8 a jeho U/R varianty na R2 neukázaly přenositelné zlepšení proti tehdejší fixed-R1 baseline. Číselný fixed-R1 kontext je oddělen v historii.",
    "H8-U": "U-only varianta nepodpořila přenositelnost R1 blendu na R2; její fixed-R1 PnL patří do historie.",
    "H8-R": "R-only varianta nepodpořila přínos expertní admission na R2; její fixed-R1 PnL patří do historie.",
    "H8-T": "Rozdíl thresholdu .9 oproti .85 nepodpořil přínos na R2; fixed-R1 součty patří do historie.",
    "S2": "Flags-off varianta HB8 odpovídá HB5 v krátké kontrole na foldu 2. Fixed-R1 číselný kontext je oddělen v historii.",
    "E1": "EDGE_RED=0 nepřinesl přesvědčivé zlepšení: nejhorší fold se zhoršil a objem narostl. Fixed-R1 součet je oddělen v historii.",
    "D1": "Hloubka 1 byla blízko parity; hloubka 0 výrazně zhoršila výsledek. Záporný markout fillu sám o sobě nedokazuje ztrátovou komponentu celé politiky. Fixed-R1 součty jsou v historii.",
    "G1": "Na fixed vahách bylo vypnutí všech V gates lepší než G; obě částky patří do historie fixed-R1.",
    "Z1": "Omezení velikosti objednávky nedalo přesvědčivý výsledek; mírné škálování přidalo jen malý součet za cenu vyšší penalizace. Jde o fixed-R1 historickou větev.",
    "V1": "S refitem má TSL0+VOL21 součet 75 271.16 (+43 773.64 proti TSL0); všech pět foldů je kladných. Zisk je soustředěný hlavně ve F2/F3, kde vznikla hypotéza, proto výsledek zůstává discovery evidence.",
}

STATUS_LABELS = {
    "supported": "podporováno",
    "refuted": "vyvráceno",
    "inconclusive": "nejisté",
    "open": "otevřeno",
    "done": "hotovo",
}


def fail(message: str) -> None:
    raise ValueError(message)


def resolve_run_ref(reference: str, runs_dir: Path) -> str:
    reference = reference.strip().strip("`)")
    candidates = [p.name for p in runs_dir.iterdir() if p.is_dir()]
    exact = [name for name in candidates if name == reference]
    if len(exact) == 1:
        return exact[0]
    suffix = reference.removeprefix("…")
    matches = [name for name in candidates if name.endswith(suffix)]
    if len(matches) != 1:
        fail(f"Run reference {reference!r} resolved to {len(matches)} folders in {runs_dir}")
    return matches[0]


def refs_in(line: str) -> list[str]:
    return RUN_REF_RE.findall(line)


def get_current_run_refs(graph: dict[str, Any], readme_text: str) -> dict[str, str]:
    benchmark = graph.get("benchmark", {})
    result: dict[str, str] = {}
    for label in ("HB5", "TSL0", "TSL0+VOL21"):
        entry = benchmark.get(label)
        if not isinstance(entry, list) or not entry or not isinstance(entry[0], str):
            fail(f"graph.json benchmark is missing current reference {label!r}")
        result[label] = entry[0]

    scope_marker = "## Změna scope (2026-11-07 20:25 UTC"
    marker_pos = readme_text.find(scope_marker)
    if marker_pos < 0:
        fail("README.md has no 20:25 UTC R2-refit scope marker; refusing to mix old results")
    current_report = readme_text[marker_pos:]
    lines = current_report.splitlines()

    rand_lines = [line for line in lines if "RAND20" in line and "refit" in line and refs_in(line)]
    rand_line = rand_lines[-1] if rand_lines else None
    if not rand_line:
        fail("Could not locate the post-scope RAND20 refit run in README.md")
    result["RAND20"] = refs_in(rand_line)[0]

    side_lines = [
        line for line in lines
        if "VOL jen na straně" in line and "snižuje inventory" in line and len(refs_in(line)) >= 2
    ]
    side_line = side_lines[-1] if side_lines else None
    if not side_line:
        fail("Could not locate the post-scope red-only/inc-only refit runs in README.md")
    side_refs = refs_in(side_line)
    result["VOL red-only"] = side_refs[0]
    result["inc-only"] = side_refs[1]

    # The two sensitivity thresholds were measured just before the 20:25
    # scope marker, but the report explicitly records both fixed and refit
    # runs. Select only the refit reference from those paired results.
    for label in ("VOL18", "VOL36.5"):
        current_lines = [line for line in lines if f"{label} fixed" in line and "refit" in line]
        historical_lines = [line for line in readme_text.splitlines() if f"{label} fixed" in line and "refit" in line]
        line = (current_lines or historical_lines)[-1] if (current_lines or historical_lines) else None
        if not line:
            fail(f"Could not locate the post-scope {label} sensitivity line in README.md")
        segment = line[line.find(label) :]
        match = re.search(r"refit\s+[+−-]?[\d,.]+\s+\((?:`)?([^`)`]+)", segment)
        if not match:
            fail(f"Could not read the refit run reference for {label} from README.md")
        result[label] = match.group(1)

    result.update(EXPLICIT_CURRENT)
    missing = [label for label in CURRENT_ORDER if label not in result]
    if missing:
        fail(f"Missing current benchmark refs: {', '.join(missing)}")
    return result


def load_run(run_ref: str, runs_dir: Path) -> dict[str, Any]:
    run_id = resolve_run_ref(run_ref, runs_dir)
    fold_root = runs_dir / run_id / "folds"
    folds: list[dict[str, Any]] = []
    for fold_dir in sorted(fold_root.iterdir(), key=lambda p: int(p.name)):
        outcome_path = fold_dir / "outcome.json"
        if not outcome_path.is_file():
            continue
        outcome = json.loads(outcome_path.read_text(encoding="utf-8"))
        metrics = outcome.get("metrics", {})
        if "pnl" not in metrics:
            fail(f"Missing metrics.pnl in {outcome_path}")
        folds.append(
            {
                "fold": int(outcome.get("fold", fold_dir.name)),
                "pnl": float(metrics["pnl"]),
                "status": str(outcome.get("status", "unknown")),
            }
        )
    if len(folds) != 5 or [fold["fold"] for fold in folds] != [1, 2, 3, 4, 5]:
        fail(f"Expected five completed fold outcomes for {run_id}, got {len(folds)}")
    if any(fold["status"] != "completed" for fold in folds):
        fail(f"Run {run_id} has an incomplete fold")
    return {"run_id": run_id, "folds": folds, "total": sum(f["pnl"] for f in folds)}


def classify_status(raw: str) -> str:
    value = raw.lower()
    if "refut" in value:
        return "refuted"
    if "support" in value or "passed" in value or "prošlo" in value:
        return "supported"
    if "open" in value or "running" in value:
        return "open"
    if "done" in value or value.strip() == "refined":
        return "done"
    return "inconclusive"


def display_observation(node: dict[str, Any]) -> str:
    return OBSERVATION_OVERRIDES.get(node["id"], str(node.get("observation") or "Bez zaznamenaného pozorování."))


def fmt(value: float, signed: bool = False) -> str:
    value = round(value + 0.0, 2)
    text = f"{abs(value):,.2f}".replace(",", "\u202f")
    if value < 0:
        return "−" + text
    if signed and value > 0:
        return "+" + text
    return text


def wrap_text(text: str, max_chars: int, max_lines: int = 3) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if len(candidate) <= max_chars or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;:—") + "…"
    return lines


def graph_svg(graph: dict[str, Any]) -> str:
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    if not nodes:
        fail("graph.json has no nodes")
    node_ids = [node["id"] for node in nodes]
    index = {node_id: idx for idx, node_id in enumerate(node_ids)}
    outgoing = {node_id: [] for node_id in node_ids}
    incoming = {node_id: [] for node_id in node_ids}
    indegree = {node_id: 0 for node_id in node_ids}
    for source, target in edges:
        if source not in index or target not in index:
            continue
        outgoing[source].append(target)
        incoming[target].append(source)
        indegree[target] += 1

    queue = [node_id for node_id in node_ids if indegree[node_id] == 0]
    queue.sort(key=index.get)
    order: list[str] = []
    while queue:
        node_id = queue.pop(0)
        order.append(node_id)
        for target in outgoing[node_id]:
            indegree[target] -= 1
            if indegree[target] == 0:
                queue.append(target)
                queue.sort(key=index.get)

    rank = {node_id: 0 for node_id in node_ids}
    if len(order) == len(node_ids):
        for node_id in order:
            for target in outgoing[node_id]:
                rank[target] = max(rank[target], rank[node_id] + 1)
    else:
        # Defensive fallback: retain the graph, but lay a cyclic component out
        # by source order so no node vanishes from the HTML.
        for idx, node_id in enumerate(node_ids):
            rank[node_id] = min(idx // 4, 5)

    layers: dict[int, list[str]] = {}
    for node_id in node_ids:
        layers.setdefault(rank[node_id], []).append(node_id)
    slots = {node_id: idx for items in layers.values() for idx, node_id in enumerate(items)}
    max_rank = max(layers)
    for _ in range(4):
        for layer in range(1, max_rank + 1):
            if layer not in layers:
                continue
            layers[layer].sort(
                key=lambda node_id: (
                    sum(slots[parent] for parent in incoming[node_id] if rank[parent] < layer)
                    / max(1, sum(1 for parent in incoming[node_id] if rank[parent] < layer)),
                    index[node_id],
                )
            )
            for slot, node_id in enumerate(layers[layer]):
                slots[node_id] = slot
        for layer in range(max_rank - 1, -1, -1):
            if layer not in layers:
                continue
            layers[layer].sort(
                key=lambda node_id: (
                    sum(slots[child] for child in outgoing[node_id] if rank[child] > layer)
                    / max(1, sum(1 for child in outgoing[node_id] if rank[child] > layer)),
                    index[node_id],
                )
            )
            for slot, node_id in enumerate(layers[layer]):
                slots[node_id] = slot

    card_w, card_h, col_step, row_step = 228, 118, 250, 140
    margin_x, margin_y = 26, 24
    positions: dict[str, tuple[int, int]] = {}
    for layer, layer_nodes in layers.items():
        for slot, node_id in enumerate(layer_nodes):
            positions[node_id] = (margin_x + slot * col_step, margin_y + layer * row_step)
    max_layer_size = max(len(v) for v in layers.values())
    canvas_w = margin_x * 2 + (max_layer_size - 1) * col_step + card_w
    canvas_h = margin_y * 2 + max_rank * row_step + card_h

    parts = [
        f'<svg class="hypothesis-graph" viewBox="0 0 {canvas_w} {canvas_h}" role="img" aria-label="Graf hypotéz R2">',
        "<defs><marker id=\"arrow\" markerWidth=\"8\" markerHeight=\"8\" refX=\"7\" refY=\"4\" orient=\"auto\"><path class=\"arrow-head\" d=\"M0,0 L8,4 L0,8 z\"/></marker></defs>",
        '<g class="edges">',
    ]
    for source, target in edges:
        if source not in positions or target not in positions:
            continue
        sx, sy = positions[source]
        tx, ty = positions[target]
        start_x, start_y = sx + card_w / 2, sy + card_h
        end_x, end_y = tx + card_w / 2, ty
        bend = max(28, (end_y - start_y) * 0.43)
        parts.append(
            f'<path class="edge" data-from="{html.escape(source)}" data-to="{html.escape(target)}" '
            f'd="M {start_x:.1f} {start_y:.1f} C {start_x:.1f} {start_y + bend:.1f}, '
            f'{end_x:.1f} {end_y - bend:.1f}, {end_x:.1f} {end_y:.1f}" marker-end="url(#arrow)"/>'
        )
    parts.append("</g><g class=\"nodes\">")
    for node in nodes:
        node_id = str(node["id"])
        x, y = positions[node_id]
        kind = str(node.get("kind", "hypothesis"))
        status = classify_status(str(node.get("status", "")))
        title = str(node.get("title", node_id))
        lines = wrap_text(title, 28, 3)
        title_lines = "".join(
            f'<tspan x="{x + 16}" dy="{0 if idx == 0 else 15}">{html.escape(line)}</tspan>'
            for idx, line in enumerate(lines)
        )
        icon_x, icon_y = x + 18, y + 20
        if kind == "measurement":
            icon = f'<rect class="kind-mark" x="{icon_x - 7}" y="{icon_y - 7}" width="14" height="14" rx="1"/>'
        elif kind == "idea":
            icon = f'<polygon class="kind-mark" points="{icon_x},{icon_y - 9} {icon_x + 9},{icon_y} {icon_x},{icon_y + 9} {icon_x - 9},{icon_y}"/>'
        elif kind == "debug":
            icon = f'<polygon class="kind-mark" points="{icon_x - 7},{icon_y - 4} {icon_x},{icon_y - 9} {icon_x + 7},{icon_y - 4} {icon_x + 7},{icon_y + 4} {icon_x},{icon_y + 9} {icon_x - 7},{icon_y + 4}"/>'
        else:
            icon = f'<circle class="kind-mark" cx="{icon_x}" cy="{icon_y}" r="8"/>'
        kind_label = {"hypothesis": "hypotéza", "measurement": "měření", "idea": "nápad", "debug": "debug"}.get(kind, kind)
        parts.append(
            f'<g class="graph-node status-{status}" data-id="{html.escape(node_id)}" data-kind="{html.escape(kind)}" '
            f'data-status="{status}" tabindex="0" role="button" aria-label="{html.escape(node_id + ": " + title)}">'
            f'<rect class="node-card" x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="12"/>'
            f'<rect class="node-accent" x="{x}" y="{y + 12}" width="4" height="{card_h - 24}" rx="2"/>'
            f'{icon}<text class="node-id" x="{x + 34}" y="{y + 24}">{html.escape(node_id)}</text>'
            f'<text class="node-kind" x="{x + card_w - 12}" y="{y + 24}" text-anchor="end">{html.escape(kind_label)}</text>'
            f'<text class="node-title" x="{x + 16}" y="{y + 48}">{title_lines}</text>'
            f'<text class="node-status" x="{x + 16}" y="{y + card_h - 12}">{html.escape(STATUS_LABELS[status])}</text>'
            "</g>"
        )
    parts.append("</g></svg>")
    return "".join(parts)


def graph_payload(graph: dict[str, Any]) -> dict[str, Any]:
    clean_nodes = []
    for node in graph.get("nodes", []):
        clean_nodes.append(
            {
                "id": node.get("id", ""),
                "kind": node.get("kind", "hypothesis"),
                "title": node.get("title", ""),
                "status": classify_status(str(node.get("status", ""))),
                "statusRaw": node.get("status", ""),
                "observation": display_observation(node),
                "evidence": node.get("evidence", []),
                "next": node.get("next", ""),
            }
        )
    return {"nodes": clean_nodes, "edges": graph.get("edges", [])}


def render_benchmark(rows: list[dict[str, Any]], baseline: float, tsl0_folds: list[float]) -> str:
    rendered = []
    for row in rows:
        fold_values = [fold["pnl"] for fold in row["folds"]]
        wins = sum(fold > ref for fold, ref in zip(fold_values, tsl0_folds))
        if row["label"] == "TSL0":
            wins_text = "ref."
        else:
            wins_text = f"{wins}/5"
        fold_cells = "".join(
            f'<td class="fold {"positive" if fold >= 0 else "negative"}" title="Fold {idx}: {fmt(fold)}">'
            f'<span>F{idx}</span><strong>{fmt(fold)}</strong></td>'
            for idx, fold in enumerate(fold_values, start=1)
        )
        delta_base = row["total"] - baseline
        delta_tsl = row["total"] - next(item["total"] for item in rows if item["label"] == "TSL0")
        details = (
            f'<details class="source-ref"><summary>run {html.escape(row["run_id"][-12:])}</summary>'
            f'<code>experiments/runs/{html.escape(row["run_id"])}/folds/&lt;k&gt;/outcome.json</code></details>'
        )
        rendered.append(
            f'<tr class="benchmark-row" data-label="{html.escape(row["label"])}">'
            f'<th scope="row"><span class="variant-name">{html.escape(row["label"])}</span>'
            f'<span class="decision-note">{html.escape(DECISION_NOTES[row["label"]])}</span>{details}</th>'
            f'<td class="numeric total">{fmt(row["total"])}</td>'
            f'<td class="numeric delta {"up" if delta_base >= 0 else "down"}">{fmt(delta_base, True)}</td>'
            f'<td class="numeric paired">{wins_text}<small>vs TSL0</small></td>{fold_cells}</tr>'
        )
    return "\n".join(rendered)


def render_history(rows: list[dict[str, Any]]) -> str:
    parts = []
    for row in rows:
        folds = " · ".join(f"F{idx} {fmt(fold['pnl'])}" for idx, fold in enumerate(row["folds"], 1))
        parts.append(
            f'<tr><th scope="row">{html.escape(row["label"])}</th><td class="numeric">{fmt(row["total"])}</td>'
            f'<td>{html.escape(row["note"])}</td><td class="history-folds">{html.escape(folds)}</td>'
            f'<td><code>{html.escape(row["run_id"])}</code></td></tr>'
        )
    return "\n".join(parts)


def html_document(graph: dict[str, Any], current_rows: list[dict[str, Any]], history_rows: list[dict[str, Any]]) -> str:
    svg = graph_svg(graph)
    payload = json.dumps(graph_payload(graph), ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
    benchmark = graph.get("benchmark", {})
    protocol = html.escape(str(benchmark.get("protocol", "R2 expanding WF, 5 foldů")))
    updated = html.escape(str(graph.get("updated_utc", "")))
    base_total = next(row["total"] for row in current_rows if row["label"] == "HB5")
    lead = max(current_rows, key=lambda row: row["total"])
    lead_delta = lead["total"] - base_total
    positive_folds = sum(fold["pnl"] > 0 for fold in lead["folds"])
    benchmark_rows = render_benchmark(
        current_rows,
        base_total,
        [fold["pnl"] for fold in next(row["folds"] for row in current_rows if row["label"] == "TSL0")],
    )
    history_table = render_history(history_rows)

    return f'''<!doctype html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="author" content="Dominik Huml · gpt-6-luna · xhigh">
<title>R2 · Hypotézy a rozhodnutí</title>
<style>
:root {{ color-scheme: light; --bg:#f3f4f1; --surface:#fffefa; --surface-soft:#f5f6f3; --ink:#182630; --muted:#687680; --line:#dce2e0; --line-strong:#bdc9c8; --navy:#172b39; --navy-2:#244553; --accent:#bd6d45; --positive:#287b67; --negative:#b44f4b; --edge:#9caeae; --shadow:0 12px 32px rgba(22,43,57,.07); --supported:#16836b; --refuted:#ba514c; --inconclusive:#ad7828; --open:#688093; --done:#4b7195; }}
body[data-theme="dark"] {{ color-scheme:dark; --bg:#10181d; --surface:#172329; --surface-soft:#1c2b31; --ink:#edf2f0; --muted:#a3b0b4; --line:#2a3a40; --line-strong:#40545a; --navy:#101a20; --navy-2:#192b33; --accent:#e29a6f; --positive:#58b89c; --negative:#e17970; --edge:#62777b; --shadow:0 14px 38px rgba(0,0,0,.22); --supported:#4ab99d; --refuted:#e17970; --inconclusive:#e0ae57; --open:#92a9ba; --done:#88b0d6; }}
* {{ box-sizing:border-box; }}
html {{ scroll-behavior:smooth; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.48 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; }}
button,input {{ font:inherit; }}
.page {{ max-width:1540px; padding:28px clamp(16px,3vw,42px) 64px; margin:0 auto; }}
.topbar {{ display:flex; justify-content:space-between; align-items:center; gap:18px; margin-bottom:22px; }}
.brand {{ display:flex; align-items:center; gap:12px; color:var(--muted); font-size:12px; letter-spacing:.12em; text-transform:uppercase; font-weight:750; }}
.brand-mark {{ width:30px; height:30px; display:grid; place-items:center; border-radius:9px; background:var(--navy); color:#f2efe6; font-size:12px; letter-spacing:0; }}
.top-actions {{ display:flex; align-items:center; gap:9px; }}
.updated {{ color:var(--muted); font-size:12px; }}
.theme-toggle {{ background:var(--surface); color:var(--ink); border:1px solid var(--line); border-radius:999px; padding:8px 12px; cursor:pointer; }}
.hero {{ position:relative; overflow:hidden; display:grid; grid-template-columns:minmax(0,1.35fr) minmax(280px,.65fr); gap:32px; align-items:end; padding:clamp(24px,4vw,52px); border-radius:24px; background:linear-gradient(118deg,var(--navy),var(--navy-2)); color:#f3f1e9; box-shadow:var(--shadow); }}
.hero:after {{ content:""; position:absolute; width:430px; height:430px; border:1px solid rgba(241,233,211,.12); border-radius:50%; right:-130px; top:-260px; box-shadow:0 0 0 40px rgba(241,233,211,.035),0 0 0 85px rgba(241,233,211,.025); pointer-events:none; }}
.eyebrow {{ font-size:11px; letter-spacing:.14em; text-transform:uppercase; font-weight:750; color:#c8d2d1; }}
h1 {{ margin:10px 0 12px; max-width:760px; font-size:clamp(30px,4.4vw,58px); line-height:1.02; letter-spacing:-.045em; font-weight:670; }}
.hero-copy {{ max-width:720px; color:#ced7d4; }}
.hero-runline {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:22px; }}
.hero-pill {{ display:inline-flex; gap:7px; align-items:center; border:1px solid rgba(238,242,230,.2); background:rgba(255,255,255,.055); border-radius:999px; padding:7px 11px; color:#e5e9e1; font-size:12px; }}
.hero-pill b {{ color:#fff; font-weight:700; }}
.hero-score {{ position:relative; z-index:1; align-self:stretch; min-height:180px; display:flex; flex-direction:column; justify-content:space-between; padding:22px 24px; border:1px solid rgba(236,240,229,.17); border-radius:18px; background:rgba(9,21,27,.22); }}
.score-label {{ color:#c5cfcd; font-size:12px; letter-spacing:.08em; text-transform:uppercase; }}
.score-number {{ margin:6px 0 0; font-size:clamp(38px,5.3vw,66px); line-height:1; font-variant-numeric:tabular-nums; letter-spacing:-.055em; }}
.score-name {{ color:#f8f4ea; font-size:16px; font-weight:650; }}
.score-sub {{ display:flex; justify-content:space-between; gap:12px; color:#cfdbd8; font-size:12px; margin-top:12px; }}
.section {{ margin-top:34px; }}
.section-head {{ display:flex; justify-content:space-between; align-items:end; gap:16px; margin:0 0 14px; }}
.section-kicker {{ color:var(--accent); font-weight:760; font-size:11px; letter-spacing:.13em; text-transform:uppercase; }}
h2 {{ margin:4px 0 0; font-size:clamp(22px,2.5vw,31px); letter-spacing:-.03em; line-height:1.1; }}
.section-caption {{ color:var(--muted); font-size:12px; }}
.panel {{ background:var(--surface); border:1px solid var(--line); border-radius:18px; box-shadow:var(--shadow); }}
.table-wrap {{ overflow-x:auto; border-radius:18px; }}
.benchmark {{ width:100%; min-width:1180px; border-collapse:separate; border-spacing:0; }}
.benchmark thead th {{ padding:13px 11px; background:var(--surface-soft); color:var(--muted); border-bottom:1px solid var(--line); font-size:10px; letter-spacing:.09em; text-transform:uppercase; text-align:right; white-space:nowrap; }}
.benchmark thead th:first-child {{ position:sticky; left:0; z-index:2; min-width:245px; text-align:left; padding-left:18px; }}
.benchmark tbody th,.benchmark tbody td {{ padding:13px 11px; border-bottom:1px solid var(--line); vertical-align:middle; }}
.benchmark tbody tr:last-child th,.benchmark tbody tr:last-child td {{ border-bottom:0; }}
.benchmark tbody th {{ position:sticky; left:0; z-index:1; background:var(--surface); text-align:left; padding-left:18px; min-width:245px; }}
.benchmark tbody tr:hover th,.benchmark tbody tr:hover td {{ background:var(--surface-soft); }}
.variant-name {{ display:block; font-size:14px; font-weight:760; }}
.decision-note {{ display:block; max-width:235px; margin-top:3px; color:var(--muted); font-size:11px; font-weight:450; line-height:1.3; }}
.source-ref {{ margin-top:5px; color:var(--muted); font-size:10px; }}
.source-ref summary {{ cursor:pointer; width:max-content; }}
.source-ref code {{ display:block; max-width:250px; margin-top:4px; white-space:normal; overflow-wrap:anywhere; color:var(--muted); }}
.numeric {{ text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }}
.total {{ font-size:15px; font-weight:800; color:var(--ink); }}
.delta.up {{ color:var(--positive); font-weight:720; }}
.delta.down {{ color:var(--negative); font-weight:720; }}
.paired {{ font-weight:750; white-space:nowrap; }}
.paired small {{ display:block; color:var(--muted); font-size:9px; font-weight:500; }}
.fold {{ min-width:88px; text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }}
.fold span {{ display:block; margin-bottom:2px; color:var(--muted); font-size:9px; text-transform:uppercase; }}
.fold strong {{ font-size:12px; font-weight:700; }}
.fold.positive strong {{ color:var(--positive); }}
.fold.negative strong {{ color:var(--negative); }}
.table-foot {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px; padding:12px 18px; color:var(--muted); border-top:1px solid var(--line); font-size:11px; }}
.split-grid {{ display:grid; grid-template-columns:minmax(0,1fr); gap:16px; align-items:start; }}
.graph-panel {{ min-width:0; overflow:hidden; }}
.graph-toolbar {{ display:flex; justify-content:space-between; gap:14px; align-items:center; flex-wrap:wrap; padding:16px 18px; border-bottom:1px solid var(--line); }}
.graph-tools {{ display:flex; align-items:center; flex-wrap:wrap; gap:7px; }}
.search {{ width:min(250px,60vw); padding:9px 12px; border:1px solid var(--line-strong); border-radius:10px; background:var(--surface); color:var(--ink); outline:none; }}
.search:focus {{ border-color:var(--accent); box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 17%,transparent); }}
.filter-button {{ padding:7px 10px; border:1px solid var(--line); border-radius:999px; background:var(--surface); color:var(--muted); font-size:11px; cursor:pointer; }}
.filter-button[aria-pressed="true"] {{ border-color:var(--line-strong); color:var(--ink); background:var(--surface-soft); }}
.kind-legend {{ display:flex; gap:13px; flex-wrap:wrap; padding:12px 18px 4px; color:var(--muted); font-size:10px; }}
.kind-key {{ display:inline-flex; align-items:center; gap:6px; }}
.kind-shape-key {{ display:inline-block; width:10px; height:10px; border:2px solid var(--muted); }}
.kind-shape-key.hypothesis {{ border-radius:50%; }}
.kind-shape-key.measurement {{ border-radius:1px; }}
.kind-shape-key.idea {{ transform:rotate(45deg) scale(.78); }}
.kind-shape-key.debug {{ clip-path:polygon(25% 0,75% 0,100% 25%,100% 75%,75% 100%,25% 100%,0 75%,0 25%); }}
.graph-scroll {{ max-height:790px; overflow:auto; padding:14px 10px 20px; scrollbar-color:var(--line-strong) transparent; }}
.hypothesis-graph {{ display:block; width:100%; height:auto; min-width:980px; overflow:visible; }}
.edge {{ fill:none; stroke:var(--edge); stroke-width:1.2; opacity:.7; }}
.arrow-head {{ fill:var(--edge); }}
.node-card {{ fill:var(--surface); stroke:var(--line-strong); stroke-width:1.2; transition:stroke .15s,filter .15s; }}
.graph-node {{ cursor:pointer; outline:none; transition:opacity .16s; }}
.graph-node:hover .node-card,.graph-node:focus .node-card,.graph-node.selected .node-card {{ stroke:var(--accent); stroke-width:2; filter:drop-shadow(0 4px 7px rgba(20,30,35,.11)); }}
.node-accent {{ fill:currentColor; }}
.kind-mark {{ fill:var(--surface); stroke:currentColor; stroke-width:2; }}
.node-id {{ fill:var(--ink); font-size:10px; font-weight:800; letter-spacing:.06em; }}
.node-kind {{ fill:var(--muted); font-size:9px; }}
.node-title {{ fill:var(--ink); font-size:11px; font-weight:650; }}
.node-status {{ fill:currentColor; font-size:9px; font-weight:750; letter-spacing:.02em; }}
.status-supported {{ color:var(--supported); }} .status-refuted {{ color:var(--refuted); }} .status-inconclusive {{ color:var(--inconclusive); }} .status-open {{ color:var(--open); }} .status-done {{ color:var(--done); }}
.graph-node.filtered {{ opacity:.1; pointer-events:none; }}
.edge.filtered {{ opacity:.07; }}
.detail-panel {{ position:static; padding:21px; }}
.detail-top {{ display:flex; justify-content:space-between; gap:10px; align-items:center; }}
.detail-id {{ color:var(--accent); font-size:12px; font-weight:800; letter-spacing:.1em; }}
.status-badge {{ border-radius:999px; padding:5px 9px; font-size:10px; font-weight:750; background:var(--surface-soft); color:var(--muted); }}
.detail-panel h3 {{ margin:12px 0 10px; font-size:20px; line-height:1.2; letter-spacing:-.025em; }}
.detail-kind {{ color:var(--muted); font-size:11px; }}
.detail-label {{ margin:21px 0 6px; color:var(--muted); font-size:10px; letter-spacing:.1em; font-weight:760; text-transform:uppercase; }}
.detail-observation {{ white-space:pre-wrap; }}
.evidence-list {{ padding-left:18px; margin:8px 0 0; }}
.evidence-list li {{ margin:7px 0; color:var(--muted); font-size:11px; }}
.evidence-list code {{ color:var(--ink); overflow-wrap:anywhere; white-space:normal; font-size:10px; }}
.next-step {{ padding:11px 12px; border-left:3px solid var(--accent); background:var(--surface-soft); border-radius:0 9px 9px 0; font-size:12px; }}
.detail-empty {{ color:var(--muted); }}
.limit-grid {{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:11px; }}
.limit-card {{ padding:17px; }}
.limit-index {{ color:var(--accent); font-size:10px; font-weight:800; letter-spacing:.12em; }}
.limit-card h3 {{ margin:8px 0 6px; font-size:14px; }}
.limit-card p {{ margin:0; color:var(--muted); font-size:12px; }}
.history {{ overflow:hidden; }}
.history summary {{ list-style:none; cursor:pointer; padding:20px 22px; display:flex; align-items:center; justify-content:space-between; gap:16px; font-size:17px; font-weight:740; }}
.history summary::-webkit-details-marker {{ display:none; }}
.history summary:after {{ content:"＋"; color:var(--accent); font-size:20px; }}
.history[open] summary:after {{ content:"−"; }}
.history-body {{ padding:0 18px 18px; }}
.history-note {{ margin:0 0 13px; color:var(--muted); font-size:12px; }}
.history-table {{ width:100%; border-collapse:collapse; min-width:760px; font-size:12px; }}
.history-table th,.history-table td {{ padding:10px 9px; border-top:1px solid var(--line); text-align:left; vertical-align:top; }}
.history-table th {{ font-weight:700; }}
.history-folds {{ white-space:nowrap; color:var(--muted); font-variant-numeric:tabular-nums; }}
.history-table code {{ font-size:10px; overflow-wrap:anywhere; }}
.footer {{ margin-top:32px; display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; color:var(--muted); font-size:11px; }}
.footer strong {{ color:var(--ink); }}
@media (max-width:1080px) {{ .split-grid {{ grid-template-columns:1fr; }} .detail-panel {{ position:static; }} .limit-grid {{ grid-template-columns:repeat(2,minmax(0,1fr)); }} }}
@media (max-width:720px) {{ .page {{ padding-top:15px; }} .topbar {{ align-items:flex-start; }} .updated {{ display:none; }} .hero {{ grid-template-columns:1fr; padding:24px; gap:18px; }} .hero-score {{ min-height:160px; }} .section-head {{ align-items:flex-start; flex-direction:column; }} .limit-grid {{ grid-template-columns:1fr; }} .graph-toolbar {{ align-items:flex-start; }} .graph-tools {{ width:100%; }} .search {{ flex:1; width:auto; }} }}
@media (prefers-reduced-motion:reduce) {{ html {{ scroll-behavior:auto; }} *,*:before,*:after {{ transition:none !important; }} }}
</style>
</head>
<body data-theme="light">
<main class="page">
  <header class="topbar">
    <div class="brand"><span class="brand-mark">R2</span><span>Výzkumný přehled · information-first</span></div>
    <div class="top-actions"><span class="updated">Aktualizace grafu {updated}</span><button class="theme-toggle" id="theme-toggle" type="button" aria-label="Přepnout téma">Tmavý režim</button></div>
  </header>

  <section class="hero" aria-labelledby="page-title">
    <div>
      <div class="eyebrow">Vývojový benchmark · žádné holdout potvrzení</div>
      <h1 id="page-title">Hypotézy, které mění rozhodnutí.</h1>
      <div class="hero-copy">Živý graf evidence a srovnání R2 refit variant. Nejlepší aktuální výsledek je vývojový signál na exponovaném train; do potvrzení mimo discovery z něj nedělejme závěr.</div>
      <div class="hero-runline"><span class="hero-pill"><b>Režim</b> R2 train · expanding WF</span><span class="hero-pill"><b>Fit</b> hb25-ols-v1</span><span class="hero-pill"><b>Plán</b> 5 foldů · init 0.375</span></div>
    </div>
    <div class="hero-score">
      <div><div class="score-label">Nejvyšší součet · R2 refit</div><div class="score-number">{fmt(lead["total"])}</div></div>
      <div><div class="score-name">{html.escape(lead["label"])}</div><div class="score-sub"><span>{fmt(lead_delta, True)} proti HB5</span><span>{positive_folds}/5 foldů kladných</span></div></div>
    </div>
  </section>

  <section class="section" aria-labelledby="benchmark-title">
    <div class="section-head"><div><div class="section-kicker">Aktuální srovnání</div><h2 id="benchmark-title">R2 refit · rozhodovací tabulka</h2></div><div class="section-caption">Všechny varianty: {protocol}</div></div>
    <div class="panel table-wrap"><table class="benchmark"><thead><tr><th scope="col">Varianta / výklad</th><th scope="col">Součet PnL</th><th scope="col">Δ vs HB5</th><th scope="col">Párové výhry</th><th scope="col">Fold 1</th><th scope="col">Fold 2</th><th scope="col">Fold 3</th><th scope="col">Fold 4</th><th scope="col">Fold 5</th></tr></thead><tbody>{benchmark_rows}</tbody></table><div class="table-foot"><span>Párové výhry porovnávají jednotlivé foldy s TSL0 refit; zelená/červená čísla označují PnL foldů nad/pod nulou.</span><span>Součty a foldy načteny z `outcome.json`</span></div></div>
  </section>

  <section class="section" aria-labelledby="graph-title">
    <div class="section-head"><div><div class="section-kicker">Proč tomu věříme</div><h2 id="graph-title">Graf hypotéz a evidence</h2></div><div class="section-caption">Klikni na uzel pro pozorování, cestu k důkazům a další krok.</div></div>
    <div class="split-grid">
      <div class="panel graph-panel">
        <div class="graph-toolbar"><div class="graph-tools"><input id="node-search" class="search" type="search" placeholder="Najít uzel nebo téma…" aria-label="Hledat v grafu"><button class="filter-button" data-filter="all" aria-pressed="true">Všechny statusy</button>{''.join(f'<button class="filter-button" data-filter="{key}" aria-pressed="false">{label}</button>' for key, label in STATUS_LABELS.items())}</div></div>
        <div class="kind-legend"><span class="kind-key"><i class="kind-shape-key hypothesis"></i>hypotéza</span><span class="kind-key"><i class="kind-shape-key measurement"></i>měření</span><span class="kind-key"><i class="kind-shape-key idea"></i>nápad</span><span class="kind-key"><i class="kind-shape-key debug"></i>debug</span><span>Barva uzlu = status</span></div>
        <div class="graph-scroll">{svg}</div>
      </div>
      <aside class="panel detail-panel" id="node-detail" aria-live="polite"><div class="detail-empty">Vyber uzel v grafu. Stavy jsou sjednocené na podporováno, vyvráceno, nejisté, otevřeno a hotovo.</div></aside>
    </div>
  </section>

  <section class="section" aria-labelledby="limits-title">
    <div class="section-head"><div><div class="section-kicker">Jak číst výsledky</div><h2 id="limits-title">Omezení a slepá místa</h2></div><div class="section-caption">Výsledky slouží k prioritizaci dalších testů.</div></div>
    <div class="limit-grid">
      <article class="panel limit-card"><div class="limit-index">01 / VÝBĚR</div><h3>Discovery bias F1–F3</h3><p>Hypotéza VOL vznikla po prohlédnutí F1–F3. Dva sousední 60s bloky ve F2 tvoří 63 % jejího náskoku; ve F4/F5 je VOL21 proti TSL0 přibližně −865.</p></article>
      <article class="panel limit-card"><div class="limit-index">02 / MNOHO POKUSŮ</div><h3>Exponovaná vývojová páska</h3><p>Audit F ještě před finálními placeby zahrnul asi 77 vyhodnocení a 46 politik. PK prefix ovlivnil výběr K1. Placebo K1 pak nesplnilo matching; A1 zůstává neúplné.</p></article>
      <article class="panel limit-card"><div class="limit-index">03 / EXPOZICE</div><h3>R2 train je odkrytý</h3><p>Train byl opakovaně prohlížen a použit pro výběr. Nejde o uzavřený holdout; F4 prošel část kontroly, F5 ne.</p></article>
      <article class="panel limit-card"><div class="limit-index">04 / METRIKA</div><h3>Markout ≠ PnL</h3><p>Markout popisuje krátký pohyb po fillu. Nezachycuje sám o sobě celý výsledek politiky, inventory ani penalizaci.</p></article>
    </div>
  </section>

  <section class="section" aria-labelledby="history-title">
    <details class="panel history"><summary id="history-title">Historie (fixed R1 váhy)<span class="section-caption">Oddělené předchozí výsledky · nerozmíchat s aktuálním refit benchmarkem</span></summary><div class="history-body"><p class="history-note">Tyto běhy používají historické R1 váhy, nikoli aktuální `hb25-ols-v1` refit. Jsou zde jen pro návaznost výzkumu.</p><div class="table-wrap"><table class="history-table"><thead><tr><th scope="col">Varianta</th><th scope="col">Součet PnL</th><th scope="col">Kontext</th><th scope="col">Foldy</th><th scope="col">Run</th></tr></thead><tbody>{history_table}</tbody></table></div></div></details>
  </section>

  <footer class="footer"><span>Zdroj: graph.json, README.md a uložené outcome.json záznamy · offline HTML bez externích závislostí</span><span><strong>Vizualizace / ingest</strong> · Dominik Huml / gpt-6-luna / xhigh; aktualizace auditu gpt-6.1-sol / high</span></footer>
</main>
<script id="graph-data" type="application/json">{payload}</script>
<script>
(() => {{
  const graphData = JSON.parse(document.getElementById('graph-data').textContent);
  const labels = {{supported:'podporováno', refuted:'vyvráceno', inconclusive:'nejisté', open:'otevřeno', done:'hotovo'}};
  const kinds = {{hypothesis:'hypotéza', measurement:'měření', idea:'nápad', debug:'debug'}};
  const byId = new Map(graphData.nodes.map(node => [node.id, node]));
  const detail = document.getElementById('node-detail');
  const cards = [...document.querySelectorAll('.graph-node')];
  const edges = [...document.querySelectorAll('.edge')];
  const search = document.getElementById('node-search');
  let activeStatus = 'all';

  function selectNode(id) {{
    const node = byId.get(id);
    if (!node) return;
    cards.forEach(card => card.classList.toggle('selected', card.dataset.id === id));
    detail.innerHTML = '';
    const top = document.createElement('div'); top.className = 'detail-top';
    const nodeId = document.createElement('span'); nodeId.className = 'detail-id'; nodeId.textContent = node.id;
    const badge = document.createElement('span'); badge.className = 'status-badge status-' + node.status; badge.textContent = labels[node.status] || node.status;
    top.append(nodeId, badge);
    const title = document.createElement('h3'); title.textContent = node.title;
    const kind = document.createElement('div'); kind.className = 'detail-kind'; kind.textContent = (kinds[node.kind] || node.kind) + ' · zdrojový status: ' + node.statusRaw;
    const obsLabel = document.createElement('div'); obsLabel.className = 'detail-label'; obsLabel.textContent = 'Pozorování';
    const obs = document.createElement('div'); obs.className = 'detail-observation'; obs.textContent = node.observation || 'Bez zaznamenaného pozorování.';
    detail.append(top, title, kind, obsLabel, obs);
    const evLabel = document.createElement('div'); evLabel.className = 'detail-label'; evLabel.textContent = 'Evidence · cesty'; detail.append(evLabel);
    if (node.evidence && node.evidence.length) {{
      const list = document.createElement('ul'); list.className = 'evidence-list';
      node.evidence.forEach(path => {{ const li = document.createElement('li'); const code = document.createElement('code'); code.textContent = path; li.append(code); list.append(li); }});
      detail.append(list);
    }} else {{ const empty = document.createElement('div'); empty.className = 'detail-kind'; empty.textContent = 'Bez připojené cesty.'; detail.append(empty); }}
    if (node.next) {{ const nextLabel = document.createElement('div'); nextLabel.className = 'detail-label'; nextLabel.textContent = 'Další krok'; const next = document.createElement('div'); next.className = 'next-step'; next.textContent = node.next; detail.append(nextLabel, next); }}
  }}

  function applyFilters() {{
    const query = search.value.trim().toLocaleLowerCase('cs');
    const visible = new Set();
    cards.forEach(card => {{
      const node = byId.get(card.dataset.id);
      const haystack = [node.id, node.title, node.observation, ...(node.evidence || [])].join(' ').toLocaleLowerCase('cs');
      const matches = (activeStatus === 'all' || node.status === activeStatus) && (!query || haystack.includes(query));
      card.classList.toggle('filtered', !matches);
      if (matches) visible.add(node.id);
    }});
    edges.forEach(edge => edge.classList.toggle('filtered', !visible.has(edge.dataset.from) || !visible.has(edge.dataset.to)));
  }}

  cards.forEach(card => {{
    card.addEventListener('click', () => selectNode(card.dataset.id));
    card.addEventListener('keydown', event => {{ if (event.key === 'Enter' || event.key === ' ') {{ event.preventDefault(); selectNode(card.dataset.id); }} }});
  }});
  document.querySelectorAll('.filter-button').forEach(button => button.addEventListener('click', () => {{
    activeStatus = button.dataset.filter;
    document.querySelectorAll('.filter-button').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    applyFilters();
  }}));
  search.addEventListener('input', applyFilters);
  document.getElementById('theme-toggle').addEventListener('click', event => {{
    const dark = document.body.dataset.theme !== 'dark';
    document.body.dataset.theme = dark ? 'dark' : 'light';
    event.currentTarget.textContent = dark ? 'Světlý režim' : 'Tmavý režim';
  }});
  if (graphData.nodes.length) selectNode(graphData.nodes[0].id);
}})();
</script>
</body>
</html>
'''


def build(source_root: Path, output: Path) -> None:
    graph_path = source_root / GRAPH_RELATIVE
    readme_path = source_root / README_RELATIVE
    runs_dir = source_root / "experiments/runs"
    graph = json.loads(graph_path.read_text(encoding="utf-8"))
    readme_text = readme_path.read_text(encoding="utf-8")
    refs = get_current_run_refs(graph, readme_text)
    current_rows = []
    for label in CURRENT_ORDER:
        run = load_run(refs[label], runs_dir)
        current_rows.append({"label": label, **run})

    graph_benchmark = graph.get("benchmark", {})
    for label in ("HB5", "TSL0", "TSL0+VOL21"):
        expected = float(graph_benchmark[label][1])
        actual = next(row["total"] for row in current_rows if row["label"] == label)
        if abs(expected - actual) > 0.011:
            fail(f"graph.json total for {label} ({expected}) does not match fold outcomes ({actual})")

    history_rows = []
    for label, ref, note in HISTORY_RUNS:
        history_rows.append({"label": label, "note": note, **load_run(ref, runs_dir)})

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html_document(graph, current_rows, history_rows), encoding="utf-8")
    print(f"Wrote {output}")
    print(f"Current runs: {len(current_rows)} · graph nodes: {len(graph.get('nodes', []))} · historical fixed-R1 runs: {len(history_rows)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=SOURCE_ROOT_DEFAULT, help="Read-only research checkout L")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().with_name("graph.html"))
    args = parser.parse_args()
    try:
        build(args.source_root.resolve(), args.output.resolve())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"build_graph_html: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
