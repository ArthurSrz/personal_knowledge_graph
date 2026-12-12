"""Graph types over time: which kind of graph is the vault at each commit, and when does it change kind?

    python3 scripts/graph_types.py            # whole history -> stats/graph_types.{json,md,png}
    python3 scripts/graph_types.py --step 5

One indicator per row of the table in daily/2026-12-12 (section 3). Each indicator has a
conventional threshold that splits the history into regimes; a regime change must persist
PERSIST states to count (no flicker), and states where graph/ was wiped are ignored.
"""
import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from memory_events import HIERARCHY, SEED, STATS, analyse, replay_history  # noqa: E402
from count_richness import smart_ylim  # noqa: E402

PERSIST = 5

# key, label, indicator shown, threshold, regime below, regime at/above
TYPES = [
    ("tree", "Arbre / hiérarchie", "part des concepts à parent unique", 0.95, "polyhiérarchie (DAG)", "arbre"),
    ("bipartite", "Biparti", "part des liens compatibles avec 2 classes", 0.95, "non biparti", "quasi biparti"),
    ("typed", "Hétérogène (liens typés)", "part des liens typés", 0.5, "surtout associatif", "surtout typé"),
    ("hyper", "Hypergraphe", "part des notes liant ≥ 3 termes", 0.5, "surtout des paires", "surtout n-aire"),
    ("multilayer", "Multicouche", "part de la couche minoritaire", 0.1, "monocouche", "multicouche"),
    ("temporal", "Temporel", "rafales des commits (burstiness)", 0.3, "rythme régulier", "en rafales"),
    ("giant", "Composante géante", "part des notes reliées dans le continent", 0.5, "archipel", "continent"),
    ("smallworld", "Petit monde", "σ = (C/C_rand)/(L/L_rand)", 1.0, "pas petit monde", "petit monde"),
    ("scalefree", "Sans échelle", "degré max / degré moyen", 10.0, "degrés homogènes", "hubs (queue lourde)"),
    ("modular", "Modulaire", "modularité Q", 0.3, "sans domaines nets", "modulaire"),
    ("core", "Cœur–périphérie", "k du cœur maximal", 3.0, "sans cœur", "cœur dense"),
    ("bridge", "Intermédiarité", "centralisation d'intermédiarité", 0.25, "ponts répartis", "un pont dominant"),
    ("densify", "Densification", "exposant a (liens ∝ notes^a)", 1.0, "s'étend", "se densifie"),
]


def edge_layers(parsed):
    """Typed and associative edge sets (undirected pairs), relation counts, hierarchy digraph."""
    lower = {n.lower(): n for n in parsed}
    typed, assoc, rels, hier = set(), set(), Counter(), nx.DiGraph()
    for src, (t_edges, links) in parsed.items():
        for rel, t in t_edges:
            tgt = lower.get(t.lower())
            if tgt and tgt != src:
                typed.add(frozenset((src, tgt)))
                rels[rel] += 1
                if rel in HIERARCHY:
                    hier.add_edge(src, tgt)
        for t in links:
            tgt = lower.get(t.lower())
            if tgt and tgt != src:
                assoc.add(frozenset((src, tgt)))
    return typed, assoc - typed, rels, hier


def bipartiteness(G):
    """1 - share of edges that break a greedy BFS 2-colouring (1.0 = bipartite)."""
    colour, bad = {}, 0
    for root in G:
        if root in colour or G.degree(root) == 0:
            continue
        colour[root] = 0
        queue = [root]
        while queue:
            u = queue.pop()
            for v in G[u]:
                if v not in colour:
                    colour[v] = 1 - colour[u]
                    queue.append(v)
    bad = sum(1 for u, v in G.edges if colour[u] == colour[v])
    return 1 - bad / G.number_of_edges() if G.number_of_edges() else 1.0


def small_world_sigma(G, rng):
    """Humphries & Gurney sigma on the giant component, against the analytic random graph."""
    comp = max(nx.connected_components(G), key=len)
    H = G.subgraph(comp)
    n, m = H.number_of_nodes(), H.number_of_edges()
    k = 2 * m / n if n else 0
    if n < 20 or k <= 1.05:
        return 0.0, 0.0
    sources = rng.choice(sorted(H), size=min(48, n), replace=False)
    L = np.mean([np.mean(list(nx.single_source_shortest_path_length(H, s).values())) for s in sources]) * n / (n - 1)
    C = nx.average_clustering(H)
    c_rand, l_rand = k / n, math.log(n) / math.log(k)
    return (C / c_rand) / (L / l_rand), L


def profile(frame, G, det, parsed, times):
    s = frame["state"]
    typed, assoc, rels, hier = edge_layers(parsed)
    nt, na = len(typed), len(assoc)
    degs = np.array([d for _, d in G.degree() if d > 0])
    sizes = [len({t.lower() for t in links} | {t.lower() for _, t in te}) for te, links in parsed.values()]
    linked = [x for x in sizes if x >= 1]
    btw = sorted(det["betweenness"].values(), reverse=True)
    gaps = np.diff(times[-40:]) if len(times) > 5 else np.array([1.0, 1.0])
    mu, sd = gaps.mean(), gaps.std()
    sigma, path = small_world_sigma(G, np.random.default_rng(SEED)) if len(degs) else (0.0, 0.0)
    linked_nodes = s["nodes"] - s["orphans"]
    return {
        "tree": sum(1 for x in hier if hier.out_degree(x) <= 1) / max(1, hier.number_of_nodes()),
        "tree_cyclic": not nx.is_directed_acyclic_graph(hier),
        "bipartite": bipartiteness(G),
        "typed": nt / max(1, nt + na),
        "relation_types": len(rels),
        "hyper": sum(1 for x in linked if x >= 2) / max(1, len(linked)),
        "multilayer": min(nt, na) / max(1, nt + na),
        "temporal": (sd - mu) / (sd + mu) if sd + mu else 0.0,
        "giant": s["giant_fraction"] * s["nodes"] / max(1, linked_nodes),
        "smallworld": sigma, "path_length": path,
        "scalefree": degs.max() / degs.mean() if len(degs) else 0.0,
        "modular": s["modularity"],
        "core": s["kcore_max"],
        "bridge": (sum(btw[0] - b for b in btw) / max(1, len(btw) - 1)) if btw else 0.0,
        "top_bridge": max(det["betweenness"], key=det["betweenness"].get) if btw else None,
    }


def densification(rows, i, span=60):
    """Local exponent a in edges ~ nodes^a, over the last `span` states (Leskovec et al. 2005)."""
    lo = max(0, i - span)
    n0, n1 = rows[lo]["nodes"], rows[i]["nodes"]
    m0, m1 = rows[lo]["edges"], rows[i]["edges"]
    if min(n0, m0, n1, m1) <= 0 or abs(math.log(n1 / n0)) < 0.03:
        return None  # the vault did not grow enough to estimate an exponent
    return math.log(m1 / m0) / math.log(n1 / n0)


def regimes(values, threshold, valid):
    """Regime (0 below / 1 at or above threshold) per state, a switch needs PERSIST states."""
    out, current, run = [], None, 0
    for v, ok in zip(values, valid):
        raw = current if (v is None or not ok) else int(v >= threshold)
        if current is None:
            current = raw
        elif raw != current:
            run += 1
            if run >= PERSIST:
                for j in range(1, run):
                    out[-j] = raw
                current, run = raw, 0
        else:
            run = 0
        out.append(current)
    return out


def chart(rows, transitions, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from datetime import datetime
    dates = [datetime.fromisoformat(r["date"]).replace(tzinfo=None) for r in rows]
    fig, axes = plt.subplots(len(TYPES), 1, figsize=(11, 1.55 * len(TYPES)), sharex=True)
    for ax, (key, label, what, thr, low, high) in zip(axes, TYPES):
        ys = [r[key] if r["valid"] else None for r in rows]
        xs = [d for d, y in zip(dates, ys) if y is not None]
        vals = [y for y in ys if y is not None]
        ax.plot(xs, vals, color="#1f3a5f", lw=1.1)
        ax.axhline(thr, color="#b23b3b", lw=0.8, ls="--")
        lo, hi = smart_ylim(vals + [thr])
        ax.set_ylim(lo, hi)
        reg = [r["regime"][key] for r in rows]
        start = 0
        for i in range(1, len(rows) + 1):
            if i == len(rows) or reg[i] != reg[start]:
                if reg[start] == 1:
                    ax.axvspan(dates[start], dates[min(i, len(rows) - 1)], color="#e8b84a", alpha=0.22, lw=0)
                start = i
        for t in transitions:
            if t["type"] == key:
                ax.axvline(dates[t["i"]], color="#b23b3b", lw=1)
        ax.set_ylabel(label, rotation=0, ha="right", va="center", fontsize=9)
        ax.text(1.005, 0.5, f"{what}\nseuil {thr:g}", transform=ax.transAxes, fontsize=7, va="center", color="#555")
        ax.ticklabel_format(axis="y", useOffset=False, style="plain")
        ax.tick_params(labelsize=7)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
    fig.suptitle("Les types de graphe du vault au fil des commits (fond doré : régime au-dessus du seuil ; trait rouge : changement de régime)",
                 fontsize=10, y=0.995)
    fig.tight_layout(rect=(0, 0, 0.93, 0.99))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    from datetime import datetime
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--since")
    args = ap.parse_args()
    rows, times = [], []

    def on_frame(frame, G, det, parsed):
        times.append(datetime.fromisoformat(frame["date"]).timestamp())
        row = {"i": frame["i"], "commit": frame["commit"], "date": frame["date"],
               "nodes": frame["state"]["nodes"], "edges": frame["state"]["edges"]}
        row.update(profile(frame, G, det, parsed, np.array(times)))
        rows.append(row)
        if frame["i"] % 50 == 0:
            print(f"  state {frame['i']} · {frame['date'][:10]} · {row['nodes']} notes", file=sys.stderr)

    analyse(replay_history(args.since, args.step), on_frame=on_frame)
    peak = 0
    for i, r in enumerate(rows):
        peak = max(peak, r["nodes"])
        r["valid"] = r["nodes"] >= 0.5 * peak  # graph/ wiped by a sync: not a state of memory
        r["densify"] = densification(rows, i)
    keys = [t[0] for t in TYPES]
    valid = [r["valid"] for r in rows]
    series = {k: regimes([r[k] for r in rows], thr, valid) for k, _, _, thr, _, _ in TYPES}
    for i, r in enumerate(rows):
        r["regime"] = {k: series[k][i] for k in keys}
    transitions = []
    for key, label, what, thr, low, high in TYPES:
        for i in range(1, len(rows)):
            a, b = series[key][i - 1], series[key][i]
            if a != b and a is not None:
                transitions.append({"i": i, "date": rows[i]["date"], "commit": rows[i]["commit"], "type": key,
                                    "label": label, "from": (low, high)[a], "to": (low, high)[b],
                                    "before": rows[i - 1][key], "after": rows[i][key], "indicator": what})
    transitions.sort(key=lambda t: t["i"])
    STATS.mkdir(exist_ok=True)
    (STATS / "graph_types.json").write_text(json.dumps({"types": TYPES, "rows": rows, "transitions": transitions},
                                                       ensure_ascii=False, indent=1, default=float))
    first, last = next(r for r in rows if r["valid"]), rows[-1]
    fmt = lambda v: "n/a" if v is None else f"{v:.2f}"
    md = ["# Types de graphe au fil du temps", "", f"{len(rows)} états rejoués. Généré par `scripts/graph_types.py`.", "",
          "## Profil : premier et dernier état", "",
          "| type | indicateur | seuil | début | aujourd'hui | régime aujourd'hui |", "|---|---|---|---|---|---|"]
    for key, label, what, thr, low, high in TYPES:
        md.append(f"| {label} | {what} | {thr:g} | {fmt(first[key])} | {fmt(last[key])} | {(low, high)[last['regime'][key] or 0]} |")
    md += ["", "## Changements de régime", "", "| date | commit | type | de | vers | indicateur |", "|---|---|---|---|---|---|"]
    for t in transitions:
        md.append(f"| {t['date'][:10]} | `{t['commit']}` | {t['label']} | {t['from']} | {t['to']} | {fmt(t['before'])} → {fmt(t['after'])} |")
    (STATS / "graph_types.md").write_text("\n".join(md) + "\n")
    chart(rows, transitions, STATS / "graph_types.png")
    print("\n".join(md))


if __name__ == "__main__":
    main()
