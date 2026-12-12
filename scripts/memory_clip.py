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
INTRO, OUTRO = 5.0, 7.0
PER_STATE = 4 / FPS          # base speed: 4 frames per git state
HOLD, DIVE = 2.6, 0.9        # stop on an event, camera move in/out
N_HOLDS = 9                  # the strongest accommodations get a full stop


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

    def holds(self):
        """The N_HOLDS strongest accommodations, by structural surprise."""
        acc = [(max(v for s, v in f["z"].items() if s != "growth"), k)
               for k, f in enumerate(self.F) if f.get("ev") == "accommodation"]
        return sorted(k for _, k in sorted(acc, reverse=True)[:N_HOLDS])


class Script:
    """Maps clip time (s) -> (state position t, camera zoom, camera centre, hold state)."""

    def __init__(self, film):
        self.film = film
        self.hold_states = film.holds()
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

    def camera(self, cue):
        cx, cy, sc = self.stage
        drift = 1.0 + 0.05 * (cue["t"] / max(1, self.f.S - 1))   # slow push-in over the whole history
        zoom, fx, fy = drift, 0.0, 0.0
        if cue["event"] is not None:
            names = self.f.F[cue["event"]].get("notes", [])
            ids = [self.f.idx[n] for n in names if n in self.f.idx]
            if ids:
                fx, fy = self.f.xy[ids].mean(axis=0)
            zoom = drift * (1 + 1.1 * cue["dive"])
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
        intro_fade = ease(cue["p"] * 1.6) if cue["phase"] == "intro" else 1.0
        P = np.array([proj(x, y) for x, y in f.xy])
        focus = set()
        if cue["event"] is not None:
            focus = {f.idx[n] for n in f.F[cue["event"]].get("notes", []) if n in f.idx}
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
            a = ease(cue["p"] * 2) * (1 - ease((cue["p"] - 0.75) * 4))
            self.text("La mémoire du graphe", W / 2, H * 0.44, 92, alpha=a, anchor="c")
            self.text("Une donnée devient mémoire quand elle change l'état du tout.", W / 2, H * 0.44 + 70, 34,
                      (0.7, 0.7, 0.7), a, anchor="c")
            self.text(f"personal knowledge graph · {f.S} états git · {fr_date(f.F[0]['d'])} → {fr_date(f.F[-1]['d'])}",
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
        c.rectangle(x0, yb + 18, (x1 - x0) * t / (f.S - 1), 3)
        c.set_source_rgba(*AMBER, hud_a); c.fill()
        # event card
        if cue["phase"] == "hold":
            fr = f.F[cue["event"]]
            a = cue["dive"]
            sig, z = max(((s, v) for s, v in fr["z"].items() if s != "growth"), key=lambda kv: kv[1])
            c.rectangle(64, H * 0.60, 640, 170)
            c.set_source_rgba(0, 0, 0, 0.72 * a); c.fill()
            c.rectangle(64, H * 0.60, 4, 170); c.set_source_rgba(*RED, a); c.fill()
            self.text("Accommodation", 92, H * 0.60 + 52, 44, RED, a, bold=True)
            self.text(f"{FR_SIGNAL.get(sig, sig)}  ·  surprise z = {z:.0f}", 92, H * 0.60 + 96, 26, alpha=a)
            dl = fr.get("dl", {})
            self.text(f"+{dl.get('added', 0)} notes · +{dl.get('added_edges', 0)} liens · "
                      f"−{dl.get('removed_edges', 0)} liens", 92, H * 0.60 + 136, 20, (0.6, 0.6, 0.6), a, SANS)
        elif cue["phase"] == "run":
            # brief tag on non-held events as the playhead passes them
            for i in range(max(0, k - 6), k + 1):
                fr = f.F[i]
                if fr.get("ev") and i not in self.s.hold_states:
                    a = max(0.0, 1 - (t - i) / 6)
                    col = RED if fr["ev"] == "accommodation" else GREEN
                    self.text(fr["ev"], 66, 176, 24, col, a * hud_a, SANS, bold=True)
        if cue["phase"] == "outro":
            a = ease((cue["p"] - 0.2) * 2.5)
            acc = sum(1 for fr in f.F if fr.get("ev") == "accommodation")
            asm = sum(1 for fr in f.F if fr.get("ev") == "assimilation")
            self.text(f"{f.S} états · {acc + asm} changements notoires", W / 2, H * 0.42, 64, alpha=a, anchor="c")
            self.text(f"{acc} accommodations · {asm} assimilations", W / 2, H * 0.42 + 62, 34, (0.75, 0.75, 0.75), a, anchor="c")
            self.text("Le reste a été stocké. Ceci a été mémorisé.", W / 2, H * 0.42 + 130, 30, AMBER, a, anchor="c")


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
            chapters.append({"time": round(s0, 2), "date": fr["d"][:10], "notes": fr.get("notes", [])[:5],
                             "signal": max(((s, v) for s, v in fr["z"].items() if s != "growth"), key=lambda kv: kv[1])[0]})
    (OUT / "chapters.json").write_text(json.dumps(chapters, ensure_ascii=False, indent=1))
    n = int(script.duration * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "clip.mp4")],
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
