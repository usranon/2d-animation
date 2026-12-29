"""Dry Canal (မြောင်းရူးကြီး) — Vertical 1080x1920 2D Stickman Myanmar Fable.
Uses techcm.core + techcm.film + techcm.stick + PangoCairo Noto Sans Myanmar subtitles.
"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from techcm import core as C
from techcm import film as F
from techcm import stick as st

# Switch engine cleanly to vertical 9:16 (1080x1920)
W, H = 1080, 1920
C.W, C.H = W, H
F.W, F.H = W, H
st.W, st.H = W, H
cairo = C.cairo

# PangoCairo for proper Myanmar Unicode shaping
HAS_PANGO = False
try:
    import gi
    gi.require_version("Pango", "1.0")
    gi.require_version("PangoCairo", "1.0")
    from gi.repository import Pango, PangoCairo
    HAS_PANGO = True
except Exception as e:
    print("Pango unavailable, falling back:", e)

# Load Burmese timing aligned from voice.wav
TIMING = json.loads((Path(__file__).resolve().parent / "timing.json").read_text(encoding="utf-8"))
PHRASES = TIMING["phrases"]
AUDIO_DUR = float(TIMING["audio_dur"])
DUR = round(AUDIO_DUR + 1.0, 2)

def P(i): return PHRASES[min(i, len(PHRASES) - 1)][0]
def PE(i): return PHRASES[min(i, len(PHRASES) - 1)][1]

film = F.Film(dur=DUR, fps=30, finish="stick", bg="#11131C", fade_in=0.5, fade_out=0.7, workdir=Path(__file__).resolve().parent)
VOICE = ROOT / "voice.wav"
if VOICE.exists():
    film.voice(str(VOICE))

# ---------- Burmese characters ----------
OLDMAN = dict(head="#F3E2C6", top="#EFE9D8", legs="#2F4D7A", hair=None, eye="#1A1622")
HEADMAN = dict(head="#F0D8BC", top="#F8F5EC", legs="#6B3FA0", hair="short", haircol="#1F1B24", eye="#1A1622")
FARMER_A = dict(head="#EED4B6", top="#C86D4B", legs="#2D5A4A", hair="short", haircol="#2A1F18", eye="#1A1622")
FARMER_B = dict(head="#F2D8BC", top="#D9A441", legs="#3A4A6B", hair=None, eye="#1A1622")
KID_A = dict(head="#F6E2C6", top="#4F9D69", legs="#2E4057", hair="short", haircol="#3A2418", eye="#1A1622")
KID_B = dict(head="#F6E2C6", top="#E07A5F", legs="#3D405B", hair="bun", haircol="#2A1D16", eye="#1A1622")

def khamauk(ctx, hx, hy, s=1.0):
    """Traditional conical Myanmar bamboo hat (ခမောက်)."""
    ctx.save(); ctx.translate(hx, hy - 34 * s); ctx.scale(s, s)
    C.poly(ctx, [(-92, 12), (0, -56), (92, 12)])
    ctx.set_source(C.lin(-90, -56, 90, 12, [(0, "#F6D98B"), (0.55, "#D9A441"), (1, "#A87424")]))
    ctx.fill_preserve(); C.stroke(ctx, "#3A2810", 5)
    for k in range(-3, 4):
        ctx.move_to(0, -54); ctx.line_to(k * 26, 12); C.stroke(ctx, "#8A5E1B", 2.2, 0.55)
    ctx.restore()

def beard(ctx, hx, hy, s=1.0):
    ctx.save(); ctx.translate(hx, hy); ctx.scale(s, s)
    C.poly(ctx, C.spline_pts([(-36, 8), (-28, 44), (0, 56), (28, 44), (36, 8), (18, 22), (0, 18), (-18, 22)], 5, True))
    C.fs(ctx, "#EAEAEA", "#3A3A44", 3)
    ctx.restore()

def longyi(ctx, hipx, hipy, s=1.0, col="#2C5D99", stripe="#8CC4F5"):
    ctx.save(); ctx.translate(hipx, hipy); ctx.scale(s, s)
    C.rrect(ctx, -34, -4, 68, 92, 8)
    C.fs(ctx, col, "#1A1622", 4.5)
    for lx in (-18, 0, 18):
        ctx.move_to(lx, -2); ctx.line_to(lx, 86); C.stroke(ctx, stripe, 3, 0.55)
    for ly in (20, 44, 68):
        ctx.move_to(-32, ly); ctx.line_to(32, ly); C.stroke(ctx, stripe, 3, 0.45)
    ctx.restore()

def gaung_baung(ctx, hx, hy, s=1.0):
    ctx.save(); ctx.translate(hx, hy); ctx.scale(s, s)
    C.rrect(ctx, -50, -54, 100, 32, 14); C.fs(ctx, "#F6E27F", "#3A2810", 4)
    C.ell(ctx, 48, -32, 16, 10); C.fs(ctx, "#F6E27F", "#3A2810", 3)
    # neat mustache
    ctx.move_to(-22, 14); ctx.curve_to(-10, 6, 10, 6, 22, 14); C.stroke(ctx, "#1F1B24", 6)
    ctx.restore()

def hoe(ctx, hx, hy, ang=0.0):
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang)
    ctx.move_to(-14, 100); ctx.line_to(24, -100); C.stroke(ctx, "#1A1622", 14)
    ctx.move_to(-14, 100); ctx.line_to(24, -100); C.stroke(ctx, "#9B6A3A", 8)
    C.poly(ctx, [(14, -96), (68, -74), (62, -56), (12, -80)]); C.fs(ctx, "#B8C2CC", "#1A1622", 4)
    ctx.restore()

def draw_old_man(ctx, x, y, s, t, face=1, mood="happy", hands=None, walk=None, tool_ang=None, rim="#FFE2B0", talk=False):
    pts = st.person(ctx, x, y, s, t, OLDMAN, face, mood, hands, walk, rim=rim, talk=talk)
    longyi(ctx, pts["hip"][0], pts["hip"][1], s, "#2C5D99", "#8CC4F5")
    beard(ctx, pts["head"][0], pts["head"][1], s)
    khamauk(ctx, pts["head"][0], pts["head"][1], s)
    if tool_ang is not None:
        hoe(ctx, pts["hand_r"][0], pts["hand_r"][1], tool_ang)
    return pts

def draw_headman(ctx, x, y, s, t, face=-1, mood="angry", hands=None, rim="#FFE2B0"):
    pts = st.person(ctx, x, y, s, t, HEADMAN, face, mood, hands, rim=rim, rim_side=-1)
    longyi(ctx, pts["hip"][0], pts["hip"][1], s, "#6B3FA0", "#E0B3FF")
    gaung_baung(ctx, pts["head"][0], pts["head"][1], s)
    return pts

def draw_villager(ctx, char, x, y, s, t, face=-1, mood="laugh", hands=None, lcol="#2D5A4A"):
    pts = st.person(ctx, x, y, s, t, char, face, mood, hands)
    longyi(ctx, pts["hip"][0], pts["hip"][1], s, lcol, "#E6E6FA")
    return pts

# ---------- Myanmar village environments ----------
def draw_sky(ctx, t, mode="day"):
    pal = {
        "day":    ("#4FA3D9", "#9DD6EE", "#F8EBC6"),
        "hot":    ("#D96B2B", "#F2A64B", "#FBE4A2"),
        "storm":  ("#1E2430", "#394354", "#626E80"),
        "golden": ("#3D6CA8", "#E69E6B", "#FCE0A2"),
        "dawn":   ("#4A78B5", "#8AC9E6", "#F7F0CE"),
    }[mode]
    ctx.set_source(C.lin(0, 0, 0, 960, [(0, pal[0]), (0.58, pal[1]), (1, pal[2])]))
    ctx.rectangle(0, 0, W, H); ctx.fill()
    if mode in ("day", "dawn", "golden"):
        sx, sy = (780, 320) if mode != "golden" else (760, 620)
        C.glow(ctx, sx, sy, 340, "#FFF4C4", 0.55)
        C.ell(ctx, sx, sy, 70, 70); C.fill(ctx, "#FFF8DC")
    elif mode == "hot":
        C.glow(ctx, 540, 310, 460, "#FFAE42", 0.65)
        C.ell(ctx, 540, 310, 92, 92); C.fill(ctx, "#FFD86B")
    # soft clouds
    r = C.rng(7)
    for i in range(4):
        cx = (r.uniform(-100, W + 400) + t * (10 + i * 3)) % (W + 500) - 250
        cy = r.uniform(160, 560)
        w = r.uniform(220, 380)
        C.rrect(ctx, cx, cy, w, 34, 17); C.fill(ctx, "#FFFFFF" if mode != "storm" else "#788496", 0.28 if mode != "storm" else 0.45)

def draw_hills(ctx, mode="day", hy=840):
    cols = {
        "day":    ("#5BA46E", "#428554"),
        "hot":    ("#B57A42", "#945E30"),
        "storm":  ("#2D3A3E", "#232D31"),
        "golden": ("#5B8F56", "#3E6E3C"),
        "dawn":   ("#4E9A6E", "#377B54"),
    }[mode]
    for l in (0, 1):
        pts = [(-40, H)] + [(x, hy + l * 85 - 95 * math.sin(x * 0.004 + l * 1.9) - 45 * math.cos(x * 0.011)) for x in range(-40, W + 80, 60)] + [(W + 40, H)]
        C.poly(ctx, pts); C.fill(ctx, cols[l])

def draw_hut(ctx, x, y, s=1.0, flooded=False):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if flooded: ctx.rotate(0.14)
    # stilts
    for sx in (-65, -20, 20, 65):
        ctx.move_to(sx, 0); ctx.line_to(sx, 65); C.stroke(ctx, "#4A321F", 10)
    # bamboo wall
    C.rrect(ctx, -78, -90, 156, 94, 6); C.fs(ctx, "#D4AE74", "#3A2814", 4)
    C.rrect(ctx, -20, -64, 40, 68, 4); C.fs(ctx, "#5C3D24", "#2B1B0F", 3)
    # thatched gable roof
    C.poly(ctx, [(-104, -84), (0, -166), (104, -84)]); C.fs(ctx, "#A67C3B", "#3A2810", 5)
    for k in range(-3, 4):
        ctx.move_to(0, -164); ctx.line_to(k * 28, -86); C.stroke(ctx, "#7A5826", 2.5, 0.6)
    ctx.restore()

def draw_ground_cracks(ctx, y0=980, col="#7A4C24"):
    r = C.rng(19)
    for i in range(18):
        x = r.uniform(40, W - 40); y = r.uniform(y0 + 30, H - 180)
        pts = [(x, y)]
        for _ in range(4):
            pts.append((pts[-1][0] + r.uniform(-70, 70), pts[-1][1] + r.uniform(-28, 48)))
        C.poly(ctx, pts, False); C.stroke(ctx, col, 4, 0.45)

def draw_canal(ctx, y0=1020, depth=1.0, stones=True, water=0.0, t=0.0, muddy=False):
    """Cross-section/perspective canal running right through the foreground."""
    # ground behind
    ctx.rectangle(0, y0 - 80, W, H - (y0 - 80))
    ctx.set_source(C.lin(0, y0 - 80, 0, H, [(0, "#C9934F" if not water or muddy else "#6BAE4F"), (1, "#8A5928" if not water or muddy else "#447C36")]))
    ctx.fill()
    if water == 0: draw_ground_cracks(ctx, y0)
    # canal trough
    half = 210 + 40 * depth
    pts = [(540 - half * 0.55, y0 - 40), (540 + half * 0.55, y0 - 40), (540 + half * 1.45, H + 40), (540 - half * 1.45, H + 40)]
    C.poly(ctx, pts)
    ctx.set_source(C.lin(0, y0, 0, H, [(0, "#5C3A21"), (1, "#3A2210")]))
    ctx.fill()
    # embankment stones
    if stones:
        for side in (-1, 1):
            for i in range(9):
                p = i / 8
                sx = 540 + side * C.lerp(half * 0.55, half * 1.38, p)
                sy = C.lerp(y0 - 30, H - 120, p)
                C.ell(ctx, sx, sy, 22 + 24 * p, 14 + 14 * p)
                C.fs(ctx, "#8E949E" if i % 2 else "#747A84", "#2A2E35", 3)
    # water inside canal
    if water > 0:
        wcol = ("#7A5430", "#4A2F16") if muddy else ("#2EA9DF", "#1A6B96")
        wpts = [(540 - half * 0.52 * water, y0 - 20), (540 + half * 0.52 * water, y0 - 20), (540 + half * 1.38, H + 40), (540 - half * 1.38, H + 40)]
        C.poly(ctx, wpts)
        ctx.set_source(C.lin(0, y0, 0, H, [(0, wcol[0]), (1, wcol[1])]))
        ctx.fill()
        # animated ripples flowing down toward camera
        for i in range(10):
            p = ((t * (1.2 if muddy else 0.45) + i * 0.1) % 1)
            ry = C.lerp(y0, H - 60, p)
            rw = C.lerp(40, 260, p)
            ctx.move_to(540 - rw, ry); ctx.line_to(540 + rw, ry)
            C.stroke(ctx, "#D4B896" if muddy else "#C4EEFF", 5 + 6 * p, 0.55 * (1 - p * 0.4))

def draw_village_well(ctx, x, y):
    C.ell(ctx, x, y + 60, 120, 26); C.fill(ctx, "#000000", 0.25)
    C.rrect(ctx, x - 95, y - 40, 190, 98, 12); C.fs(ctx, "#9CA3AF", "#2A2E35", 5)
    C.ell(ctx, x, y - 40, 95, 28); C.fs(ctx, "#6B7280", "#2A2E35", 5)
    C.ell(ctx, x, y - 38, 72, 18); C.fill(ctx, "#1E1B18")   # completely dry dark bottom!
    for sx in (-82, 82):
        ctx.move_to(x + sx, y - 40); ctx.line_to(x + sx, y - 220); C.stroke(ctx, "#5A3A20", 14)
    C.poly(ctx, [(x - 115, y - 210), (x, y - 265), (x + 115, y - 210)]); C.fs(ctx, "#8A5A2B", "#2B1B0F", 4)

# ---------- PangoCairo Burmese subtitle overlay ----------
def draw_mm_sub(ctx, txt, cy=1490):
    if not txt: return
    if HAS_PANGO:
        layout = PangoCairo.create_layout(ctx)
        layout.set_text(txt, -1)
        desc = Pango.FontDescription.from_string("Noto Sans Myanmar Bold 38")
        layout.set_font_description(desc)
        layout.set_alignment(Pango.Alignment.CENTER)
        layout.set_width(int(920 * Pango.SCALE))
        layout.set_wrap(Pango.WrapMode.WORD_CHAR)
        _, log = layout.get_pixel_extents()
        x0 = (W - 920) / 2
        y0 = cy - log.height / 2
        ctx.save()
        # soft shadow
        ctx.move_to(x0, y0 + 5)
        PangoCairo.layout_path(ctx, layout)
        C.src(ctx, "#000000", 0.55); ctx.fill()
        # crisp outline + bright yellow fill
        ctx.move_to(x0, y0)
        PangoCairo.layout_path(ctx, layout)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(11)
        C.src(ctx, "#1A120A", 0.96); ctx.stroke_preserve()
        C.src(ctx, "#FFD21F", 1.0); ctx.fill()
        ctx.restore()
    else:
        C.text(ctx, txt, W / 2, cy, 42, "#FFD21F", "sans", align="center", max_w=920)

@film.overlay
def subtitles(ctx, T, fi):
    for t0, t1, txt in PHRASES:
        if t0 - 0.03 <= T <= t1 + 0.12:
            draw_mm_sub(ctx, txt, 1510)
            break

# ---------- 10 vivid scenes timed to Charon's real voice ----------
@film.scene(0.0, P(3), name="old man digs")
def s1(ctx, t, S):
    C.Cam([(0, 540, 960, 1.0, 0), (S.dur, 540, 1020, 1.08, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "hot"); draw_hills(ctx, "hot", 820)
    draw_hut(ctx, 220, 900, 0.95); draw_hut(ctx, 880, 910, 0.9)
    draw_canal(ctx, 1010, depth=0.35, stones=False, water=0.0)
    swing = math.sin(t * 4.5)
    draw_old_man(ctx, 510, 1280, 1.35, S.T, 1, "neutral", hands=dict(r=(75 + swing * 22, 10 + swing * 35), l=(45, 25)), tool_ang=-0.4 + swing * 0.55)

@film.scene(P(3), P(6), name="villagers laugh", trans="fade", td=0.5)
def s2(ctx, t, S):
    C.Cam([(0, 540, 960, 1.0, 0), (S.dur, 540, 980, 1.08, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "hot"); draw_hills(ctx, "hot", 820)
    draw_canal(ctx, 1010, depth=0.45, stones=False, water=0.0)
    draw_old_man(ctx, 260, 1290, 1.25, S.T, 1, "neutral", hands=dict(r="hip"), tool_ang=-0.3)
    bob = math.sin(t * 7) * 6
    draw_villager(ctx, FARMER_A, 690, 1270 + bob, 1.15, S.T, -1, "laugh", hands=dict(r="point"), lcol="#2D5A4A")
    draw_villager(ctx, FARMER_B, 870, 1285 - bob, 1.12, S.T, -1, "laugh", hands=dict(r="wave"), lcol="#3A4A6B")

@film.scene(P(6), P(10), name="dig deeper stones", trans="fade", td=0.5)
def s3(ctx, t, S):
    C.Cam([(0, 540, 960, 1.08, 0), (S.dur, 540, 1040, 1.0, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "golden" if S.u > 0.5 else "day"); draw_hills(ctx, "golden" if S.u > 0.5 else "day", 820)
    draw_canal(ctx, 1000, depth=0.45 + 0.55 * S.u, stones=S.u > 0.35, water=0.0)
    swing = math.sin(t * 5.2)
    draw_old_man(ctx, 540, 1300, 1.35, S.T, -1 if S.u > 0.5 else 1, "happy", hands=dict(r=(70 + swing * 20, 15 + swing * 30)), tool_ang=0.25 + swing * 0.45)

@film.scene(P(10), P(13), name="5 years rain or shine", trans="fade", td=0.5)
def s4(ctx, t, S):
    storm = S.u > 0.45
    C.Cam([(0, 540, 960, 1.0, 0), (S.dur, 540, 990, 1.08, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "storm" if storm else "hot"); draw_hills(ctx, "storm" if storm else "hot", 820)
    draw_canal(ctx, 1010, depth=0.95, stones=True, water=0.0)
    draw_old_man(ctx, 320, 1290, 1.25, S.T, 1, "neutral", hands=dict(r="hip"), tool_ang=-0.2)
    draw_villager(ctx, KID_A, 690, 1280, 0.92, S.T, -1, "laugh", hands=dict(r="wave"), lcol="#2E4057")
    draw_villager(ctx, KID_B, 850, 1290, 0.9, S.T, -1, "laugh", hands=dict(r="point"), lcol="#3D405B")
    if storm: st.rain(ctx, S.T, 0.9)

@film.scene(P(13), P(17), name="headman asks", trans="fade", td=0.5)
def s5(ctx, t, S):
    C.Cam([(0, 540, 960, 1.0, 0), (S.dur, 540, 1040, 1.15, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "day"); draw_hills(ctx, "day", 820)
    draw_canal(ctx, 1010, depth=1.0, stones=True, water=0.0)
    draw_old_man(ctx, 340, 1295, 1.32, S.T, 1, "happy", hands=dict(r="wave" if S.u > 0.65 else "chin"), talk=S.u > 0.6)
    draw_headman(ctx, 760, 1295, 1.32, S.T, -1, "angry" if S.u < 0.6 else "think", hands=dict(r="point" if S.u < 0.6 else "hip"))

@film.scene(P(17), P(19), name="drought dry well", trans="fade", td=0.6)
def s6(ctx, t, S):
    C.Cam([(0, 540, 980, 1.0, 0), (S.dur, 540, 1120, 1.16, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "hot"); draw_hills(ctx, "hot", 820)
    ctx.rectangle(0, 940, W, H - 940); C.fill(ctx, "#C8924C")
    draw_ground_cracks(ctx, 940)
    draw_village_well(ctx, 540, 1210)
    draw_villager(ctx, FARMER_A, 250, 1300, 1.18, S.T, 1, "sad", hands=dict(r="head"), lcol="#2D5A4A")
    draw_villager(ctx, FARMER_B, 830, 1300, 1.18, S.T, -1, "worried", hands=dict(r="chest"), lcol="#3A4A6B")

@film.scene(P(19), P(23), name="monsoon flash flood", trans="dip", td=0.4)
def s7(ctx, t, S):
    cam = C.Cam([(0, 540, 960, 1.0, 0), (S.dur, 540, 1020, 1.12, 0, "io")], hand=10, bounds=(0, 0, W, H))
    cam.shake(1.2, 22, 0.7).apply(ctx, t)
    draw_sky(ctx, S.T, "storm"); draw_hills(ctx, "storm", 780)
    # surging muddy river flooding neighbor village
    wave_y = C.lerp(1120, 980, C.smooth(S.u))
    ctx.rectangle(0, 900, W, H - 900); C.fill(ctx, "#4A3A26")
    draw_hut(ctx, 260, 1120, 1.15, flooded=True); draw_hut(ctx, 810, 1160, 1.1, flooded=True)
    ctx.set_source(C.lin(0, wave_y, 0, H, [(0, "#7C542D"), (1, "#3E2611")]))
    pts = [(-40, H)] + [(x, wave_y + 26 * math.sin(x * 0.015 + S.T * 9)) for x in range(-40, W + 80, 40)] + [(W + 40, H)]
    C.poly(ctx, pts); ctx.fill()
    st.rain(ctx, S.T, 1.25)
    if 0.8 < t < 1.0 or 2.6 < t < 2.75: C.flash(ctx, 0.65, "#E0F2FE")

@film.scene(P(23), P(27), name="canal saves village", trans="fade", td=0.5)
def s8(ctx, t, S):
    C.Cam([(0, 540, 960, 1.0, 0), (S.dur, 540, 1020, 1.12, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "storm"); draw_hills(ctx, "storm", 800)
    draw_hut(ctx, 180, 930, 0.9); draw_hut(ctx, 900, 930, 0.9)
    draw_canal(ctx, 1000, depth=1.0, stones=True, water=1.0, t=S.T, muddy=S.u < 0.45)
    st.rain(ctx, S.T, 0.7)

@film.scene(P(27), P(30), name="sparkling pond saved", trans="fade", td=0.7)
def s9(ctx, t, S):
    C.Cam([(0, 540, 960, 1.08, 0), (S.dur, 540, 980, 1.0, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "dawn"); draw_hills(ctx, "dawn", 810)
    # lush green village + shimmering blue reservoir pond
    ctx.rectangle(0, 900, W, H - 900); C.fill(ctx, "#5BAA4B")
    draw_hut(ctx, 210, 940, 0.95); draw_hut(ctx, 870, 940, 0.95)
    C.ell(ctx, 540, 1230, 410, 175)
    ctx.set_source(C.rad(540, 1210, 40, 410, [(0, "#5CD4F7"), (0.7, "#2494C8"), (1, "#18648E")])); ctx.fill()
    for i in range(4):
        rp = ((S.T * 0.4 + i * 0.25) % 1)
        C.ell(ctx, 540, 1230, 60 + 260 * rp, 25 + 110 * rp); C.stroke(ctx, "#D4F5FF", 4, 0.55 * (1 - rp))
    draw_villager(ctx, FARMER_A, 180, 1300, 1.05, S.T, 1, "happy", hands=dict(r="wave"), lcol="#2D5A4A")
    draw_villager(ctx, KID_A, 900, 1300, 0.9, S.T, -1, "laugh", hands=dict(r="up"), lcol="#2E4057")

@film.scene(P(30), DUR, name="wise old man smiles", trans="fade", td=0.6)
def s10(ctx, t, S):
    C.Cam([(0, 540, 980, 1.0, 0), (S.dur, 540, 1060, 1.16, 0, "io")], bounds=(0, 0, W, H)).apply(ctx, t)
    draw_sky(ctx, S.T, "golden"); draw_hills(ctx, "golden", 820)
    draw_canal(ctx, 1010, depth=1.0, stones=True, water=1.0, t=S.T, muddy=False)
    draw_old_man(ctx, 340, 1295, 1.36, S.T, 1, "happy", hands=dict(r="wave"), talk=S.u > 0.35, rim="#FFE9A8")
    draw_headman(ctx, 760, 1295, 1.34, S.T, -1, "shock" if S.u < 0.45 else "happy", hands=dict(r="point" if S.u < 0.45 else "chest"), rim="#FFE9A8")

# ---------- sound beds & subtle SFX ----------
film.bed("rain", P(19), P(27), 0.75)
film.bed("warm", P(27), DUR, 0.38)
film.cue(P(19), "whoosh", dur=0.7, gain=0.55)
film.cue(P(20), "impact", gain=0.6)
film.cue(P(23), "whoosh", dur=0.6, gain=0.45)
film.cue(P(27), "swish", gain=0.45)

if __name__ == "__main__":
    film.run()
