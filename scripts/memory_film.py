"""The film of the graph's changes of state: one replay of git history -> site/memory_film/film.json.

    python3 scripts/memory_film.py [--step N] [--since DATE] [--layer both|typed|assoc]

Also writes stats/memory_events.{json,md,png} (same run, see memory_events.py).
The player is site/memory_film/index.html: it fetches film.json beside it.

film.json, compact (lifetimes, not full frames):
  nodes  : [[name, x, y, [[born, died], ...]]]          died = None while alive at the end
  edges  : [[source, target, typed(0|1), [[born, died], ...]]]
  frames : [{c, d, s, st, dl, z, ev, notes, add, cm}]     cm = [[node, community]] changes only
Positions are computed once on the union of every state, so nodes never jump between frames;
the radius follows the k-core (core entities at the centre) and nodes keep a minimum spacing.
"""
import argparse
import json
import sys
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import memory_events as me  # noqa: E402

OUT = me.VAULT / "site" / "memory_film"


class Recorder:
    """on_frame callback: records node/edge lifetimes and stable community ids."""

    def __init__(self):
        self.node_iv, self.edge_iv = {}, {}  # key -> [[born, died]]
        self.edge_typed = {}
        self.alive_n, self.alive_e = set(), set()
        self.stable = {}       # node -> stable community id
        self.prev_groups = {}  # stable id -> set(nodes)
        self.next_id = 0
        self.union = nx.Graph()
        self.changes = []

    @staticmethod
    def _tick(iv, alive, now, i):
        for k in now - alive:
            iv.setdefault(k, []).append([i, None])
        for k in alive - now:
            iv[k][-1][1] = i

    def _align(self, label):
        """Match this frame's Louvain communities to the previous stable ids (max overlap)."""
        groups = {}
        for n, c in label.items():
            groups.setdefault(c, set()).add(n)
        taken, mapping = set(), {}
        for c, members in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            best, score = None, 0.0
            for sid, old in self.prev_groups.items():
                if sid in taken:
                    continue
                j = len(members & old) / len(members | old)
                if j > score:
                    best, score = sid, j
            if best is None or score < 0.2:
                best, self.next_id = self.next_id, self.next_id + 1
            taken.add(best)
            mapping[c] = best
        self.prev_groups = {mapping[c]: m for c, m in groups.items()}
        return {n: mapping[c] for n, c in label.items()}

    def __call__(self, frame, G, det, parsed):
        i = frame["i"]
        nodes = set(G)
        edges = set()
        for a, b, data in G.edges(data=True):
            key = tuple(sorted((a, b)))
            edges.add(key)
            self.edge_typed[key] = self.edge_typed.get(key, 0) | (data["layer"] == "typed")
        self._tick(self.node_iv, self.alive_n, nodes, i)
        self._tick(self.edge_iv, self.alive_e, edges, i)
        self.union.add_nodes_from(nodes)
        self.union.add_edges_from(edges)
        stable = self._align(det["label"])
        cm = [[n, c] for n, c in stable.items() if self.stable.get(n) != c]
        self.stable.update(stable)
        frame["_add"] = sorted(nodes - self.alive_n)
        self.alive_n, self.alive_e = nodes, edges
        self.changes.append(cm)


def layout(U, seed=me.SEED):
    """Spring layout for neighbourhoods, radius by k-core (core at the centre), then spacing."""
    U = U.copy()
    U.remove_nodes_from([n for n in list(U) if U.degree(n) == 0])
    pos = nx.spring_layout(U, k=1.6 / np.sqrt(max(len(U), 1)), iterations=120, seed=seed)
    core = nx.core_number(U)
    kmax = max(core.values(), default=1)
    names = list(U)
    P = np.array([pos[n] for n in names])
    P -= P.mean(axis=0)
    ang = np.arctan2(P[:, 1], P[:, 0])
    r_spring = np.linalg.norm(P, axis=1)
    r_spring /= r_spring.max() or 1
    r_core = np.array([1 - core[n] / kmax for n in names]) ** 0.7
    r = 0.08 + 0.92 * (0.55 * r_core + 0.45 * r_spring)
    P = np.c_[r * np.cos(ang), r * np.sin(ang)]
    # spacing: push apart any pair closer than d_min (design constraint 4)
    d_min = 0.9 / np.sqrt(len(names))
    for _ in range(40):
        D = P[:, None, :] - P[None, :, :]
        dist = np.linalg.norm(D, axis=2) + np.eye(len(P))
        push = np.clip(d_min - dist, 0, None) / dist
        P += 0.5 * (D * push[:, :, None]).sum(axis=1)
    P /= np.abs(P).max()
    return {n: (round(float(x), 4), round(float(y), 4)) for n, (x, y) in zip(names, P)}


def build_film(frames, rec):
    pos = layout(rec.union)
    names = sorted(pos)
    idx = {n: i for i, n in enumerate(names)}
    nodes = [[n, *pos[n], rec.node_iv[n]] for n in names]
    edges = [[idx[a], idx[b], int(rec.edge_typed[(a, b)]), iv]
             for (a, b), iv in rec.edge_iv.items() if a in idx and b in idx]
    keep = ("nodes", "edges", "modularity", "giant_fraction", "communities", "kcore_max",
            "components", "hierarchy_depth", "clustering")
    out_frames = []
    for f, cm in zip(frames, rec.changes):
        o = {"c": f["commit"], "d": f["date"], "s": f["subject"][:120],
             "st": {k: round(f["state"][k], 4) if isinstance(f["state"][k], float) else f["state"][k] for k in keep},
             "add": [idx[n] for n in f.pop("_add") if n in idx][:400],
             "cm": [[idx[n], c] for n, c in cm if n in idx]}
        if "delta" in f:
            o["dl"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in f["delta"].items()}
            o["z"] = f.get("surprise", {})
        if f.get("event"):
            o["ev"] = f["event"]
            o["notes"] = f["notes"]
        out_frames.append(o)
    return {"nodes": nodes, "edges": edges, "frames": out_frames}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--since")
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--layer", choices=["both", "typed", "assoc"], default="both")
    a = ap.parse_args()
    rec = Recorder()

    def on_frame(frame, G, det, parsed):
        rec(frame, G, det, parsed)
        print(f"\r{frame['i'] + 1} states", end="", file=sys.stderr)

    frames = me.analyse(me.replay_history(a.since, a.step), a.layer, on_frame=on_frame)
    print(file=sys.stderr)
    film = build_film(frames, rec)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "film.json").write_text(json.dumps(film, ensure_ascii=False, separators=(",", ":")))
    me.write_outputs(frames)
    size = (OUT / "film.json").stat().st_size / 1e6
    ev = sum(1 for f in film["frames"] if f.get("ev"))
    print(f"{len(frames)} states, {ev} memory events, film.json {size:.1f} MB -> {OUT}")


if __name__ == "__main__":
    main()
