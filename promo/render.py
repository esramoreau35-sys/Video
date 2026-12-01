#!/usr/bin/env python3
"""Vidéo promo verticale « L’Élan by Esra » : 1080×1920, 30 i/s, 14 s.

Chaque image est dessinée avec Pillow puis envoyée à ffmpeg.
  python3 promo/render.py               -> output/promo-elan_sans-son.mp4 + output/promo-elan_sfx.json
  python3 promo/render.py --stills      -> quelques images clés dans output/promo-apercus/
Les photos ne sont que recadrées et agrandies : aucune retouche du visage.
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS = os.path.join(ROOT, "promo", "photos")
OUT = os.path.join(ROOT, "output")
W, H, FPS, DUR = 1080, 1920, 30, 14.0

# Palette : rose clair, rose foncé, blanc
BLUSH_TOP = (255, 246, 250)
BLUSH_BOT = (255, 222, 236)
BLUSH_BLOB = (255, 205, 226)
PINK = (214, 31, 116)        # rose foncé
PINK_HOT = (240, 64, 145)
PLUM = (74, 22, 50)          # texte foncé, chaud
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/opentype/inter"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

# ---------------------------------------------------------------- outils
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in_out(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x, s=1.7):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def prog(t, start, dur): return clamp((t - start) / dur)

def with_alpha(img, a):
    if a >= 0.999: return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return img

def place(canvas, img, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    """Colle une couche RGBA centrée en (cx, cy), avec opacité, échelle et rotation."""
    if alpha <= 0.003: return
    if abs(scale - 1) > 1e-3:
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.BICUBIC)
    if abs(rot) > 1e-3:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    img = with_alpha(img, alpha)
    canvas.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))

def text_layer(txt, fnt, fill, pad=8, tracking=0):
    box = fnt.getbbox(txt)
    w = box[2] - box[0] + pad * 2 + max(0, tracking * (len(txt) - 1))
    h = fnt.getbbox("ÉÀgy")[3] - fnt.getbbox("ÉÀgy")[1] + pad * 2
    top = fnt.getbbox("ÉÀgy")[1]
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tracking:
        x = pad - box[0]
        for ch in txt:
            d.text((x, pad - top), ch, font=fnt, fill=fill)
            x += fnt.getlength(ch) + tracking
    else:
        d.text((pad - box[0], pad - top), txt, font=fnt, fill=fill)
    return im

def shadowed(layer, radius=26, offset=(0, 16), color=(150, 20, 80), opacity=0.22, margin=60):
    """Ajoute une ombre douce rosée sous une couche."""
    w, h = layer.width + margin * 2, layer.height + margin * 2
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = layer.getchannel("A").point(lambda v: int(v * opacity))
    tint = Image.new("RGBA", layer.size, color + (0,)); tint.putalpha(a)
    sh.alpha_composite(tint, (margin + offset[0], margin + offset[1]))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    sh.alpha_composite(layer, (margin, margin))
    return sh

def pill(txt, fnt, fg, bg, padx=40, pady=22, radius=None, icon=False, outline=None):
    tl = text_layer(txt, fnt, fg, pad=0)
    icon_w = 0
    if icon:
        icon_w = int(tl.height * 1.25) + 20
    w, h = tl.width + padx * 2 + icon_w, tl.height + pady * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = h // 2 if radius is None else radius
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=bg, outline=outline, width=4 if outline else 0)
    x = padx
    if icon:   # petite pastille rose foncé avec une coche blanche
        s = int(tl.height * 1.25); y0 = (h - s) // 2
        d.ellipse((x - 10, y0, x - 10 + s, y0 + s), fill=PINK)
        k = s / 10
        d.line([(x - 10 + 2.8 * k, y0 + 5.2 * k), (x - 10 + 4.4 * k, y0 + 6.8 * k), (x - 10 + 7.3 * k, y0 + 3.6 * k)],
               fill=WHITE, width=max(3, int(k * 1.1)), joint="curve")
        x += icon_w
    im.alpha_composite(tl, (x, pady))
    return im

def photo_card(path, size, focus, zoom=1.0, radius=56, border=14):
    """Recadre la photo (sans retouche) autour d'un point focal et l'encadre de blanc arrondi."""
    src = Image.open(path).convert("RGB")
    cw, ch = size[0] - border * 2, size[1] - border * 2
    ar = cw / ch
    sw, sh_ = src.size
    if sw / sh_ > ar: bh = sh_; bw = bh * ar
    else: bw = sw; bh = bw / ar
    bw /= zoom; bh /= zoom
    fx, fy = focus[0] * sw, focus[1] * sh_
    x0 = clamp(fx - bw / 2, 0, sw - bw); y0 = clamp(fy - bh / 2, 0, sh_ - bh)
    crop = src.resize((cw, ch), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
    card = Image.new("RGBA", size, (0, 0, 0, 0))
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    white = Image.new("RGBA", size, WHITE + (255,))
    card.paste(white, (0, 0), mask)
    m2 = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m2).rounded_rectangle((0, 0, cw - 1, ch - 1), radius - border, fill=255)
    card.paste(crop, (border, border), m2)
    return card

# ---------------------------------------------------------------- fond
def make_background():
    bg = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(BLUSH_TOP[i] + (BLUSH_BOT[i] - BLUSH_TOP[i]) * k) for i in range(3)) + (255,))
    blobs = Image.new("RGBA", (W, H), BLUSH_BLOB + (0,))
    bd = ImageDraw.Draw(blobs)
    for (x, y, r, a) in [(930, 260, 330, 150), (90, 1500, 380, 130), (980, 1750, 260, 110), (120, 420, 170, 90)]:
        bd.ellipse((x - r, y - r, x + r, y + r), fill=BLUSH_BLOB + (a,))
    blobs = blobs.filter(ImageFilter.GaussianBlur(70))
    bg.alpha_composite(blobs)
    return bg

def sparkle(size, color):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); c = size / 2; r = size / 2; w = size * 0.13
    d.polygon([(c, 0), (c + w, c - w), (size, c), (c + w, c + w), (c, size), (c - w, c + w), (0, c), (c - w, c - w)], fill=color)
    return im

# ---------------------------------------------------------------- éléments
class Assets: pass
A = Assets()

def build_assets():
    A.bg = make_background()
    A.spark_pink = sparkle(54, PINK_HOT + (255,))
    A.spark_white = sparkle(40, WHITE + (255,))
    A.spark_small = sparkle(30, PINK + (200,))

    # Scène 1 : l'offre
    A.brand_top = text_layer("L’Élan by Esra", font("Inter-Bold.otf", 40), PINK, tracking=1)
    A.tag_offre = shadowed(pill("Offre de lancement", font("Inter-ExtraBold.otf", 52), WHITE, PINK, padx=44, pady=24))
    A.price = shadowed(text_layer("599 €", font("InterDisplay-Black.otf", 250), PINK, pad=10), radius=20, offset=(0, 10), opacity=0.18)
    f_old = font("Inter-Bold.otf", 64)
    l1 = text_layer("au lieu de ", f_old, PLUM, pad=6)
    l2 = text_layer("899 €", font("Inter-ExtraBold.otf", 64), PLUM, pad=6)
    old = Image.new("RGBA", (l1.width + l2.width - 6, max(l1.height, l2.height)), (0, 0, 0, 0))
    old.alpha_composite(l1, (0, 0)); old.alpha_composite(l2, (l1.width - 6, 0))
    A.old_price = old
    A.old_strike_x = (l1.width + 4, old.width - 8)
    A.card1 = shadowed(photo_card(os.path.join(PHOTOS, "esra-blazer-blanc.jpg"), (650, 960), (0.70, 0.40), zoom=1.0), radius=34, offset=(0, 22), opacity=0.28, margin=80)

    # Scène 2 : qui je suis
    A.cards2 = []
    for name, focus in [("esra-lilas.jpg", (0.56, 0.42)), ("esra-noir.jpg", (0.52, 0.42))]:
        A.cards2.append(name_focus := (os.path.join(PHOTOS, name), focus))
    A.c2_size = (900, 1060)
    f_big = font("InterDisplay-ExtraBold.otf", 96)
    A.moi_a = text_layer("Moi, c’est ", f_big, PLUM)
    A.moi_b = text_layer("Esra", f_big, PINK)
    f_t = font("InterDisplay-ExtraBold.otf", 84)
    A.projet1 = text_layer("Ton projet en ligne", f_t, PLUM)
    A.projet2a = text_layer("de ", f_t, PLUM)
    A.projet2b = text_layer("A à Z", f_t, PINK)
    f_b = font("Inter-Bold.otf", 44)
    A.bulle1 = shadowed(pill("Coaching individuel", f_b, PLUM, WHITE, padx=34, pady=22, icon=True), radius=22, opacity=0.25)
    A.bulle2 = shadowed(pill("Guide de formation inclus", f_b, PLUM, WHITE, padx=34, pady=22, icon=True), radius=22, opacity=0.25)
    A.mini_price = shadowed(pill("599 €", font("Inter-Black.otf", 46), WHITE, PINK, padx=30, pady=16), radius=18, opacity=0.25)

    # Scène 3 : l'invitation
    A.card3 = shadowed(photo_card(os.path.join(PHOTOS, "esra-telephone.jpg"), (680, 860), (0.62, 0.36), zoom=1.08), radius=34, offset=(0, 22), opacity=0.28, margin=80)
    f_n = font("InterDisplay-Black.otf", 104)
    A.nom_a = text_layer("L’Élan", f_n, PINK)
    A.nom_b = text_layer(" by Esra", font("InterDisplay-ExtraBold.otf", 104), PLUM)
    f_m = font("Inter-ExtraBold.otf", 62)
    A.ecris = text_layer("Écris-moi", f_m, PLUM)
    A.elan_tag = pill("ÉLAN", font("Inter-Black.otf", 62), WHITE, PINK, padx=26, pady=10, radius=22)
    A.msg = text_layer("en message privé", f_m, PLUM)
    A.cta = shadowed(pill("Appel découverte gratuit", font("Inter-ExtraBold.otf", 54), PINK, WHITE, padx=46, pady=30, outline=PINK), radius=26, opacity=0.28)

def card_zoomed(path, size, focus, z):
    return photo_card(path, size, focus, zoom=z)

def hcat(*layers, gap=0):
    w = sum(l.width for l in layers) + gap * (len(layers) - 1)
    h = max(l.height for l in layers)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); x = 0
    for l in layers:
        im.alpha_composite(l, (x, (h - l.height) // 2)); x += l.width + gap
    return im

# ---------------------------------------------------------------- scènes
T2, T3 = 3.0, 10.0       # débuts des scènes 2 et 3
XF = 0.45                # durée des fondus entre scènes

def scene1(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Tout est visible dès la toute première image ; seul un léger mouvement s'ajoute.
    place(c, A.brand_top, W / 2, 250, 1)
    # Portrait à droite, légèrement incliné, avec un zoom très lent
    z = 1 + 0.035 * ease_in_out(t / 3.2)
    place(c, A.card1, 700, 1250 - 14 * ease_in_out(t / 3), 1, scale=z * 1.0, rot=-3.5)
    # Prix à gauche, par-dessus le portrait
    pulse = 1 + 0.045 * math.sin(math.pi * prog(t, 1.2, 0.7))
    place(c, A.tag_offre, 80 + A.tag_offre.width / 2 - 60, 420, 1)
    place(c, A.price, 70 + A.price.width / 2 - 60, 640, 1, scale=pulse)
    ox, oy = 92 + A.old_price.width / 2, 840
    op = A.old_price.copy()
    d = ImageDraw.Draw(op)
    sx0, sx1 = A.old_strike_x
    d.line([(sx0, op.height * 0.56), (sx1, op.height * 0.50)], fill=PINK + (255,), width=8)
    plate = Image.new("RGBA", (op.width + 40, op.height + 16), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rounded_rectangle((0, 0, plate.width - 1, plate.height - 1), 26, fill=WHITE + (235,))
    plate.alpha_composite(op, (20, 8))
    place(c, shadowed(plate, radius=18, opacity=0.18), ox + 20, oy, 1)
    # Petites étincelles
    for (x, y, s, ph, im) in [(560, 520, 1.0, 0.0, A.spark_pink), (990, 700, 0.8, 1.3, A.spark_pink),
                              (440, 1500, 0.9, 2.1, A.spark_small), (1000, 1580, 1.0, 0.7, A.spark_white)]:
        k = 0.75 + 0.25 * math.sin(t * 3.2 + ph)
        place(c, im, x, y, 0.95, scale=s * k, rot=t * 25 + ph * 40)
    return c

def scene2(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - T2
    cw, ch = A.c2_size
    cx, cy = W / 2, 245 + ch / 2
    SW = 3.55   # changement de photo
    for i, (path, focus) in enumerate(A.cards2):
        start = 0 if i == 0 else SW
        end = SW + 0.5 if i == 0 else 7.6
        if not (start - 0.6 <= lt <= end): continue
        a = 1.0 if i == 0 else ease_in_out(prog(lt, SW, 0.55))
        if i == 0 and lt > SW + 0.55: continue
        z = 1.0 + 0.10 * ease_in_out((lt - start) / 3.8)       # léger zoom
        card = shadowed(card_zoomed(path, (cw, ch), focus, z), radius=34, offset=(0, 22), opacity=0.26, margin=80)
        place(c, card, cx, cy, a)
    # Petit rappel du prix
    place(c, A.mini_price, 860, 300, ease_out(prog(lt, 0.4, 0.4)), scale=0.85 + 0.15 * back_out(prog(lt, 0.4, 0.45)))
    # Titres sous la photo
    ty = 245 + ch + 120
    a1 = ease_out(prog(lt, 0.25, 0.45)) * (1 - ease_in_out(prog(lt, SW - 0.15, 0.3)))
    place(c, hcat(A.moi_a, A.moi_b, gap=-16), W / 2, ty + 40 * (1 - ease_out(prog(lt, 0.25, 0.5))), a1)
    a2 = ease_out(prog(lt, SW + 0.1, 0.45))
    dy = 40 * (1 - ease_out(prog(lt, SW + 0.1, 0.5)))
    place(c, A.projet1, W / 2, ty - 50 + dy, a2)
    place(c, hcat(A.projet2a, A.projet2b, gap=-16), W / 2, ty + 50 + dy, a2)
    # Bulles animées, posées sur la photo, qui flottent doucement
    for k, (im, t0, x, y) in enumerate([(A.bulle1, 4.35, 340, 960), (A.bulle2, 5.05, 600, 1100)]):
        p = prog(lt, t0, 0.5)
        if p <= 0: continue
        bob = 8 * math.sin((lt - t0) * 2.6 + k * 1.7)
        place(c, im, x, y + bob, ease_out(prog(lt, t0, 0.2)), scale=0.4 + 0.6 * back_out(p))
    return c

def scene3(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - T3
    z = 1 + 0.05 * ease_in_out(lt / 4)
    place(c, A.card3, W / 2, 230 + 430 + 10 * (1 - ease_out(lt / 1.2)), 1, scale=z, rot=2.0)
    yn = 1200
    pn = prog(lt, 0.25, 0.55)
    place(c, hcat(A.nom_a, A.nom_b, gap=-10), W / 2, yn + 36 * (1 - ease_out(pn)), ease_out(pn))
    # « Écris-moi ÉLAN en message privé »
    pm = prog(lt, 0.95, 0.5)
    line1 = hcat(A.ecris, A.elan_tag, gap=18)
    place(c, line1, W / 2, yn + 150 + 30 * (1 - ease_out(pm)), ease_out(pm))
    place(c, A.msg, W / 2, yn + 238 + 30 * (1 - ease_out(pm)), ease_out(prog(lt, 1.1, 0.5)))
    # « Appel découverte gratuit »
    pc = prog(lt, 1.95, 0.55)
    if pc > 0:
        pulse = 1 + 0.03 * math.sin(max(0, lt - 2.6) * 4.5) * (lt > 2.6)
        place(c, A.cta, W / 2, yn + 380, ease_out(prog(lt, 1.95, 0.2)), scale=(0.5 + 0.5 * back_out(pc)) * pulse)
    for (x, y, ph, im) in [(180, 330, 0.2, A.spark_pink), (930, 900, 1.1, A.spark_pink), (140, 1050, 2.0, A.spark_white)]:
        k = 0.75 + 0.25 * math.sin(lt * 3 + ph)
        place(c, im, x, y, ease_out(prog(lt, 0.3, 0.5)), scale=k, rot=lt * 25 + ph * 40)
    return c

def frame(t):
    img = A.bg.copy()
    # fondus doux entre scènes (la scène sortante s'efface en s'agrandissant à peine)
    if t < T2 + XF / 2:
        a = 1 - ease_in_out(prog(t, T2 - XF / 2, XF))
        l = scene1(t)
        if a < 1:
            l = l.resize((round(W * (1 + 0.04 * (1 - a))), round(H * (1 + 0.04 * (1 - a)))), Image.BICUBIC)
        place(img, l, W / 2, H / 2, a)
    if T2 - XF / 2 <= t < T3 + XF / 2:
        a = ease_in_out(prog(t, T2 - XF / 2, XF)) * (1 - ease_in_out(prog(t, T3 - XF / 2, XF)))
        place(img, scene2(t), W / 2, H / 2, a)
    if t >= T3 - XF / 2:
        a = ease_in_out(prog(t, T3 - XF / 2, XF))
        place(img, scene3(t), W / 2, H / 2, a)
    return img.convert("RGB")

SFX = [  # effets discrets, calés sur l'animation
    (0.05, "pop"), (1.2, "tick"),
    (2.85, "whoosh"), (3.3, "tick"), (6.4, "whoosh"), (6.65, "tick"), (7.38, "pop"), (8.08, "pop"),
    (9.85, "whoosh"), (10.3, "tick"), (10.95, "click"), (11.95, "ding"),
]

def main():
    build_assets()
    os.makedirs(OUT, exist_ok=True)
    if "--stills" in sys.argv:
        d = os.path.join(OUT, "promo-apercus"); os.makedirs(d, exist_ok=True)
        for t in [0.0, 1.5, 3.0, 4.5, 7.0, 9.0, 10.0, 11.5, 13.9]:
            frame(t).save(os.path.join(d, f"t{t:04.1f}.jpg"), quality=88)
        print("aperçus ->", d); return
    out = os.path.join(OUT, "promo-elan_sans-son.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
        if i % 60 == 0: print(f"  image {i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    json.dump({"end": DUR, "events": [{"t": t, "type": k} for t, k in SFX]},
              open(os.path.join(OUT, "promo-elan_sfx.json"), "w"), indent=1)
    print("OK ->", out)

if __name__ == "__main__":
    main()
