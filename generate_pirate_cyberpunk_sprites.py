#!/usr/bin/env python3
"""
generate_pirate_cyberpunk_sprites.py

Generates Poptropica-style pirate-cyberpunk character SVG sprite pieces
for skeletal rig import into Godot 4.

Run from the Godot project root:
    python generate_pirate_cyberpunk_sprites.py

Output: assets/sprites/player_pieces/  (= res://assets/sprites/player_pieces/)
Parts:  head.svg | pirate_hat.svg | torso.svg | limb.svg
        arm.svg  | leg.svg        | peg_leg.svg  (game-pixel rig pieces)
"""

import subprocess, sys, os, math

# ── Auto-install svgwrite if missing ─────────────────────────────────────────
try:
    import svgwrite
except ImportError:
    print("[setup] Installing svgwrite ...")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "svgwrite"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    import svgwrite

# ── Output dir (mirrors res://assets/sprites/player_pieces/) ─────────────────
OUTPUT_DIR = os.path.join("assets", "sprites", "player_pieces")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def out(name: str) -> str:
    return os.path.join(OUTPUT_DIR, name)

# ── Colour palette ────────────────────────────────────────────────────────────
S   = "#F5C28A"   # skin
SD  = "#D4956B"   # skin shadow
SS  = "#7A4A2A"   # skin stroke
EW  = "#F8F8FF"   # eye white
PL  = "#1A0A2E"   # deep purple (pupil / hat body)
CB  = "#00D4FF"   # cyber blue
CG  = "#80FFFF"   # cyber glow (bright)
CD  = "#004E77"   # cyber dim ring
HT  = "#FF6B35"   # hat trim neon orange
HB  = "#0D0520"   # hat brim dark
CM  = "#1F2937"   # coat mid-tone
CE  = "#374151"   # coat edge / armour plate
ML  = "#4B5563"   # metal dark
MH  = "#9CA3AF"   # metal highlight
BK  = "#000000"   # black
WH  = "#FFFFFF"   # white

# ── Shared helpers ────────────────────────────────────────────────────────────

def pill(dwg, cx, cy, rw, rh, fill, stroke=BK, sw=2, **kw):
    """Rounded capsule via ellipse."""
    return dwg.ellipse(center=(cx, cy), r=(rw, rh),
                       fill=fill, stroke=stroke, stroke_width=sw, **kw)


def rrect(dwg, x, y, w, h, rx=6, ry=6, fill=ML, stroke=BK, sw=1.5, **kw):
    """Rounded rectangle."""
    return dwg.rect(insert=(x, y), size=(w, h),
                    rx=rx, ry=ry,
                    fill=fill, stroke=stroke, stroke_width=sw, **kw)


def soft_glow(g, dwg, cx, cy, r, color, steps=3):
    """Stack translucent circles to fake a neon glow bloom."""
    for i in range(steps, 0, -1):
        g.add(dwg.circle(
            center=(cx, cy),
            r=r + i * 4,
            fill=color,
            opacity=str(round(0.06 * i, 2)),
        ))


# ══════════════════════════════════════════════════════════════════════════════
#  HEAD
# ══════════════════════════════════════════════════════════════════════════════
def make_head() -> None:
    dwg = svgwrite.Drawing(out("head.svg"), size=("200px", "170px"),
                           viewBox="0 0 200 170")

    # ── Skull oval ────────────────────────────────────────────────────────────
    base = dwg.g(id="skull_base")
    base.add(dwg.ellipse(center=(101, 93), r=(83, 64),
                         fill=SD, opacity="0.30"))      # drop shadow
    base.add(dwg.ellipse(center=(100, 90), r=(83, 64),
                         fill=S, stroke=SS, stroke_width=2))
    dwg.add(base)

    # ── Ear bumps ─────────────────────────────────────────────────────────────
    ears = dwg.g(id="ears")
    for side in (-83, 83):
        ears.add(dwg.ellipse(center=(100 + side, 90), r=(10, 17),
                             fill=S, stroke=SS, stroke_width=1.5))
    dwg.add(ears)

    # ── Left eye — classic cartoon ────────────────────────────────────────────
    el = dwg.g(id="eye_left")
    el.add(dwg.ellipse(center=(65, 84), r=(17, 15),
                       fill=EW, stroke=SS, stroke_width=1.5))
    el.add(dwg.circle(center=(66, 85), r=10, fill="#3B1FA0"))   # iris
    el.add(dwg.circle(center=(66, 85), r=6,  fill=PL))          # pupil
    el.add(dwg.circle(center=(60, 79), r=3.5, fill=WH))         # main highlight
    el.add(dwg.circle(center=(70, 80), r=1.5, fill=WH, opacity="0.70"))
    # upper eyelid arc
    el.add(dwg.path(d="M 48 83 Q 65 62 82 83",
                    fill="none", stroke=SS, stroke_width=3,
                    **{"stroke-linecap": "round"}))
    dwg.add(el)

    # ── Right eye — cyberpunk lens ────────────────────────────────────────────
    lx, ly = 135, 84
    er = dwg.g(id="eye_right_cyber")
    # neon bloom (faked with stacked low-opacity circles)
    soft_glow(er, dwg, lx, ly, 17, CB, steps=3)
    # housing disc
    er.add(dwg.circle(center=(lx, ly), r=17,
                      fill=PL, stroke=CB, stroke_width=2.5))
    # concentric data rings
    er.add(dwg.circle(center=(lx, ly), r=13,
                      fill="none", stroke=CB, stroke_width=1.5, opacity="0.90"))
    er.add(dwg.circle(center=(lx, ly), r=9,
                      fill="none", stroke=CD, stroke_width=1.0, opacity="0.70"))
    # 8 tick marks at cardinal + diagonal positions
    for i in range(8):
        a = math.radians(i * 45)
        x1 = round(lx + 13.5 * math.cos(a), 2)
        y1 = round(ly + 13.5 * math.sin(a), 2)
        x2 = round(lx + 17.5 * math.cos(a), 2)
        y2 = round(ly + 17.5 * math.sin(a), 2)
        er.add(dwg.line(start=(x1, y1), end=(x2, y2),
                        stroke=CB, stroke_width=1.5))
    # central iris glow
    er.add(dwg.circle(center=(lx, ly), r=5.0, fill=CG))
    er.add(dwg.circle(center=(lx, ly), r=2.5, fill=WH))
    # horizontal scan line
    er.add(dwg.line(start=(lx - 13, ly), end=(lx + 13, ly),
                    stroke=CB, stroke_width=0.8, opacity="0.55"))
    # monocle clip arc (upper frame, metallic)
    er.add(dwg.path(
        d=f"M {lx-12} {ly-13} A 17 17 0 0 1 {lx+12} {ly-13}",
        fill="none", stroke=MH, stroke_width=3.5,
        **{"stroke-linecap": "round"}))
    dwg.add(er)

    # ── Mouth — confident smirk ───────────────────────────────────────────────
    mouth = dwg.g(id="mouth")
    mouth.add(dwg.path(d="M 86 117 Q 100 130 116 117",
                       fill="none", stroke=SS, stroke_width=2.5,
                       **{"stroke-linecap": "round"}))
    dwg.add(mouth)

    dwg.save()
    print("[OK] head.svg")


# ══════════════════════════════════════════════════════════════════════════════
#  PIRATE HAT
# ══════════════════════════════════════════════════════════════════════════════
def make_hat() -> None:
    dwg = svgwrite.Drawing(out("pirate_hat.svg"), size=("240px", "200px"),
                           viewBox="0 0 240 200")

    # ── Wide brim ─────────────────────────────────────────────────────────────
    brim = dwg.g(id="brim")
    brim.add(dwg.ellipse(center=(120, 158), r=(104, 24),
                         fill=HB, stroke=BK, stroke_width=2))
    # neon trim — glow layer then solid
    brim.add(dwg.ellipse(center=(120, 158), r=(104, 24),
                         fill="none", stroke=HT, stroke_width=9, opacity="0.18"))
    brim.add(dwg.ellipse(center=(120, 158), r=(104, 24),
                         fill="none", stroke=HT, stroke_width=2.5))
    dwg.add(brim)

    # ── Tricorn body: three swept peaks connected by curves ───────────────────
    body = dwg.g(id="hat_body")
    bp = (
        "M 120 16 "
        "C 158 18 206 50 218 84 "
        "C 228 110 222 136 208 150 "
        "C 185 160 155 162 120 162 "
        "C  85 162  55 160  32 150 "
        "C  18 136  12 110  22  84 "
        "C  34  50  82  18 120  16 Z"
    )
    body.add(dwg.path(d=bp, fill=PL, stroke=BK, stroke_width=2))
    # interior sheen panel
    body.add(dwg.path(
        d=(
            "M 120 34 C 152 36 190 62 200 94 "
            "C 207 118 200 140 186 150 "
            "C 164 158 140 158 120 158 "
            "C 100 158  76 158  54 150 "
            "C  40 140  33 118  40  94 "
            "C  50  62  88  36 120  34 Z"
        ),
        fill=HB, opacity="0.42",
    ))
    dwg.add(body)

    # ── Neon band following the inner brim seam ───────────────────────────────
    trim = dwg.g(id="trim_band")
    tp = "M 34 148 C 62 140 92 136 120 136 C 148 136 178 140 206 148"
    trim.add(dwg.path(d=tp, fill="none", stroke=HT, stroke_width=10,
                      opacity="0.16", **{"stroke-linecap": "round"}))
    trim.add(dwg.path(d=tp, fill="none", stroke=HT, stroke_width=3.0,
                      **{"stroke-linecap": "round"}))
    dwg.add(trim)

    # ── Cyber-skull emblem (front centre) ─────────────────────────────────────
    skull = dwg.g(id="skull_emblem")
    sx, sy = 120, 102
    # cranium
    skull.add(dwg.ellipse(center=(sx, sy - 3), r=(13, 12),
                          fill=HB, stroke=HT, stroke_width=1.5))
    # jaw
    skull.add(rrect(dwg, sx - 9, sy + 7, 18, 10, rx=4, ry=4,
                    fill=HB, stroke=HT, sw=1.5))
    # eye sockets glowing blue
    skull.add(dwg.ellipse(center=(sx - 4, sy - 3), r=(3.5, 3.5), fill=CB))
    skull.add(dwg.ellipse(center=(sx + 4, sy - 3), r=(3.5, 3.5), fill=CB))
    # tooth marks
    for tx in (sx - 6, sx - 2, sx + 2, sx + 6):
        skull.add(dwg.line(start=(tx, sy + 7), end=(tx, sy + 17),
                           stroke=HT, stroke_width=1))
    dwg.add(skull)

    dwg.save()
    print("[OK] pirate_hat.svg")


# ══════════════════════════════════════════════════════════════════════════════
#  TORSO
# ══════════════════════════════════════════════════════════════════════════════
def make_torso() -> None:
    dwg = svgwrite.Drawing(out("torso.svg"), size=("180px", "240px"),
                           viewBox="0 0 180 240")

    # ── Coat silhouette: wide shoulders, nipped waist, flaring hem ────────────
    coat = dwg.g(id="coat_body")
    cp = (
        "M 90 22 "
        "C 140 20 165 44 168 80 "
        "C 172 114 158 136 153 160 "
        "C 148 184 144 210 138 226 "
        "C 118 234  62 234  42 226 "
        "C  36 210  32 184  27 160 "
        "C  22 136   8 114  12  80 "
        "C  15  44  40  20  90  22 Z"
    )
    coat.add(dwg.path(d=cp, fill="#111827", stroke=BK, stroke_width=2))
    # mid-tone chest panel
    coat.add(dwg.path(
        d=(
            "M 90 30 C 132 28 154 52 156 86 "
            "C 158 116 144 136 140 158 "
            "C 130 168  50 168  40 158 "
            "C  36 136  22 116  24  86 "
            "C  26  52  48  28  90  30 Z"
        ),
        fill=CM, opacity="0.88",
    ))
    dwg.add(coat)

    # ── V-lapels ──────────────────────────────────────────────────────────────
    lapels = dwg.g(id="lapels")
    lapels.add(dwg.path(d="M 90 42 L 50 78 L 63 106 L 90 86 Z",
                        fill=CE, stroke=BK, stroke_width=1))
    lapels.add(dwg.path(d="M 90 42 L 130 78 L 117 106 L 90 86 Z",
                        fill=CE, stroke=BK, stroke_width=1))
    # neon lapel edge
    lapels.add(dwg.line(start=(50, 78), end=(63, 106),
                        stroke=CB, stroke_width=1.5, opacity="0.75"))
    lapels.add(dwg.line(start=(130, 78), end=(117, 106),
                        stroke=CB, stroke_width=1.5, opacity="0.75"))
    dwg.add(lapels)

    # ── Horizontal armour plating lines ───────────────────────────────────────
    plates = dwg.g(id="armour_plates")
    for yl in (118, 138, 158, 178, 200):
        taper = (yl - 118) * 0.10
        plates.add(dwg.line(
            start=(24 + taper, yl),
            end=(156 - taper, yl),
            stroke=CE, stroke_width=1.2, opacity="0.65",
        ))
    dwg.add(plates)

    # ── Shoulder neon trim (follows outer silhouette) ─────────────────────────
    sht = dwg.g(id="shoulder_trim")
    sht.add(dwg.path(d="M 12 80 C 15 44 40 20 90 22",
                     fill="none", stroke=CB, stroke_width=2.0, opacity="0.75",
                     **{"stroke-linecap": "round"}))
    sht.add(dwg.path(d="M 168 80 C 165 44 140 20 90 22",
                     fill="none", stroke=CB, stroke_width=2.0, opacity="0.75",
                     **{"stroke-linecap": "round"}))
    dwg.add(sht)

    # ── Belt & neon buckle ────────────────────────────────────────────────────
    belt = dwg.g(id="belt")
    belt.add(rrect(dwg, 32, 172, 116, 15, rx=3, ry=3,
                   fill=ML, stroke=BK, sw=1))
    belt.add(rrect(dwg, 79, 170, 22, 19, rx=3, ry=3,
                   fill=CB, stroke=BK, sw=1, opacity="0.90"))
    belt.add(rrect(dwg, 84, 175, 12, 9, rx=2, ry=2,
                   fill="#111827", stroke="none", sw=0))
    for bx in (52, 72, 108, 128):
        belt.add(dwg.circle(center=(bx, 179), r=2.5,
                            fill="#6B7280", stroke=BK, stroke_width=0.5))
    dwg.add(belt)

    dwg.save()
    print("[OK] torso.svg")


# ══════════════════════════════════════════════════════════════════════════════
#  LIMBS  — all pieces in one grouped SVG
#  Left column  (cx ≈  75): skin/organic versions
#  Right column (cx ≈ 230): mechanical / metal versions
# ══════════════════════════════════════════════════════════════════════════════
def make_limbs() -> None:
    dwg = svgwrite.Drawing(out("limb.svg"), size=("330px", "440px"),
                           viewBox="0 0 330 440")

    def lbl(x: int, y: int, text: str) -> None:
        dwg.add(dwg.text(
            text, insert=(x, y),
            style="font-family:monospace;font-size:9px;fill:#777777",
        ))

    # ── UPPER ARM — organic skin (cx 75) ──────────────────────────────────────
    ua_s = dwg.g(id="upper_arm_skin")
    ua_s.add(pill(dwg, 75, 62, 24, 50, S, SS))
    ua_s.add(dwg.ellipse(center=(75, 108), r=(24, 8),   # sleeve band
                         fill=CM, stroke=BK, stroke_width=1))
    ua_s.add(dwg.ellipse(center=(75, 108), r=(24, 8),
                         fill="none", stroke=CB, stroke_width=1.5, opacity="0.80"))
    dwg.add(ua_s)
    lbl(46, 127, "upper arm (skin)")

    # ── UPPER ARM — mechanical (cx 230) ───────────────────────────────────────
    ua_m = dwg.g(id="upper_arm_mech")
    ua_m.add(pill(dwg, 230, 62, 24, 50, ML))
    ua_m.add(dwg.ellipse(center=(222, 52), r=(8, 22),   # specular sheen
                         fill=MH, opacity="0.22"))
    for yr in (52, 76):                                  # segment rings
        ua_m.add(dwg.ellipse(center=(230, yr), r=(24, 5),
                             fill="none", stroke=CB, stroke_width=1.8, opacity="0.80"))
    dwg.add(ua_m)
    lbl(196, 127, "upper arm (mech)")

    # ── FOREARM — organic (cx 75) ─────────────────────────────────────────────
    fa_s = dwg.g(id="forearm_skin")
    fa_s.add(pill(dwg, 75, 198, 20, 43, S, SS))
    fa_s.add(rrect(dwg, 55, 232, 40, 12, rx=5, ry=5,
                   fill=CM, stroke=BK, sw=1))            # wrist cuff
    fa_s.add(rrect(dwg, 55, 232, 40, 12, rx=5, ry=5,
                   fill="none", stroke=CB, sw=1.5, opacity="0.80"))
    dwg.add(fa_s)
    lbl(50, 258, "forearm (skin)")

    # ── FOREARM — mechanical (cx 230) ─────────────────────────────────────────
    fa_m = dwg.g(id="forearm_mech")
    fa_m.add(pill(dwg, 230, 198, 20, 43, ML))
    fa_m.add(dwg.ellipse(center=(222, 190), r=(6, 20),
                         fill=MH, opacity="0.20"))
    for yr2 in (178, 200, 220):
        fa_m.add(dwg.ellipse(center=(230, yr2), r=(20, 4),
                             fill="none", stroke=CB, stroke_width=1.5, opacity="0.75"))
    dwg.add(fa_m)
    lbl(196, 258, "forearm (mech)")

    # ── THIGH — organic (cx 75) ───────────────────────────────────────────────
    th_s = dwg.g(id="thigh_skin")
    th_s.add(pill(dwg, 75, 323, 26, 50, S, SS))
    th_s.add(dwg.ellipse(center=(75, 350), r=(26, 20),  # trouser lower
                         fill="#111827", opacity="0.82"))
    dwg.add(th_s)
    lbl(50, 385, "thigh (skin)")

    # ── PEG LEG — mechanical (cx 230) ────────────────────────────────────────
    peg = dwg.g(id="peg_leg_mech")
    # top cap ellipse
    peg.add(dwg.ellipse(center=(230, 285), r=(22, 7),
                        fill=ML, stroke=BK, stroke_width=1.5))
    # main cylinder
    peg.add(dwg.rect(insert=(208, 285), size=(44, 88),
                     fill=ML, stroke=BK, stroke_width=1.5))
    # specular sheen stripe
    peg.add(dwg.rect(insert=(210, 290), size=(10, 78),
                     fill=MH, opacity="0.20", stroke="none", stroke_width=0))
    # bottom cap ellipse
    peg.add(dwg.ellipse(center=(230, 373), r=(22, 7),
                        fill=ML, stroke=BK, stroke_width=1.5))
    # neon segment rings
    for yr3 in (310, 332, 356):
        peg.add(dwg.rect(insert=(208, yr3 - 4), size=(44, 8),   # glow fill
                         fill=CB, opacity="0.12", stroke="none", stroke_width=0))
        peg.add(dwg.line(start=(208, yr3), end=(252, yr3),
                         stroke=CB, stroke_width=2.0, opacity="0.90"))
    # spike tip (triangle)
    peg.add(dwg.polygon(
        points=[(208, 373), (252, 373), (230, 412)],
        fill=ML, stroke=BK, stroke_width=1.5,
    ))
    # glowing tip dot
    peg.add(dwg.circle(center=(230, 411), r=4.5, fill=CB, opacity="0.90"))
    peg.add(dwg.circle(center=(230, 411), r=2.5, fill=WH, opacity="0.75"))
    dwg.add(peg)
    lbl(196, 425, "peg leg (mech)")

    # ── BOOT — organic / coat (cx 75, below thigh) ───────────────────────────
    boot = dwg.g(id="boot_skin")
    boot.add(rrect(dwg, 53, 388, 44, 30, rx=8, ry=8,   # shaft
                   fill=CM, stroke=BK, sw=1.5))
    boot.add(rrect(dwg, 49, 412, 52, 14, rx=5, ry=5,   # sole
                   fill="#111827", stroke=BK, sw=1.5))
    boot.add(rrect(dwg, 53, 388, 44, 30, rx=8, ry=8,   # neon trim overlay
                   fill="none", stroke=CB, sw=1.0, opacity="0.60"))
    dwg.add(boot)
    lbl(50, 436, "boot (skin)")

    dwg.save()
    print("[OK] limb.svg")


# ══════════════════════════════════════════════════════════════════════════════
#  INDIVIDUAL RIG PIECES  — game-pixel size, joint at top-centre
#  Each SVG is drawn so the rotation PIVOT is the top-centre of the canvas.
#  In Godot: Sprite2D.offset = Vector2(0, H/2) places that point at the
#  node origin, giving natural limb swing from the shoulder / hip.
# ══════════════════════════════════════════════════════════════════════════════

def make_arm() -> None:
    """Coat sleeve (upper) + skin forearm (lower). 16 × 34 px. Joint at top."""
    W, H = 16, 34
    dwg = svgwrite.Drawing(out("arm.svg"), size=(f"{W}px", f"{H}px"),
                           viewBox=f"0 0 {W} {H}")
    g = dwg.g(id="arm")
    # Coat sleeve — upper 55 %
    g.add(dwg.ellipse(center=(8, 9), r=(6, 9),
                      fill=CM, stroke=BK, stroke_width=1))
    # Cuff divider (coat edge + neon trim)
    g.add(dwg.ellipse(center=(8, 18), r=(6, 3), fill=CE))
    g.add(dwg.ellipse(center=(8, 18), r=(6, 3),
                      fill="none", stroke=CB, stroke_width=1.0))
    # Skin forearm — lower 45 %
    g.add(dwg.ellipse(center=(8, 27), r=(5, 9),
                      fill=S, stroke=SS, stroke_width=1))
    dwg.add(g)
    dwg.save()
    print("[OK] arm.svg")


def make_leg() -> None:
    """Coat trouser (thigh) + boot. 18 × 32 px. Joint at top."""
    W, H = 18, 32
    dwg = svgwrite.Drawing(out("leg.svg"), size=(f"{W}px", f"{H}px"),
                           viewBox=f"0 0 {W} {H}")
    g = dwg.g(id="leg")
    # Trouser / thigh
    g.add(dwg.ellipse(center=(9, 11), r=(7, 11),
                      fill=CM, stroke=BK, stroke_width=1))
    # Boot shaft
    g.add(rrect(dwg, 2, 20, 14, 8, rx=3, ry=3,
                fill="#111827", stroke=BK, sw=1))
    # Sole
    g.add(rrect(dwg, 1, 27, 16, 5, rx=2, ry=2,
                fill="#0D1117", stroke=BK, sw=1))
    dwg.add(g)
    dwg.save()
    print("[OK] leg.svg")


def make_peg_leg() -> None:
    """Mechanical peg leg — replaces the right leg. 16 × 38 px. Joint at top."""
    W, H = 16, 38
    dwg = svgwrite.Drawing(out("peg_leg.svg"), size=(f"{W}px", f"{H}px"),
                           viewBox=f"0 0 {W} {H}")
    g = dwg.g(id="peg_leg_piece")
    # Top cap
    g.add(dwg.ellipse(center=(8, 4), r=(6, 4),
                      fill=ML, stroke=BK, stroke_width=1.5))
    # Cylinder body
    g.add(dwg.rect(insert=(2, 4), size=(12, 24),
                   fill=ML, stroke=BK, stroke_width=1.5))
    # Specular sheen stripe
    g.add(dwg.rect(insert=(3, 6), size=(3, 20),
                   fill=MH, opacity="0.25", stroke="none", stroke_width=0))
    # Bottom cap
    g.add(dwg.ellipse(center=(8, 28), r=(6, 4),
                      fill=ML, stroke=BK, stroke_width=1.5))
    # Neon segment rings
    for ry_seg in (12, 20):
        g.add(dwg.line(start=(2, ry_seg), end=(14, ry_seg),
                       stroke=CB, stroke_width=4.0, opacity="0.15"))
        g.add(dwg.line(start=(2, ry_seg), end=(14, ry_seg),
                       stroke=CB, stroke_width=1.5))
    # Spike tip
    g.add(dwg.polygon(points=[(2, 28), (14, 28), (8, 38)],
                      fill=ML, stroke=BK, stroke_width=1.5))
    # Glowing tip dot
    g.add(dwg.circle(center=(8, 37), r=2.0, fill=CB, opacity="0.90"))
    g.add(dwg.circle(center=(8, 37), r=1.0, fill=WH, opacity="0.80"))
    dwg.add(g)
    dwg.save()
    print("[OK] peg_leg.svg")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"\nGenerating pirate-cyberpunk sprites  ->  {OUTPUT_DIR}/\n")
    make_head()
    make_hat()
    make_torso()
    make_limbs()
    make_arm()
    make_leg()
    make_peg_leg()
    svg_count = len([f for f in os.listdir(OUTPUT_DIR) if f.endswith(".svg")])
    print(f"\nDone — {svg_count} SVG files written to '{OUTPUT_DIR}/'")
