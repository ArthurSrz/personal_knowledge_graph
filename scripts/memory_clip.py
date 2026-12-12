"""Render the film of the vault's changes of state as a real video clip (MP4, H.264).

    python3 scripts/memory_clip.py            # site/memory_film/film.json -> site/memory_clip/clip.mp4
    python3 scripts/memory_clip.py --preview 120   # one PNG of frame 120, to check the look

Motion, not slides: time is continuous between git states. Nodes hatch, links draw in,
communities change colour by cross-fade; at each of the strongest accommodations the camera
dives on the notes that caused it and holds (the Bergsonian stop), then pulls back.
Frames are drawn with cairo and piped raw into ffmpeg.
"""
import argparse
import colorsys
import json
import math
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import cairo
import numpy as np

VAULT = Path(__file__).resolve().parent.parent
FILM = VAULT / "site" / "memory_film" / "film.json"
OUT = VAULT / "site" / "memory_clip"
W, H, FPS = 1920, 1080, 30
SERIF, SANS = "Georgia", "Helvetica Neue"
AMBER, RED, GREEN, CYAN = (0.996, 0.792, 0.341), (1, 0.42, 0.42), (0.588, 0.808, 0.706), (0.27, 0.718, 0.82)
FR_SIGNAL = {"merge": "des îlots fusionnent", "partition_shift": "les communautés se redécoupent",
             "core_shift": "le cœur du graphe change", "spectral": "la forme globale change",
             "centrality_shift": "les ponts se déplacent"}
MONTHS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()

# pacing (seconds)
INTRO, OUTRO = 12.0, 7.0     # title card, then the reading key
PER_STATE = 4 / FPS          # base speed: 4 frames per git state
HOLD, DIVE = 7.0, 0.9        # stop on an event (long enough to read the card), camera move in/out
N_HOLDS = 9                  # the strongest accommodations get a full stop
TYPES_JSON = VAULT / "stats" / "graph_types.json"   # from scripts/graph_types.py
SHOWN_TYPES = ["tree", "typed", "hyper", "multilayer", "giant", "smallworld", "scalefree", "modular", "core"]
TYPE_READING = {
    ("multilayer", 1): "Deux mémoires sur les mêmes notes : les liens typés du frontmatter s'ajoutent aux associations du texte (Kivelä 2014).",
    ("hyper", 1): "Une note relie désormais plusieurs termes à la fois : le souvenir n'est plus une paire (Battiston 2020).",
    ("hyper", 0): "La majorité des notes reliées ne lie plus que deux termes : la mémoire redevient surtout une somme de paires.",
    ("tree", 0): "Des concepts prennent plusieurs parents : la taxonomie cesse d'être un arbre (Thagard 1992).",
    ("scalefree", 1): "Quelques notes captent les nouveaux liens : attachement préférentiel aux schémas (Barabási et Albert 1999).",
    ("scalefree", 0): "Les hubs se dissolvent : plus aucune note ne domine les autres par son nombre de liens.",
}


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def community_rgb(c):
    if c < 0:
        return (0.55, 0.55, 0.55)
    h = (c * 0.381966) % 1.0  # golden ratio: neighbours ids get distant hues
    return colorsys.hls_to_rgb(h, 0.62, 0.62)


def fr_date(iso):
    d = datetime.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


class Film:
    def __init__(self, path):
        film = json.loads(path.read_text())
        self.F, self.N, self.E = film["frames"], film["nodes"], film["edges"]
        S, n = len(self.F), len(self.N)
        self.S = S
        self.xy = np.array([[v[1], v[2]] for v in self.N])
        # presence[k, i] for nodes and edges, degree[k, i], community[k, i]
        self.np_ = np.zeros((S, n), bool)
        for i, v in enumerate(self.N):
            for b, d in v[3]:
                self.np_[b:(S if d is None else d), i] = True
        self.ep = np.zeros((S, len(self.E)), bool)
        for j, e in enumerate(self.E):
            for b, d in e[3]:
                self.ep[b:(S if d is None else d), j] = True
        self.src = np.array([e[0] for e in self.E])
        self.dst = np.array([e[1] for e in self.E])
        self.typed = np.array([e[2] for e in self.E], bool)
        self.deg = np.zeros((S, n), np.float32)
        for k in range(S):
            m = self.ep[k]
            np.add.at(self.deg[k], self.src[m], 1)
            np.add.at(self.deg[k], self.dst[m], 1)
        self.comm = np.full((S, n), -1, np.int32)
        cur = np.full(n, -1, np.int32)
        for k, f in enumerate(self.F):
            for i, c in f["cm"]:
                cur[i] = c
            self.comm[k] = cur
        self.born = np.array([v[3][0][0] for v in self.N])
        self.idx = {v[0]: i for i, v in enumerate(self.N)}
        gt = json.loads(TYPES_JSON.read_text())
        assert len(gt["rows"]) == S, "run scripts/graph_types.py on the same history as film.json"
        self.types = {t[0]: t for t in gt["types"]}          # key -> (key, label, indicator, threshold, low, high)
        self.rows = gt["rows"]
        self.type_changes = {}                               # state -> [transition]
        for tr in gt["transitions"]:
            if tr["type"] in SHOWN_TYPES:
                self.type_changes.setdefault(tr["i"], []).append(tr)

    def type_explain(self, k):
        """Card data for a change of graph type at state k."""
        trs = self.type_changes[k]
        tr = trs[0]
        key, label, what, thr, low, high = self.types[tr["type"]]
        to = 1 if tr["to"] == high else 0
        fmt = lambda v: f"{v:.2f}".replace(".", ",")
        return {"label": label, "from": tr["from"], "to": tr["to"], "what": what, "threshold": thr,
                "before": fmt(tr["before"]), "after": fmt(tr["after"]),
                "reading": TYPE_READING.get((tr["type"], to), "")}

    def graph_at(self, k):
        import networkx as nx
        g = nx.Graph()
        m = self.ep[k]
        g.add_edges_from(zip(self.src[m].tolist(), self.dst[m].tolist()))
        return g

    def explain(self, k):
        """What concretely changed between state k-1 and k: data for the event card.

        Returns {"signals": [...], "lines": [(kind, text)], "before_after": [(label, a, b)],
                 "lit": node ids to light (amber), "out": node ids that left the core (red ring)}.
        """
        import networkx as nx
        from collections import Counter
        name = lambda i: self.N[i][0]
        g0, g1 = self.graph_at(k - 1), self.graph_at(k)
        fr, fr0 = self.F[k], self.F[k - 1]
        sig = sorted(((v, s) for s, v in fr["z"].items() if s != "growth" and v >= 3), reverse=True)
        out = {"signals": [s for _, s in sig], "lines": [], "lit": set(), "out": set()}

        # islands joining: components of k-1 that end up in one component at k
        comp0 = {n: i for i, c in enumerate(nx.connected_components(g0)) for n in c}
        size0 = Counter(comp0.values())
        islands = []
        for c in nx.connected_components(g1):
            olds = {comp0[n] for n in c if n in comp0}
            if len(olds) > 1:
                main = max(olds, key=lambda o: size0[o])
                for o in olds - {main}:
                    members = [n for n in comp0 if comp0[n] == o]
                    hub = max(members, key=lambda n: g0.degree(n))
                    islands.append((size0[o], hub, size0[main]))
        islands.sort(reverse=True)
        if islands:
            parts = ", ".join(f"« {name(h)} » ({s} notes)" for s, h, _ in islands[:3])
            more = f" et {len(islands) - 3} autres" if len(islands) > 3 else ""
            verb = "îlots rejoignent" if len(islands) > 1 else "îlot rejoint"
            out["lines"].append(("merge", f"{len(islands)} {verb} un ensemble plus grand : {parts}{more}."))
            out["lit"] |= {h for _, h, _ in islands[:3]}

        # main k-core: who enters, who leaves
        core0, core1 = nx.core_number(g0), nx.core_number(g1)
        k0, k1 = max(core0.values(), default=0), max(core1.values(), default=0)
        m0 = {n for n, v in core0.items() if v == k0}
        m1 = {n for n, v in core1.items() if v == k1}
        enter = sorted(m1 - m0, key=lambda n: -g1.degree(n))
        leave = sorted(m0 - m1, key=lambda n: -g0.degree(n))
        if enter or leave:
            txt = (f"Cœur : de {len(m0)} notes ({k0}-cœur) à {len(m1)} notes ({k1}-cœur)" if k0 != k1
                   else f"Cœur ({k1}-cœur) : de {len(m0)} à {len(m1)} notes")
            if enter:
                txt += " · entrent : " + ", ".join(name(n) for n in enter[:3]) + ("…" if len(enter) > 3 else "")
            if leave:
                txt += " · sortent : " + ", ".join(name(n) for n in leave[:3]) + ("…" if len(leave) > 3 else "")
            out["lines"].append(("core_shift", txt if txt.endswith("…") else txt + "."))
            out["lit"] |= set(enter[:3])
            out["out"] |= set(leave[:3])

        # communities: new groups assembled from several old ones, old ones split
        c0, c1 = self.comm[k - 1], self.comm[k]
        alive = np.nonzero(self.np_[k - 1] & self.np_[k] & (c0 >= 0) & (c1 >= 0))[0]
        fused, split = [], []
        for new in set(c1[alive].tolist()):
            src = Counter(c0[alive][c1[alive] == new].tolist())
            big = [o for o, n in src.items() if n >= 3]
            if len(big) > 1:
                fused.append((sum(src.values()), new, len(big)))
        for old in set(c0[alive].tolist()):
            dst = Counter(c1[alive][c0[alive] == old].tolist())
            big = [d for d, n in dst.items() if n >= 3]
            if len(big) > 1:
                split.append((sum(dst.values()), old, len(big)))
        hub_of = lambda labels, cid, deg_k: max(np.nonzero(labels == cid)[0], key=lambda i: self.deg[deg_k][i])
        bits = []
        for n, cid, parts in sorted(fused, reverse=True)[:1]:
            bits.append(f"{parts} communautés fusionnent autour de « {name(hub_of(c1, cid, k))} » ({n} notes)")
        for n, cid, parts in sorted(split, reverse=True)[:1]:
            bits.append(f"la communauté de « {name(hub_of(c0, cid, k - 1))} » se scinde en {parts}")
        if bits:
            out["lines"].append(("partition_shift", "Communautés : " + " ; ".join(bits) + "."))

        st0, st1 = fr0["st"], fr["st"]
        out["before_after"] = [
            ("modularité", f"{st0['modularity']:.2f}", f"{st1['modularity']:.2f}"),
            ("composante géante", f"{st0['giant_fraction'] * 100:.0f} %", f"{st1['giant_fraction'] * 100:.0f} %"),
            ("communautés", str(st0["communities"]), str(st1["communities"])),
            ("taille du cœur", str(len(m0)), str(len(m1))),
        ]
        # interpretation, from the dominant signal
        lead = out["signals"][0] if out["signals"] else "core_shift"
        out["reading"] = {
            "merge": "Des savoirs séparés se raccordent : la connaissance naît des liens, pas des notes (Erdős–Rényi).",
            "core_shift": "Ce que le graphe tient pour central change : le schéma se réorganise (Piaget, SLIMM).",
            "partition_shift": "Les domaines se redécoupent : les catégories elles-mêmes bougent (Thagard).",
            "spectral": "La forme globale du graphe change : goulots, ponts et connexité se réarrangent.",
            "centrality_shift": "Les chemins entre concepts se déplacent : d'autres notes deviennent des ponts.",
        }[lead]
        # a vault emptied by a sync glitch is structurally huge but is not a memory
        out["incident"] = fr["st"]["nodes"] < 0.5 * fr0["st"]["nodes"]
        if out["incident"]:
            out["lines"] = [("incident", f"graph/ passe de {fr0['st']['nodes']} à {fr['st']['nodes']} notes : "
                             "le dossier a été vidé par une synchronisation, puis restauré neuf minutes plus tard.")]
            out["reading"] = ("Structurellement, c'est le plus grand changement de l'histoire du vault. "
                              "Mais rien n'a été appris : la surprise ne suffit pas, il faut un critère de réalité.")
        for tr in self.type_changes.get(k, []):
            out["lines"].append(("type", f"Changement de type : {tr['label'].lower()}, de « {tr['from']} » à « {tr['to']} »."))
        return out

    def holds(self):
        """The N_HOLDS strongest accommodations, by structural surprise."""
        acc = [(max(v for s, v in f["z"].items() if s != "growth"), k)
               for k, f in enumerate(self.F) if f.get("ev") == "accommodation"]
        return sorted(k for _, k in sorted(acc, reverse=True)[:N_HOLDS])


class Script:
    """Maps clip time (s) -> (state position t, camera zoom, camera centre, hold state)."""

    def __init__(self, film):
        self.film = film
        self.event_holds = film.holds()
        self.type_holds = [k for k in film.type_changes if k not in self.event_holds]
        self.hold_states = sorted(self.event_holds + self.type_holds)
        segs, t0, k0 = [], INTRO, 0
        for k in self.hold_states + [film.S - 1]:
            run = (k - k0) * PER_STATE
            segs.append(("run", t0, t0 + run, k0, k))
            t0 += run
            if k != film.S - 1:
                segs.append(("hold", t0, t0 + HOLD + 2 * DIVE, k, k))
                t0 += HOLD + 2 * DIVE
            k0 = k
        self.segs, self.main_end = segs, t0
        self.duration = t0 + OUTRO

    def at(self, time):
        if time < INTRO:
            return {"t": 0.0, "phase": "intro", "p": time / INTRO, "dive": 0.0, "event": None}
        if time >= self.main_end:
            return {"t": self.film.S - 1.0, "phase": "outro", "p": (time - self.main_end) / OUTRO,
                    "dive": 0.0, "event": None}
        for kind, a, b, k0, k1 in self.segs:
            if a <= time < b:
                if kind == "run":
                    return {"t": k0 + (k1 - k0) * (time - a) / (b - a), "phase": "run", "dive": 0.0, "event": None}
                u = time - a
                dive = ease(u / DIVE) if u < DIVE + HOLD else 1 - ease((u - DIVE - HOLD) / DIVE)
                return {"t": float(k0), "phase": "hold", "dive": dive, "event": k0,
                        "p": u / (b - a)}
        return {"t": self.film.S - 1.0, "phase": "run", "dive": 0.0, "event": None}


class Renderer:
    def __init__(self, film, script):
        self.f, self.s = film, script
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.ctx = cairo.Context(self.surface)
        self.stage = (W * 0.5, H * 0.47, min(W, H) * 0.43)  # cx, cy, scale
        mods = np.array([fr["st"]["modularity"] for fr in film.F])
        gias = np.array([fr["st"]["giant_fraction"] for fr in film.F])
        self.expl = {k: film.explain(k) for k in script.event_holds}
        self.texpl = {k: film.type_explain(k) for k in script.type_holds}
        self.curves = [(mods - mods.min()) / (np.ptp(mods) or 1), (gias - gias.min()) / (np.ptp(gias) or 1)]

    # -- helpers ----------------------------------------------------------
    def text(self, s, x, y, size, rgb=(0.95, 0.95, 0.95), alpha=1.0, font=SERIF, bold=False, anchor="l"):
        c = self.ctx
        c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        w = c.text_extents(s).x_advance
        x = x - w if anchor == "r" else x - w / 2 if anchor == "c" else x
        c.set_source_rgba(*rgb, alpha)
        c.move_to(x, y)
        c.show_text(s)
        return w

    def scrim(self, y0, y1, alpha):
        """Dark band behind a title so the graph never shows through the letters."""
        c = self.ctx
        g = cairo.LinearGradient(0, y0, 0, y1)
        for stop, a_ in ((0, 0), (0.22, alpha), (0.78, alpha), (1, 0)):
            g.add_color_stop_rgba(stop, 0, 0, 0, a_)
        c.new_path(); c.rectangle(0, y0, W, y1 - y0); c.set_source(g); c.fill()

    def camera(self, cue):
        cx, cy, sc = self.stage
        drift = 1.0 + 0.05 * (cue["t"] / max(1, self.f.S - 1))   # slow push-in over the whole history
        zoom, fx, fy = drift, 0.0, 0.0
        if cue["event"] is not None:
            names = self.f.F[cue["event"]].get("notes", [])
            ids = [self.f.idx[n] for n in names if n in self.f.idx]
            if ids:
                fx, fy = self.f.xy[ids].mean(axis=0)
            zoom = drift * (1 + (1.1 if ids else 0.15) * cue["dive"])   # no focus notes: stay wide
            fx, fy = fx * cue["dive"], fy * cue["dive"]
        if cue["phase"] == "intro":
            zoom = 0.85 + 0.15 * ease(cue["p"])
        if cue["phase"] == "outro":
            zoom = drift - 0.12 * ease(cue["p"])
        return lambda x, y: (cx + (x - fx) * sc * zoom, cy + (y - fy) * sc * zoom), zoom

    # -- frame ------------------------------------------------------------
    def frame(self, time):
        f, c = self.f, self.ctx
        cue = self.s.at(time)
        t = cue["t"]
        k = int(math.floor(t))
        k1 = min(k + 1, f.S - 1)
        fr = t - k
        proj, zoom = self.camera(cue)
        c.set_source_rgb(0, 0, 0)
        c.paint()

        # presence with fades: a node or edge eases in over the state where it is born
        def blend(pres):
            return pres[k] * (1 - fr) + pres[k1] * fr

        n_alpha = blend(f.np_.astype(np.float32))
        e_alpha = blend(f.ep.astype(np.float32))
        deg = f.deg[k] * (1 - fr) + f.deg[k1] * fr
        n_alpha = n_alpha * np.clip(deg, 0, 1)          # orphans never shown
        intro_fade = 1.0
        if cue["phase"] == "intro":
            ts = cue["p"] * INTRO   # title card: graph rises; reading key: graph steps back behind the text
            intro_fade = ease(ts / 3) * (1 - 0.8 * ease((ts - 4.5) / 0.8) * (1 - ease((ts - 11.2) / 0.8)))
        P = np.array([proj(x, y) for x, y in f.xy])
        focus = set()
        if cue["event"] is not None:
            ex = self.expl.get(cue["event"], {"lit": set(), "out": set()})   # a type stop lights no note
            focus = {f.idx[n] for n in f.F[cue["event"]].get("notes", [])[:5] if n in f.idx} | ex["lit"] | ex["out"]
        dim = 1 - 0.6 * cue["dive"] if focus else 1.0

        # edges: associative faint, typed cyan; batched per alpha band
        c.set_line_width(0.9 if zoom < 1.5 else 1.3)
        for typed, rgb, base in ((False, (1, 1, 1), 0.085), (True, CYAN, 0.34)):
            sel = np.nonzero((e_alpha > 0.02) & (f.typed == typed))[0]
            for band in (0.25, 0.5, 0.75, 1.0):
                m = sel[(e_alpha[sel] <= band) & (e_alpha[sel] > band - 0.25)]
                if not len(m):
                    continue
                for j in m:
                    a, b = P[f.src[j]], P[f.dst[j]]
                    c.move_to(*a)
                    c.line_to(*b)
                c.set_source_rgba(*rgb, base * band * dim * intro_fade)
                c.stroke()
        if focus and cue["dive"] > 0:   # the event's own links, lit
            c.set_line_width(1.8)
            m = np.nonzero((e_alpha > 0.5) & (np.isin(f.src, list(focus)) | np.isin(f.dst, list(focus))))[0]
            for j in m:
                c.move_to(*P[f.src[j]])
                c.line_to(*P[f.dst[j]])
            c.set_source_rgba(*AMBER, 0.55 * cue["dive"])
            c.stroke()

        # nodes: colour cross-fades between the two states' communities
        rad = (1.8 + np.sqrt(deg) * 1.25) * min(zoom, 1.8) ** 0.5
        for i in np.nonzero(n_alpha > 0.01)[0]:
            r0, r1 = community_rgb(f.comm[k][i]), community_rgb(f.comm[k1][i])
            rgb = tuple(a * (1 - fr) + b * fr for a, b in zip(r0, r1))
            a = n_alpha[i] * intro_fade * (1.0 if i in focus else dim)
            x, y = P[i]
            c.arc(x, y, rad[i] * (0.4 + 0.6 * min(1, n_alpha[i] * 1.5)), 0, 2 * math.pi)
            c.set_source_rgba(*rgb, a)
            c.fill()
            age = t - f.born[i]
            if 0 <= age < 3:                              # hatching ring
                c.arc(x, y, rad[i] + 2 + age * 6, 0, 2 * math.pi)
                c.set_source_rgba(*AMBER, (1 - age / 3) * 0.8)
                c.set_line_width(1.5)
                c.stroke()

        if cue["event"] is not None:                      # notes leaving the core: red ring
            for i in ex["out"]:
                x, y = P[i]
                c.arc(x, y, rad[i] + 6, 0, 2 * math.pi)
                c.set_source_rgba(*RED, cue["dive"])
                c.set_line_width(2.5)
                c.stroke()

        # labels: hubs always, the event's notes during a stop
        hubs = np.argsort(-deg)[:9]
        for i in hubs:
            if n_alpha[i] > 0.5:
                x, y = P[i]
                self.text(f.N[i][0], x + 9, y + 4, 15, (0.85, 0.85, 0.85), 0.75 * dim * intro_fade, SANS)
        for i in focus:
            if n_alpha[i] > 0.3:
                x, y = P[i]
                self.text(f.N[i][0], x + 11, y + 6, 22, AMBER, cue["dive"], SANS, bold=True)

        self.hud(cue, k, t)
        return self.surface

    def hud(self, cue, k, t):
        f, c = self.f, self.ctx
        st = f.F[k]["st"]
        if cue["phase"] == "intro":
            ts = cue["p"] * INTRO
            if ts >= 5.0:
                self.key_card(ts - 5.0)
                return
            a = ease(ts / 1.2) * (1 - ease((ts - 4.2) / 0.8))
            self.scrim(H * 0.44 - 150, H * 0.44 + 190, 0.9 * a)
            self.text("La mémoire du graphe", W / 2, H * 0.44, 92, alpha=a, anchor="c")
            self.text("Une donnée devient mémoire quand elle change l'état du tout.", W / 2, H * 0.44 + 70, 34,
                      (0.7, 0.7, 0.7), a, anchor="c")
            self.text(f"personal knowledge graph · {f.S} états git · du {fr_date(f.F[0]['d'])} au {fr_date(f.F[-1]['d'])}",
                      W / 2, H * 0.44 + 120, 24, (0.55, 0.55, 0.55), a, SANS, anchor="c")
            return
        hud_a = 1.0 if cue["phase"] != "outro" else 1 - ease(cue["p"] * 3)
        # date, top left
        self.text(fr_date(f.F[k]["d"]), 64, 96, 54, alpha=hud_a)
        self.text(f.F[k]["s"][:70], 66, 134, 20, (0.55, 0.55, 0.55), hud_a, SANS)
        # counters, top right
        y = 80
        for label, val in (("notes", f"{st['nodes']:,}".replace(",", " ")),
                           ("liens", f"{st['edges']:,}".replace(",", " ")),
                           ("modularité", f"{st['modularity']:.2f}"),
                           ("composante géante", f"{st['giant_fraction'] * 100:.0f} %")):
            self.text(val, W - 64, y, 34, alpha=hud_a, anchor="r", bold=True)
            self.text(label, W - 64, y + 24, 17, (0.55, 0.55, 0.55), hud_a, SANS, anchor="r")
            y += 76
        # graph-type profile, right column: one line per type, gold when above its threshold
        row = f.rows[k]
        y = 420
        self.text("TYPE DE GRAPHE", W - 64, y, 14, (0.5, 0.5, 0.5), hud_a, SANS, anchor="r")
        for key in SHOWN_TYPES:
            _, label, _, _, low, high = f.types[key]
            on = bool(row["regime"][key])
            since = min((k - i for i, trs in f.type_changes.items() if i <= k and any(tr["type"] == key for tr in trs)),
                        default=99)
            flash = max(0.0, 1 - since / 12)                 # a change stays lit for a dozen states
            rgb = tuple(a_ + (b_ - a_) * flash for a_, b_ in zip(AMBER if on else (0.55, 0.55, 0.55), RED))
            y += 30
            self.text((high if on else low), W - 84, y, 19, rgb, hud_a, SANS, bold=on or flash > 0, anchor="r")
            c.new_path()
            c.arc(W - 68, y - 6, 4, 0, 2 * math.pi)
            c.set_source_rgba(*rgb, hud_a)
            c.fill() if on else (c.set_line_width(1.2), c.stroke())
        # timeline, on a fade so the zoomed graph passes under it
        g = cairo.LinearGradient(0, H - 190, 0, H)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(0.45, 0, 0, 0, 0.85 * hud_a)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.95 * hud_a)
        c.rectangle(0, H - 190, W, 190)
        c.set_source(g)
        c.fill()
        x0, x1, yb = 64, W - 64, H - 46
        xs = lambda i: x0 + (x1 - x0) * i / (f.S - 1)
        for curve, rgb, top in ((self.curves[0], (0.8, 0.8, 0.8), yb - 74), (self.curves[1], CYAN, yb - 34)):
            c.move_to(xs(0), top + 26 - curve[0] * 26)
            for i in range(1, f.S, 2):
                c.line_to(xs(i), top + 26 - curve[i] * 26)
            c.set_source_rgba(*rgb, 0.55 * hud_a)
            c.set_line_width(1.3)
            c.stroke()
        self.text("modularité", x0, yb - 80, 14, (0.6, 0.6, 0.6), hud_a, SANS)
        self.text("composante géante", x0, yb - 40, 14, (*CYAN,), hud_a, SANS)
        for i, fr in enumerate(f.F):
            if fr.get("ev"):
                x = xs(i)
                if fr["ev"] == "accommodation":
                    c.move_to(x, yb - 2); c.line_to(x + 5, yb + 5); c.line_to(x, yb + 12); c.line_to(x - 5, yb + 5)
                    c.close_path(); c.set_source_rgba(*RED, hud_a * (0.45 if i > t else 1)); c.fill()
                else:
                    c.arc(x, yb + 5, 2.5, 0, 2 * math.pi); c.set_source_rgba(*GREEN, hud_a * (0.45 if i > t else 1)); c.fill()
        for i in f.type_changes:                             # gold tick: the graph changes type
            c.rectangle(xs(i) - 1, yb - 14, 2, 10)
            c.set_source_rgba(*AMBER, hud_a * (0.45 if i > t else 1)); c.fill()
        c.rectangle(x0, yb + 18, (x1 - x0) * t / (f.S - 1), 3)
        c.set_source_rgba(*AMBER, hud_a); c.fill()
        # event card
        if cue["phase"] == "hold":
            self.event_card(cue) if cue["event"] in self.expl else self.type_card(cue)
        elif cue["phase"] == "run":
            # brief tag on non-held events as the playhead passes them
            for i in range(max(0, k - 6), k + 1):
                fr = f.F[i]
                if fr.get("ev") and i not in self.s.event_holds:
                    a = max(0.0, 1 - (t - i) / 6)
                    col = RED if fr["ev"] == "accommodation" else GREEN
                    zs = {s_: v for s_, v in fr["z"].items() if s_ != "growth"}
                    sig = max(zs, key=zs.get) if zs else ""
                    self.text(f"{fr['ev']} · {FR_SIGNAL.get(sig, sig)}", 66, 176, 24, col, a * hud_a, SANS, bold=True)
        if cue["phase"] == "outro":
            a = ease((cue["p"] - 0.2) * 2.5)
            acc = sum(1 for fr in f.F if fr.get("ev") == "accommodation")
            asm = sum(1 for fr in f.F if fr.get("ev") == "assimilation")
            self.scrim(H * 0.42 - 150, H * 0.42 + 320, 0.92 * a)
            self.text(f"{f.S} états · {acc + asm} changements notoires", W / 2, H * 0.42, 64, alpha=a, anchor="c")
            self.text(f"{acc} accommodations · {asm} assimilations", W / 2, H * 0.42 + 62, 34, (0.75, 0.75, 0.75), a, anchor="c")
            self.text(f"{sum(len(v) for v in f.type_changes.values())} changements de type de graphe",
                      W / 2, H * 0.42 + 108, 30, (0.75, 0.75, 0.75), a, anchor="c")
            self.text("Le reste a été stocké. Ceci a été mémorisé.", W / 2, H * 0.42 + 172, 30, AMBER, a, anchor="c")


def wrap(ctx, text, size, width, font=SANS):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    lines, cur = [], ""
    for w in text.split():
        trial = f"{cur} {w}".strip()
        if ctx.text_extents(trial).x_advance > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    return lines + [cur] if cur else lines


def _event_card(self, cue):
    """Left panel during a stop: what kind of change, what concretely moved, before -> after, reading."""
    f, c = self.f, self.ctx
    k = cue["event"]
    ex, fr = self.expl[k], f.F[k]
    u = cue["p"] * (HOLD + 2 * DIVE)                  # seconds into the stop
    step = lambda i: ease((u - 0.6 - 0.9 * i) / 0.5)  # lines arrive one after another
    x, y0, wd = 64, 205, 700
    rows = []
    for kind, txt in ex["lines"]:
        rows += [("line", l) for l in wrap(c, txt, 21, wd - 60)]
    reading = wrap(c, ex["reading"], 24, wd - 60, SERIF)
    hgt = 120 + 30 * len(rows) + 4 * 36 + 34 * len(reading) + 70
    out = ease(1 - (u - HOLD - DIVE) / DIVE) if u > HOLD + DIVE else 1.0
    c.rectangle(x, y0, wd, hgt); c.set_source_rgba(0, 0, 0, 0.8 * step(-1) * out); c.fill()
    c.rectangle(x, y0, 4, hgt); c.set_source_rgba(*RED, step(-1) * out); c.fill()
    y = y0 + 54
    title, col = ("Faux souvenir", (0.75, 0.75, 0.75)) if ex["incident"] else ("Accommodation", RED)
    self.text(title, x + 28, y, 44, col, step(-1) * out, bold=True)
    sigs = " · ".join(FR_SIGNAL.get(s, s) for s in ex["signals"][:3])
    y += 40
    self.text(sigs, x + 28, y, 24, alpha=step(0) * out)
    y += 34
    dl = fr.get("dl", {})
    self.text(f"Ce commit : +{dl.get('added', 0)} notes, +{dl.get('added_edges', 0)} liens, "
              f"−{dl.get('removed', 0)} notes, −{dl.get('removed_edges', 0)} liens",
              x + 28, y, 19, (0.6, 0.6, 0.6), step(0) * out, SANS)
    y += 14
    for i, (_, l) in enumerate(rows):
        y += 30
        self.text(l, x + 28, y, 21, (0.92, 0.92, 0.92), step(1 + i * 0.4) * out, SANS)
    y += 22
    base = 2 + 0.4 * len(rows)
    for i, (label, a_, b_) in enumerate(ex["before_after"]):
        y += 36
        al = step(base + 0.3 * i) * out
        changed = a_ != b_
        self.text(label, x + 28, y, 19, (0.6, 0.6, 0.6), al, SANS)
        self.text(a_, x + 330, y, 24, (0.7, 0.7, 0.7), al, bold=True)
        c.set_source_rgba(0.6, 0.6, 0.6, al); c.set_line_width(2)
        c.move_to(x + 412, y - 8); c.line_to(x + 440, y - 8); c.stroke()
        c.move_to(x + 432, y - 14); c.line_to(x + 441, y - 8); c.line_to(x + 432, y - 2); c.stroke()
        self.text(b_, x + 460, y, 24, AMBER if changed else (0.7, 0.7, 0.7), al, bold=True)
    y += 16
    for i, l in enumerate(reading):
        y += 34
        self.text(l, x + 28, y, 24, AMBER, step(base + 2 + 0.3 * i) * out)


def _key_card(self, ts):
    """Second intro card (7 s): how to read the film."""
    a = ease(ts / 0.8) * (1 - ease((ts - 6.2) / 0.8))
    cx, y = W / 2, H * 0.2
    self.scrim(y - 190, y + 62 * 7 + 170, 0.94 * a)   # the graph must not show through the text
    self.text("Comment lire ce film", cx, y, 60, alpha=a, anchor="c")
    items = [
        ((0.95, 0.95, 0.95), "Chaque image est un état du graphe : un commit git du vault."),
        ((0.95, 0.95, 0.95), "Un changement devient mémoire s'il surprend par sa structure, pas par sa taille."),
        (RED, "Losange rouge, accommodation : le schéma lui-même se réorganise (îlots qui fusionnent,"),
        (RED, "    communautés redécoupées, cœur du graphe qui change)."),
        (GREEN, "Point vert, assimilation : seuls les chemins bougent, dans un schéma qui tient."),
        (AMBER, "Cercle doré : note née à ce commit.   Lien cyan : relation typée de l'ontologie."),
        (AMBER, "Trait doré sur la frise : le graphe change de type (arbre, hypergraphe, hubs…)."),
    ]
    for i, (rgb, txt) in enumerate(items):
        y += 62
        self.text(txt, cx, y, 30, rgb, a * ease((ts - 0.5 - 0.5 * i) / 0.6), SERIF, anchor="c")


def _type_card(self, cue):
    """Left panel during a stop on a change of graph type: from -> to, the indicator, a reading."""
    c = self.ctx
    ex = self.texpl[cue["event"]]
    u = cue["p"] * (HOLD + 2 * DIVE)
    step = lambda i: ease((u - 0.6 - 0.9 * i) / 0.5)
    out = ease(1 - (u - HOLD - DIVE) / DIVE) if u > HOLD + DIVE else 1.0
    x, y0, wd = 64, 205, 700
    reading = wrap(c, ex["reading"], 24, wd - 60, SERIF)
    hgt = 330 + 34 * len(reading)
    c.rectangle(x, y0, wd, hgt); c.set_source_rgba(0, 0, 0, 0.8 * step(-1) * out); c.fill()
    c.rectangle(x, y0, 4, hgt); c.set_source_rgba(*AMBER, step(-1) * out); c.fill()
    y = y0 + 54
    self.text("Changement de type", x + 28, y, 44, AMBER, step(-1) * out, bold=True)
    y += 40
    self.text(ex["label"], x + 28, y, 24, alpha=step(0) * out)
    y += 62
    al = step(1) * out
    w = self.text(ex["from"], x + 28, y, 30, (0.7, 0.7, 0.7), al, bold=True)
    ax = x + 28 + w + 18
    c.set_source_rgba(0.6, 0.6, 0.6, al); c.set_line_width(2.5)
    c.move_to(ax, y - 10); c.line_to(ax + 36, y - 10); c.stroke()
    c.move_to(ax + 26, y - 18); c.line_to(ax + 37, y - 10); c.line_to(ax + 26, y - 2); c.stroke()
    y += 46
    self.text(ex["to"], x + 28, y, 38, AMBER, step(1.6) * out, bold=True)
    y += 52
    al = step(2.4) * out
    self.text(f"{ex['what']} (seuil {ex['threshold']:g})".replace(".", ","), x + 28, y, 19, (0.6, 0.6, 0.6), al, SANS)
    y += 34
    w = self.text(ex["before"], x + 28, y, 24, (0.7, 0.7, 0.7), al, bold=True)
    ax = x + 28 + w + 14
    c.set_source_rgba(0.6, 0.6, 0.6, al); c.set_line_width(2)
    c.move_to(ax, y - 8); c.line_to(ax + 28, y - 8); c.stroke()
    c.move_to(ax + 20, y - 14); c.line_to(ax + 29, y - 8); c.line_to(ax + 20, y - 2); c.stroke()
    self.text(ex["after"], ax + 44, y, 24, AMBER, al, bold=True)
    y += 16
    for i, l in enumerate(reading):
        y += 34
        self.text(l, x + 28, y, 24, AMBER, step(3.4 + 0.3 * i) * out)


Renderer.event_card = _event_card
Renderer.type_card = _type_card
Renderer.key_card = _key_card


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--preview", type=float, help="render one frame at this clip time (s) to PNG")
    a = ap.parse_args()
    film = Film(FILM)
    script = Script(film)
    r = Renderer(film, script)
    OUT.mkdir(parents=True, exist_ok=True)
    if a.preview is not None:
        p = OUT / f"preview_{a.preview:g}.png"
        r.frame(a.preview).write_to_png(str(p))
        return print(p, f"(clip {script.duration:.1f} s)")
    chapters = []
    t = INTRO
    for kind, s0, s1, k0, k1 in script.segs:
        if kind == "hold":
            fr = film.F[k0]
            if k0 in r.texpl:
                ex = r.texpl[k0]
                chapters.append({"time": round(s0, 2), "date": fr["d"][:10], "notes": [], "kind": "type",
                                 "title": f"{ex['label']} : {ex['from']} → {ex['to']}", "lines": [],
                                 "reading": ex["reading"], "incident": False, "signal": "type",
                                 "before_after": [[ex["what"], ex["before"], ex["after"]]]})
                continue
            ex = r.expl[k0]
            chapters.append({"time": round(s0, 2), "date": fr["d"][:10], "notes": fr.get("notes", [])[:5],
                             "lines": [t for _, t in ex["lines"]], "reading": ex["reading"],
                             "before_after": ex["before_after"], "incident": ex["incident"],
                             "signal": max(((s, v) for s, v in fr["z"].items() if s != "growth"), key=lambda kv: kv[1])[0]})
    (OUT / "chapters.json").write_text(json.dumps(chapters, ensure_ascii=False, indent=1))
    n = int(script.duration * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "clip.mp4")],
                          stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(bytes(r.frame(i / FPS).get_data()))
        if i % 30 == 0:
            print(f"\r{i}/{n} frames", end="", file=sys.stderr)
    ff.stdin.close()
    ff.wait()
    print(f"\n{OUT / 'clip.mp4'}  {script.duration:.1f} s, {n} frames", file=sys.stderr)


if __name__ == "__main__":
    main()
