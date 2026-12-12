"""Memory events: replay the vault's git history and find the graph's notable changes of state.

    python3 scripts/memory_events.py                 # whole history -> stats/memory_events.{json,md,png}
    python3 scripts/memory_events.py --step 5        # one commit in five
    python3 scripts/memory_events.py --since 2026-01-01 --layer typed
    python3 scripts/memory_events.py --selftest

Thesis (daily/2026-12-12): a piece of data becomes memory only when it changes the
global state of what is stored. Each commit touching graph/ is a state of the graph;
we measure the state (state_vector), the change between two states (delta), and call
a change "notable" when it is surprising against the recent baseline (Event Segmentation
Theory: event boundaries at prediction error). classify_change() then says whether
the change was absorbed (assimilation) or forced the structure to reorganise
(accommodation), in Piaget's sense.
"""
import argparse
import json
import math
import re
import subprocess
import sys
from collections import Counter, deque
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from reason import parse_notes  # noqa: E402

VAULT = Path(__file__).resolve().parent.parent
STATS = VAULT / "stats"
WIKILINK = re.compile(r"\[\[([^\]|#]+)")
HIERARCHY = {"broader", "instance_of", "part_of"}
SIGNALS = ["growth", "merge", "partition_shift", "centrality_shift", "spectral", "core_shift"]
WINDOW = 20          # baseline: the last WINDOW frames
SURPRISE = 3.0       # z-score above which a signal counts as a prediction error
SCHEMA_SIGNALS = {"merge", "partition_shift", "core_shift"}  # the schema itself moves
SEED = 42


# ---------------------------------------------------------------------------
# 1. Replay: git history -> successive states {note: (typed edges, all links)}
# ---------------------------------------------------------------------------

def git(*args, input=None):
    return subprocess.run(["git", "-C", str(VAULT), *args], capture_output=True,
                          input=input, check=True).stdout


class BlobReader:
    """One persistent `git cat-file --batch`: reading ~10k blobs costs seconds, not minutes."""

    def __init__(self):
        self.p = subprocess.Popen(["git", "-C", str(VAULT), "cat-file", "--batch"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def read(self, sha):
        self.p.stdin.write(sha.encode() + b"\n")
        self.p.stdin.flush()
        header = self.p.stdout.readline().split()
        if len(header) < 3 or header[1] == b"missing":
            return ""
        data = self.p.stdout.read(int(header[2]))
        self.p.stdout.read(1)  # trailing newline
        return data.decode("utf-8", errors="replace")


def note_name(path):
    """graph/<name>.md at top level only (same scope as reason.load_notes)."""
    if not path.startswith("graph/") or not path.endswith(".md") or path.count("/") != 1:
        return None
    return path[len("graph/"):-len(".md")]


def parse_blob(name, text):
    """(typed: [(rel, target)], links: {target}) for one note's text."""
    rels = parse_notes({name: text})[0].get(name, {})
    typed = [(rel, t) for rel, targets in rels.items() for t in targets]
    links = {m.group(1).rsplit("/", 1)[-1].removesuffix(".md").strip() for m in WIKILINK.finditer(text)}
    return typed, links


def graph_commits(since=None):
    fmt = "%H%x09%aI%x09%s"
    args = ["log", "--reverse", "--first-parent", f"--format={fmt}"]
    if since:
        args.append(f"--since={since}")
    out = git(*args, "--", "graph/").decode()
    return [line.split("\t", 2) for line in out.splitlines() if line]


def replay_history(since=None, step=1):
    """Yield (commit, date, subject, parsed) for each state; parsed = {note: (typed, links)}.

    Incremental: between two frames only the changed blobs are read and parsed (cache by sha).
    """
    commits = graph_commits(since)
    if step > 1:
        commits = commits[::step] if commits[-1] in commits[::step] else commits[::step] + [commits[-1]]
    reader, cache, parsed, prev = BlobReader(), {}, {}, None

    def load(name, sha):
        if sha not in cache:
            cache[sha] = parse_blob(name, reader.read(sha))
        parsed[name] = cache[sha]

    for sha, date, subject in commits:
        if prev is None:
            for entry in git("ls-tree", "-z", sha, "graph/").decode().split("\0"):
                if not entry:
                    continue
                meta, path = entry.split("\t", 1)
                name = note_name(path)
                if name is not None:
                    load(name, meta.split()[2])
        else:
            raw = git("diff", "--raw", "--no-renames", "-z", prev, sha, "--", "graph/").decode().split("\0")
            for meta, path in zip(raw[0::2], raw[1::2]):
                name = note_name(path)
                if name is None:
                    continue
                _, _, _, new_sha, status = meta.split()
                if status.startswith("D"):
                    parsed.pop(name, None)
                else:
                    load(name, new_sha)
        prev = sha
        yield sha, date, subject, dict(parsed)


def build_graph(parsed, layer="both"):
    """Undirected simple graph over notes; edge attribute `layer` = typed | assoc.

    Only edges between two existing notes: a memory state is what is stored, not what
    is merely mentioned. Typed edges win over plain wikilinks when both exist.
    """
    lower = {n.lower(): n for n in parsed}
    G = nx.Graph()
    G.add_nodes_from(parsed)
    typed_dir = nx.DiGraph()  # hierarchy only, for depth
    for src, (typed, links) in parsed.items():
        if layer in ("both", "assoc"):
            for t in links:
                tgt = lower.get(t.lower())
                if tgt and tgt != src and not G.has_edge(src, tgt):
                    G.add_edge(src, tgt, layer="assoc", rel="link")
        if layer in ("both", "typed"):
            for rel, t in typed:
                tgt = lower.get(t.lower())
                if tgt and tgt != src:
                    G.add_edge(src, tgt, layer="typed", rel=rel)
                    if rel in HIERARCHY:
                        typed_dir.add_edge(src, tgt)
    return G, typed_dir


# ---------------------------------------------------------------------------
# 2. State vector: the structural invariants of one state
# ---------------------------------------------------------------------------

def spectral_histogram(G, bins=40):
    """Density of the normalized-Laplacian spectrum on [0, 2], size-independent."""
    H = G.subgraph([n for n in G if G.degree(n) > 0])
    if H.number_of_nodes() < 3:
        return np.zeros(bins)
    L = nx.normalized_laplacian_matrix(H).toarray()
    ev = np.linalg.eigvalsh(L)
    hist, _ = np.histogram(ev, bins=bins, range=(0, 2))
    return hist / hist.sum()


def communities(G):
    H = G.subgraph([n for n in G if G.degree(n) > 0])
    if H.number_of_edges() == 0:
        return {}, 0.0
    parts = nx.community.louvain_communities(H, seed=SEED)
    label = {n: i for i, part in enumerate(sorted(parts, key=len, reverse=True)) for n in part}
    return label, nx.community.modularity(H, parts)


def state_vector(G, typed_dir, betweenness_k=64):
    n, m = G.number_of_nodes(), G.number_of_edges()
    comps = sorted(nx.connected_components(G), key=len, reverse=True) if n else []
    connected = [c for c in comps if len(c) > 1]
    label, modularity = communities(G)
    core = nx.core_number(G) if m else {}
    kmax = max(core.values(), default=0)
    try:
        depth = nx.dag_longest_path_length(typed_dir) if typed_dir.number_of_nodes() else 0
    except nx.NetworkXUnfeasible:  # hierarchy cycle: the gate reports it elsewhere
        depth = -1
    H = G.subgraph([x for x in G if G.degree(x) > 0])
    btw = nx.betweenness_centrality(H, k=min(betweenness_k, len(H)), seed=SEED) if len(H) > 2 else {}
    return {
        "nodes": n, "edges": m,
        "density": nx.density(G) if n > 1 else 0.0,
        "components": len(connected),
        "orphans": sum(1 for x in G if G.degree(x) == 0),
        "giant_fraction": len(comps[0]) / n if n else 0.0,
        "clustering": nx.average_clustering(G) if n else 0.0,
        "transitivity": nx.transitivity(G) if n else 0.0,
        "modularity": modularity,
        "communities": len(set(label.values())),
        "kcore_max": kmax,
        "main_core_size": sum(1 for v in core.values() if v == kmax) if kmax else 0,
        "assortativity": (nx.degree_assortativity_coefficient(G) if m > 2 else 0.0),
        "hierarchy_depth": depth,
    }, {
        # heavy per-node data, used for deltas but not serialised per frame
        "label": label, "core": core, "betweenness": btw,
        "spectrum": spectral_histogram(G),
        "component_of": {x: i for i, c in enumerate(comps) for x in c},
    }


# ---------------------------------------------------------------------------
# 3. Delta between two states
# ---------------------------------------------------------------------------

def nmi(a, b, nodes):
    """Normalized mutual information between two partitions restricted to `nodes`."""
    nodes = [x for x in nodes if x in a and x in b]
    N = len(nodes)
    if N < 2:
        return 1.0
    ca, cb = Counter(a[x] for x in nodes), Counter(b[x] for x in nodes)
    joint = Counter((a[x], b[x]) for x in nodes)
    h = lambda c: -sum(v / N * math.log(v / N) for v in c.values())
    ha, hb = h(ca), h(cb)
    if ha == 0 and hb == 0:
        return 1.0
    mi = sum(v / N * math.log((v / N) / (ca[i] / N * cb[j] / N)) for (i, j), v in joint.items())
    return 2 * mi / (ha + hb) if ha + hb else 1.0


def spearman(x, y):
    if len(x) < 3:
        return 1.0
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    if rx.std() == 0 or ry.std() == 0:
        return 1.0
    return float(np.corrcoef(rx, ry)[0, 1])


def delta(G0, s0, d0, G1, s1, d1):
    """How state 1 differs from state 0. Every signal is >= 0, 0 = no change."""
    n0, n1 = set(G0), set(G1)
    e0 = {frozenset(e) for e in G0.edges()}
    e1 = {frozenset(e) for e in G1.edges()}
    common = n0 & n1
    # merges: previously separate components now joined (the "insight" of percolation)
    merged = 0
    by_new = {}
    for x in common:
        if G0.degree(x) and G1.degree(x):
            by_new.setdefault(d1["component_of"][x], set()).add(d0["component_of"][x])
    merged = sum(len(v) - 1 for v in by_new.values())
    shared_btw = [x for x in common if x in d0["betweenness"] and x in d1["betweenness"]]
    k0 = s0["kcore_max"]
    k1 = s1["kcore_max"]
    core0 = {x for x, v in d0["core"].items() if v == k0}
    core1 = {x for x, v in d1["core"].items() if v == k1}
    union = core0 | core1
    return {
        "added_nodes": sorted(n1 - n0), "removed_nodes": sorted(n0 - n1),
        "added_edges": len(e1 - e0), "removed_edges": len(e0 - e1),
        # signals
        "growth": (len(n1 ^ n0) + len(e1 ^ e0)) / max(1, len(e0) + len(n0)),
        "merge": merged,
        "partition_shift": 1 - nmi(d0["label"], d1["label"], common),
        "centrality_shift": 1 - spearman([d0["betweenness"][x] for x in shared_btw],
                                         [d1["betweenness"][x] for x in shared_btw]),
        "spectral": float(np.abs(d0["spectrum"] - d1["spectrum"]).sum()),
        "core_shift": 1 - len(core0 & core1) / len(union) if union else 0.0,
    }


def baseline_of(history):
    """Mean and std of each signal over the recent frames (the 'expected' change)."""
    out = {}
    for s in SIGNALS:
        vals = np.array([h[s] for h in history], dtype=float)
        out[s] = (float(vals.mean()), float(vals.std())) if len(vals) else (0.0, 0.0)
    return out


def zscores(d, baseline):
    """Surprise of each signal against the baseline (0 when the baseline is flat and nothing moved)."""
    z = {}
    for s in SIGNALS:
        mu, sd = baseline[s]
        z[s] = (d[s] - mu) / sd if sd > 1e-9 else (0.0 if abs(d[s] - mu) < 1e-9 else 10.0)
    return z


# ---------------------------------------------------------------------------
# 4. When does a change of state become a memory?
# ---------------------------------------------------------------------------

def classify_change(delta, baseline):
    """Return "accommodation", "assimilation" or None for one transition.

    delta    : dict from delta(); the signals are
               growth           share of nodes+edges added/removed (how much was written)
               merge            number of previously separate components now joined
               partition_shift  1 - NMI of the community partitions on the common nodes
               centrality_shift 1 - Spearman of betweenness ranks on the common nodes
               spectral         L1 distance between normalized-Laplacian spectra
               core_shift       Jaccard distance between the two main k-cores
               (+ added_nodes, removed_nodes, added_edges, removed_edges for context)
    baseline : {signal: (mean, std)} over the last WINDOW transitions; zscores(delta, baseline)
               gives the surprise of each signal.

    None           : nothing notable, the graph just kept on (no memory formed)
    "assimilation" : notable input absorbed by the existing structure (new material,
                     same communities / core / bridges)
    "accommodation": the structure itself reorganised (communities, core, bridges, spectrum)
    """
    z = zscores(delta, baseline)
    # Notable = a STRUCTURAL signal is surprising. Growth alone (writing a lot) is never memory.
    # The floor keeps a flat baseline (z = 10 on any move) from promoting negligible changes.
    floor = {"merge": 1, "partition_shift": 0.02, "core_shift": 0.05,
             "spectral": 0.02, "centrality_shift": 0.02}
    surprising = {s for s in floor if z[s] >= SURPRISE and delta[s] >= floor[s]}
    if not surprising:
        return None
    # SLIMM / Piaget: incongruent input breaks the schema itself (communities, core, separate
    # islands joined) -> accommodation; congruent input only reroutes paths inside a schema
    # that holds (centralities, spectrum) -> assimilation.
    if surprising & SCHEMA_SIGNALS:
        return "accommodation"
    return "assimilation"


# ---------------------------------------------------------------------------
# 5. Pipeline
# ---------------------------------------------------------------------------

def responsible_notes(G1, d, d0, d1, k=8):
    """Notes that carry the change: the added ones, then those whose centrality moved most."""
    added = sorted(d["added_nodes"], key=lambda x: -G1.degree(x))
    moved = sorted((x for x in d1["betweenness"] if x in d0["betweenness"]),
                   key=lambda x: -abs(d1["betweenness"][x] - d0["betweenness"][x]))
    out = []
    for x in added + d["removed_nodes"] + moved:
        if x not in out:
            out.append(x)
        if len(out) == k:
            break
    return out


def analyse(states, layer="both", on_frame=None):
    """states: iterable of (sha, date, subject, parsed). Returns the list of frames."""
    frames, history = [], deque(maxlen=WINDOW)
    prev = None
    for i, (sha, date, subject, parsed) in enumerate(states):
        G, typed_dir = build_graph(parsed, layer)
        s, det = state_vector(G, typed_dir)
        frame = {"i": i, "commit": sha[:10], "date": date, "subject": subject, "state": s}
        if prev is not None:
            G0, s0, d0 = prev
            d = delta(G0, s0, d0, G, s, det)
            event = classify_change(d, baseline_of(history)) if len(history) >= 5 else None
            frame["delta"] = {k: v for k, v in d.items() if k in SIGNALS}
            frame["delta"].update(added=len(d["added_nodes"]), removed=len(d["removed_nodes"]),
                                  added_edges=d["added_edges"], removed_edges=d["removed_edges"])
            frame["surprise"] = {k: round(v, 2) for k, v in zscores(d, baseline_of(history)).items()} if history else {}
            if event:
                frame["event"] = event
                frame["notes"] = responsible_notes(G, d, d0, det)
            history.append({k: d[k] for k in SIGNALS})
        if on_frame:
            on_frame(frame, G, det, parsed)
        frames.append(frame)
        prev = (G, s, det)
    return frames


def write_outputs(frames, out_dir=STATS):
    out_dir.mkdir(exist_ok=True)
    (out_dir / "memory_events.json").write_text(json.dumps(frames, ensure_ascii=False, indent=1))
    events = [f for f in frames if f.get("event")]
    acc = [f for f in events if f["event"] == "accommodation"]
    lines = ["# Memory events", "",
             f"{len(frames)} states of `graph/` replayed, {len(events)} notable changes "
             f"({len(acc)} accommodations, {len(events) - len(acc)} assimilations).",
             "Generated by `scripts/memory_events.py`.", "",
             "| date | commit | type | notes | structural surprise (z) |", "|---|---|---|---|---|"]
    structural = lambda f: {k: v for k, v in f["surprise"].items() if k != "growth"}
    top = sorted(events, key=lambda f: -max(structural(f).values(), default=0))
    for f in top[:40]:
        sig, z = max(structural(f).items(), key=lambda kv: kv[1])
        notes = ", ".join(f"[[{n}]]" for n in f["notes"][:5])
        lines.append(f"| {f['date'][:10]} | `{f['commit']}` | {f['event']} | {notes} | {sig} {z} |")
    (out_dir / "memory_events.md").write_text("\n".join(lines) + "\n")
    chart(frames, out_dir / "memory_events.png")


def chart(frames, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from datetime import datetime
    from count_richness import smart_ylim
    x = [datetime.fromisoformat(f["date"]) for f in frames]
    fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
    for ax, key, label in zip(axes, ["nodes", "modularity", "giant_fraction"],
                              ["notes", "modularity", "giant component share"]):
        y = [f["state"][key] for f in frames]
        ax.plot(x, y, lw=1.2, color="#58a6ff")
        ax.set_ylim(smart_ylim(y))
        ax.ticklabel_format(axis="y", useOffset=False, style="plain")
        ax.set_ylabel(label)
        for f, xi, yi in zip(frames, x, y):
            if f.get("event") == "accommodation":
                ax.plot(xi, yi, "D", color="#f0883e", ms=5)
            elif f.get("event") == "assimilation":
                ax.plot(xi, yi, ".", color="#3fb950", ms=6)
    axes[0].set_title("States of the knowledge graph — ◆ accommodation · assimilation")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------------------

def selftest():
    """Toy history: two triangles; a leaf is added (assimilation), then a bridge joins them (accommodation)."""
    def note(*links):
        return ([], set(links))
    base = {"a": note("b", "c"), "b": note("c"), "c": note(),
            "x": note("y", "z"), "y": note("z"), "z": note()}
    states = []
    for i in range(8):  # quiet baseline: one leaf at a time on alternating triangles
        base = dict(base)
        base[f"leaf{i}"] = note("a" if i % 2 else "x")
        states.append((f"{i:040d}", f"2025-01-{i + 1:02d}T00:00:00", f"leaf {i}", base))
    leaf = dict(base, leafX=note("x"))  # congruent: attaches like the baseline leaves
    bridge = dict(leaf, c=note("z"))
    states += [("a" * 40, "2025-01-20T00:00:00", "leaf", leaf),
               ("b" * 40, "2025-01-21T00:00:00", "bridge", bridge)]
    frames = analyse(states)
    got = [f.get("event") for f in frames[-2:]]
    assert frames[-1]["delta"]["merge"] == 1, frames[-1]["delta"]
    assert got[1] == "accommodation", got
    assert got[0] in (None, "assimilation"), got
    print("selftest ok:", got)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since")
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--layer", choices=["both", "typed", "assoc"], default="both")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    frames = analyse(replay_history(a.since, a.step), a.layer,
                     on_frame=lambda f, *_: print(f"\r{f['i'] + 1} states", end="", file=sys.stderr))
    print(file=sys.stderr)
    write_outputs(frames)
    ev = sum(1 for f in frames if f.get("event"))
    print(f"{len(frames)} states, {ev} memory events -> stats/memory_events.md")


if __name__ == "__main__":
    main()
