#!/usr/bin/env python3
"""Promo verticale « holographique » L’Élan by Esra : 1080×1920, 30 i/s, 14 s.

Une seule photo (pendant « Moi, c’est Esra »), le reste est illustré par des hologrammes
calés sur la voix off (repères dans CUE, à ajuster si ton enregistrement est plus lent ou rapide).
  python3 promo/render_holo.py            -> output/promo-holo_sans-son.mp4 + output/promo-holo_sfx.json
  python3 promo/render_holo.py --stills   -> images clés dans output/promo-apercus/
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import (W, H, FPS, PHOTOS, OUT, PINK, PINK_HOT, PLUM, WHITE, font, clamp, ease_out,
                    ease_in_out, back_out, prog, with_alpha, place, text_layer, shadowed, pill,
                    photo_card, sparkle, hcat)

DUR = 14.0
PHOTO = ("esra-lilas.jpg", (0.50, 0.36))     # portrait de présentation, et son point de cadrage
CAM = ("esra-noir.jpg", (0.52, 0.30), 1.55)   # toi en caméra dans la visio (photo, cadrage, zoom)
AVATAR = ("esra-telephone.jpg", (0.64, 0.23), 3.2)  # photo ronde de la carte « Abonne-toi »
HANDLE = "@lelanbyesracoach"

# Repères (secondes) = moments où les mots sont prononcés dans la voix off
CUE = dict(
    offre=0.0,       # « Offre de lancement : 599 euros au lieu de 899. »
    moi=3.0,         # « Moi, c’est Esra. »
    dissolve=4.7,    # la photo disparaît
    projet=5.05,     # « Je t’aide à créer ton projet en ligne… »
    idee=5.9, offre_step=6.45, contenu=7.0,   # « …de A à Z »  (les 3 étapes s’allument)
    coaching=7.55,   # « …avec un coaching individuel… »
    guide=8.9,       # « …et un guide de formation. »
    sortie=10.75,    # les hologrammes s’effacent
    ecris=11.0,      # « Écris-moi ÉLAN ! »
    appel=11.85,
    abonne=12.45,    # carte « Abonne-toi »
)

BG_TOP, BG_BOT = (255, 255, 255), (255, 226, 239)
HOLO = PINK_HOT
LILAC = (196, 150, 255)
rng = random.Random(3)

# ------------------------------------------------------------------ effets holographiques
def glow(layer, color=HOLO, passes=((16, 0.75), (5, 0.7)), margin=50):
    w, h = layer.size
    out = Image.new("RGBA", (w + 2 * margin, h + 2 * margin), color + (0,))
    a = layer.getchannel("A")
    for r, k in passes:
        g = Image.new("RGBA", out.size, color + (0,))
        tint = Image.new("RGBA", layer.size, color + (0,)); tint.putalpha(a.point(lambda v: int(v * k)))
        g.alpha_composite(tint, (margin, margin))
        out.alpha_composite(g.filter(ImageFilter.GaussianBlur(r)))
    out.alpha_composite(layer, (margin, margin))
    return out

def scanlines(layer, step=7, alpha=34):
    """Fines lignes blanches horizontales, seulement là où l'objet existe."""
    lines = Image.new("L", layer.size, 0)
    d = ImageDraw.Draw(lines)
    for y in range(0, layer.height, step): d.line([(0, y), (layer.width, y)], fill=alpha, width=2)
    lines = ImageChops.multiply(lines, layer.getchannel("A"))
    white = Image.new("RGBA", layer.size, WHITE + (0,)); white.putalpha(lines)
    out = layer.copy(); out.alpha_composite(white); return out

def materialize(img, p, seed=0):
    """Apparition holographique : l'objet se construit de bas en haut avec un trait lumineux et un léger scintillement."""
    if p >= 1: return img, 1.0
    if p <= 0: return None, 0.0
    w, h = img.size; e = ease_out(p)
    y = int(h * (1 - e))
    out = img.copy()
    m = Image.new("L", (w, h), 0); m.paste(255, (0, y, w, h))
    out.putalpha(ImageChops.multiply(out.getchannel("A"), m))
    d = ImageDraw.Draw(out)
    bbox = img.getchannel("A").getbbox() or (0, 0, w, h)
    d.rectangle((bbox[0], y - 3, bbox[2], y + 3), fill=WHITE + (int(230 * (1 - e)),))
    d.rectangle((bbox[0], y - 1, bbox[2], y + 1), fill=HOLO + (int(255 * (1 - e)),))
    flick = 1.0 if p > 0.7 else 0.55 + 0.45 * random.Random(int(p * 40) + seed).random()
    return out, flick

def glitch_out(img, p, seed=1):
    """Disparition : l'image se découpe en bandes qui glissent et s'effacent."""
    if p <= 0: return img, 1.0
    r = random.Random(seed + int(p * 12))
    w, h = img.size; out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); band = 22
    for y in range(0, h, band):
        dx = int((r.random() - 0.5) * 140 * p)
        out.alpha_composite(img.crop((0, y, w, min(h, y + band))), (dx, y))
    return out, 1 - ease_in_out(p)

def put(canvas, img, cx, cy, p_in=1.0, alpha=1.0, scale=1.0, rot=0.0, seed=0):
    im, f = materialize(img, p_in, seed)
    if im is not None: place(canvas, im, cx, cy, alpha * f, scale, rot)

# ------------------------------------------------------------------ fond
def background():
    bg = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(bg)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * k) for i in range(3)) + (255,))
    halo = Image.new("RGBA", (W, H), (255, 200, 225, 0)); hd = ImageDraw.Draw(halo)
    for (x, y, r, a) in [(900, 300, 340, 120), (140, 1250, 360, 90), (540, 1900, 520, 150)]:
        hd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200, 225, a))
    bg.alpha_composite(halo.filter(ImageFilter.GaussianBlur(80)))
    return bg

PARTICLES = [(rng.uniform(40, W - 40), rng.uniform(0, H), rng.uniform(3, 7), rng.uniform(25, 60), rng.random() * 6) for _ in range(28)]

def holo_floor(t):
    """Sol holographique en perspective qui défile doucement + particules lumineuses."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    hz, vx = 1560, W / 2
    for i in range(-9, 10):
        d.line([(vx + i * 30, hz), (vx + i * 260, H)], fill=HOLO + (55,), width=2)
    off = (t * 0.35) % 1
    for k in range(8):
        z = (k + off) / 8
        y = hz + (H - hz) * z ** 2
        d.line([(0, y), (W, y)], fill=HOLO + (int(70 * z),), width=2)
    for (x, y0, r, sp, ph) in PARTICLES:
        y = (y0 - t * sp) % H
        a = int(110 + 80 * math.sin(t * 2 + ph))
        d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE + (a,))
        d.ellipse((x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill=HOLO + (a,))
    return layer

# ------------------------------------------------------------------ éléments
class A: pass

def holo_panel(size, radius=44, fill_a=150, border=5):
    """Carte translucide aux contours rose lumineux."""
    w, h = size
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=WHITE + (fill_a,))
    tint = Image.new("RGBA", size, (0, 0, 0, 0)); td = ImageDraw.Draw(tint)
    td.ellipse((-w * 0.3, -h * 0.5, w * 0.7, h * 0.6), fill=(255, 210, 232, 90))
    td.ellipse((w * 0.5, h * 0.4, w * 1.3, h * 1.4), fill=LILAC + (45,))
    tint = tint.filter(ImageFilter.GaussianBlur(60))
    mask = Image.new("L", size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    tint.putalpha(ImageChops.multiply(tint.getchannel("A"), mask))
    im.alpha_composite(tint)
    ImageDraw.Draw(im).rounded_rectangle((2, 2, w - 3, h - 3), radius, outline=HOLO + (255,), width=border)
    return im

def strike_price():
    f = font("Inter-Bold.otf", 64)
    l1 = text_layer("au lieu de ", f, PLUM, pad=6)
    l2 = text_layer("899 €", font("Inter-ExtraBold.otf", 64), PLUM, pad=6)
    im = hcat(l1, l2, gap=-6); d = ImageDraw.Draw(im)
    d.line([(l1.width + 2, im.height * 0.57), (im.width - 6, im.height * 0.49)], fill=PINK + (255,), width=8)
    return im

def icon(kind, s, col):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = s / 100; lw = max(4, int(7 * k))
    if kind == "idee":       # ampoule
        d.ellipse((28 * k, 12 * k, 72 * k, 58 * k), outline=col, width=lw)
        d.line([(40 * k, 64 * k), (60 * k, 64 * k)], fill=col, width=lw)
        d.line([(42 * k, 76 * k), (58 * k, 76 * k)], fill=col, width=lw)
        d.line([(50 * k, 58 * k), (50 * k, 44 * k)], fill=col, width=max(3, lw - 2))
    elif kind == "offre":    # étiquette prix
        d.polygon([(20 * k, 30 * k), (55 * k, 30 * k), (82 * k, 55 * k), (55 * k, 80 * k), (20 * k, 80 * k)], outline=col, width=lw)
        d.ellipse((30 * k, 47 * k, 42 * k, 59 * k), fill=col)
    else:                    # premier contenu : lecture vidéo
        d.rounded_rectangle((14 * k, 24 * k, 86 * k, 76 * k), 10 * k, outline=col, width=lw)
        d.polygon([(42 * k, 37 * k), (42 * k, 63 * k), (63 * k, 50 * k)], fill=col)
    return im

def step_node(kind, label, lit):
    s = 132
    im = Image.new("RGBA", (300, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = 150
    if lit:
        d.ellipse((cx - s / 2, 6, cx + s / 2, 6 + s), fill=PINK + (255,), outline=WHITE + (255,), width=5)
        ic = icon(kind, 92, WHITE + (255,))
    else:
        d.ellipse((cx - s / 2, 6, cx + s / 2, 6 + s), fill=WHITE + (90,), outline=HOLO + (110,), width=4)
        ic = icon(kind, 92, HOLO + (120,))
    im.alpha_composite(ic, (cx - 46, 6 + s // 2 - 46))
    col = PINK if lit else (226, 150, 190)
    f = font("Inter-ExtraBold.otf", 44)
    lines = label.split("\n")
    y = 6 + s + 14
    for ln in lines:
        tl = text_layer(ln, f, col, pad=0)
        im.alpha_composite(tl, (cx - tl.width // 2, y)); y += tl.height + 4
    return im

def laptop():
    sw, sh = 900, 540
    im = Image.new("RGBA", (sw + 120, sh + 80), (0, 0, 0, 0))
    scr = holo_panel((sw, sh), radius=34, fill_a=120, border=6)
    d = ImageDraw.Draw(scr)
    for i, c in enumerate([HOLO, LILAC, (255, 190, 215)]):
        d.ellipse((34 + i * 34, 28, 56 + i * 34, 50), fill=c + (230,))
    d.line([(24, 72), (sw - 24, 72)], fill=HOLO + (90,), width=3)
    im.alpha_composite(scr, (60, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, sh + 10), (sw + 90, sh + 10), (sw + 120, sh + 60), (0, sh + 60)], fill=WHITE + (150,), outline=HOLO + (255,))
    d.line([(30, sh + 10), (sw + 90, sh + 10)], fill=HOLO + (255,), width=5)
    d.rounded_rectangle(((sw + 120) / 2 - 80, sh + 22, (sw + 120) / 2 + 80, sh + 36), 7, fill=HOLO + (150,))
    return im

def avatar(size, col):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im); w, h = size
    r = w * 0.17
    d.ellipse((w / 2 - r, h * 0.2, w / 2 + r, h * 0.2 + 2 * r), fill=col)
    d.chord((w / 2 - w * 0.33, h * 0.2 + 2.25 * r, w / 2 + w * 0.33, h * 0.2 + 2.25 * r + w * 0.66), 180, 360, fill=col)
    return im

def build():
    A.bg = background()
    A.spark = sparkle(50, HOLO + (255,)); A.spark_w = sparkle(38, WHITE + (255,))
    A.brand = text_layer("L’Élan by Esra", font("Inter-ExtraBold.otf", 44), PINK, tracking=1)

    # 1. carte prix translucide
    card = holo_panel((880, 640))
    tag = pill("Offre de lancement", font("Inter-ExtraBold.otf", 54), WHITE, PINK, padx=46, pady=24)
    price = text_layer("599 €", font("InterDisplay-Black.otf", 250), PINK, pad=6)
    old = strike_price()
    card.alpha_composite(tag, ((card.width - tag.width) // 2, 60))
    card.alpha_composite(price, ((card.width - price.width) // 2, 175))
    card.alpha_composite(old, ((card.width - old.width) // 2, 470))
    A.price_card = glow(card)

    # 2. portrait (seule photo)
    A.photo_size = (640, 980)
    A.esra = glow(text_layer("Esra", font("InterDisplay-Black.otf", 150), PINK, pad=10), color=WHITE, passes=((14, 1.0), (4, 1.0)))
    A.esra_tag = shadowed(pill("L’Élan by Esra", font("Inter-ExtraBold.otf", 42), WHITE, PINK, padx=30, pady=18), radius=16, opacity=0.25)

    # 3. projet de A à Z
    A.title1 = text_layer("Ton projet en ligne", font("InterDisplay-ExtraBold.otf", 82), PLUM)
    A.title2 = hcat(text_layer("de ", font("InterDisplay-ExtraBold.otf", 82), PLUM),
                    text_layer("A à Z", font("InterDisplay-Black.otf", 82), PINK), gap=-14)
    A.laptop = scanlines(laptop())
    A.steps = [(step_node(k, l, False), step_node(k, l, True)) for k, l in
               [("idee", "Idée"), ("offre", "Offre"), ("contenu", "Premier\ncontenu")]]
    A.arrow_off = text_layer("→", font("Inter-Black.otf", 64), (240, 170, 205))
    A.arrow_on = text_layer("→", font("Inter-Black.otf", 64), PINK)
    fl = font("Inter-ExtraBold.otf", 44)
    A.lab_coach = shadowed(pill("Coaching individuel", fl, WHITE, PINK, padx=28, pady=16), radius=14, opacity=0.25)
    A.lab_guide = shadowed(pill("Guide de formation", fl, WHITE, PINK, padx=28, pady=16), radius=14, opacity=0.25)

    # 4. invitation
    A.ecris = hcat(text_layer("Écris-moi", font("Inter-ExtraBold.otf", 82), PLUM),
                   pill("ÉLAN", font("Inter-Black.otf", 82), WHITE, PINK, padx=28, pady=8, radius=26), gap=22)
    A.prive = text_layer("en privé", font("Inter-ExtraBold.otf", 82), PLUM)
    A.follow = follow_card()
    A.follow_btn = shadowed(pill("Abonne-toi", font("Inter-Black.otf", 50), WHITE, PINK, padx=44, pady=20), radius=16, opacity=0.3)
    A.appel = shadowed(pill("Appel découverte gratuit", font("Inter-ExtraBold.otf", 58), WHITE, PINK, padx=50, pady=32), radius=28, opacity=0.35)

# ------------------------------------------------------------------ éléments animés
def visio(lt):
    w, h = 480, 430
    im = holo_panel((w, h), radius=30, fill_a=135, border=5); d = ImageDraw.Draw(im)
    for i in range(3): d.ellipse((24 + i * 26, 22, 40 + i * 26, 38), fill=HOLO + (220,))
    rec = int(lt * 2) % 2 == 0
    d.ellipse((w - 92, 22, w - 76, 38), fill=(235, 40, 90, 255 if rec else 80))
    d.text((w - 68, 16), "LIVE", font=font("Inter-Black.otf", 24), fill=PINK)
    # caméra principale : Esra (photo réelle, seulement recadrée)
    tw, th = w - 44, h - 128
    cam = photo_card(os.path.join(PHOTOS, CAM[0]), (tw, th), CAM[1], zoom=CAM[2] * (1 + 0.04 * ease_in_out(lt / 3)), radius=20, border=0)
    im.alpha_composite(cam, (22, 56))
    pulse = int(150 + 100 * (0.5 + 0.5 * math.sin(lt * 7)))
    d.rounded_rectangle((22, 56, w - 22, h - 72), 20, outline=HOLO + (pulse,), width=5)
    nm = pill("Esra", font("Inter-ExtraBold.otf", 26), WHITE, PINK, padx=14, pady=6)
    im.alpha_composite(nm, (34, h - 72 - nm.height - 12))
    # vignette : l'autre personne (toi)
    x0, y0, x1, y1 = w - 160, h - 196, w - 34, h - 84
    d.rounded_rectangle((x0, y0, x1, y1), 14, fill=(245, 232, 255, 245), outline=WHITE + (255,), width=4)
    im.alpha_composite(avatar((96, 98), LILAC + (255,)), (x0 + 15, y0 + 10))
    toi = pill("Toi", font("Inter-ExtraBold.otf", 20), WHITE, LILAC, padx=10, pady=4)
    im.alpha_composite(toi, (x0 + 6, y1 - toi.height - 6))
    # barres audio + boutons
    for i in range(9):
        a = 10 + 20 * abs(math.sin(lt * 7 + i * 0.9))
        x = 40 + i * 20
        d.rounded_rectangle((x, h - 36 - a, x + 10, h - 36 + a * 0.2), 4, fill=HOLO + (230,))
    d.ellipse((250, h - 56, 288, h - 18), fill=PINK); d.ellipse((300, h - 56, 338, h - 18), fill=(235, 40, 90))
    return glow(scanlines(im, alpha=18), passes=((12, 0.6), (4, 0.6)))

def carnet(lt, t_open, checks):
    """Carnet numérique qui s'ouvre (la couverture pivote) puis coche une checklist."""
    pw, ph = 230, 330
    im = Image.new("RGBA", (pw * 2 + 20, ph + 20), (0, 0, 0, 0))
    po = ease_in_out(prog(lt, t_open, 0.6))
    right = holo_panel((pw, ph), radius=20, fill_a=170, border=5); d = ImageDraw.Draw(right)
    f = font("Inter-ExtraBold.otf", 30)
    for i in range(3):
        y = 60 + i * 86
        d.rounded_rectangle((22, y, 62, y + 40), 9, outline=HOLO + (255,), width=4, fill=WHITE + (200,))
        c = ease_out(prog(lt, checks[i], 0.25))
        if c > 0:
            d.rounded_rectangle((22, y, 62, y + 40), 9, fill=PINK + (int(255 * c),))
            d.line([(30, y + 21), (39, y + 30), (55, y + 11)], fill=WHITE + (int(255 * c),), width=6, joint="curve")
        lw = 130 if i != 1 else 110
        d.rounded_rectangle((76, y + 12, 76 + lw, y + 28), 8, fill=(PINK if c > 0.5 else (240, 180, 210)) + (220,))
    im.alpha_composite(right, (pw + 20, 10))
    # page gauche / couverture qui tourne autour de la reliure
    lw_ = max(2, int(pw * abs(math.cos(math.pi * (1 - po)))))
    if po < 0.5:     # couverture encore au-dessus de la page droite
        cover = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); cd = ImageDraw.Draw(cover)
        cd.rounded_rectangle((0, 0, pw - 1, ph - 1), 20, fill=PINK + (235,), outline=WHITE + (255,), width=5)
        g = text_layer("GUIDE", font("Inter-Black.otf", 44), WHITE, pad=0)
        cover.alpha_composite(g, ((pw - g.width) // 2, ph // 2 - g.height // 2))
        cover = cover.resize((lw_, ph))
        im.alpha_composite(cover, (pw + 20, 10))
    else:
        left = holo_panel((pw, ph), radius=20, fill_a=170, border=5); d = ImageDraw.Draw(left)
        g = text_layer("Guide", font("Inter-Black.otf", 40), PINK, pad=0)
        left.alpha_composite(g, (24, 34))
        for i in range(5):
            d.rounded_rectangle((24, 110 + i * 40, 24 + (180 if i % 2 == 0 else 140), 122 + i * 40), 6, fill=(240, 180, 210, 200))
        left = left.resize((lw_, ph))
        im.alpha_composite(left, (pw + 20 - lw_, 10))
    d = ImageDraw.Draw(im)
    d.line([(pw + 10, 14), (pw + 10, ph + 6)], fill=HOLO + (255,), width=6)
    return glow(scanlines(im), passes=((12, 0.6), (4, 0.6)))

def bubble(lt):
    """Bulle de message : petits points « en train d'écrire », puis le texte."""
    w, h = 900, 380
    grow = ease_out(prog(lt, 0.0, 0.35))
    typing = lt < 0.55
    im = Image.new("RGBA", (w, h + 70), (0, 0, 0, 0))
    bw = int(220 + (w - 220) * (0 if typing else ease_out(prog(lt, 0.55, 0.35))))
    bh = int(130 + (h - 130) * (0 if typing else ease_out(prog(lt, 0.55, 0.35))))
    panel = holo_panel((bw, bh), radius=min(60, bh // 2), fill_a=175, border=6)
    x0 = (w - bw) // 2
    im.alpha_composite(panel, (x0, h - bh))
    d = ImageDraw.Draw(im)
    d.polygon([(x0 + 70, h - 4), (x0 + 60, h + 60), (x0 + 140, h - 4)], fill=WHITE + (200,), outline=HOLO + (255,))
    d.line([(x0 + 76, h - 3), (x0 + 134, h - 3)], fill=WHITE + (220,), width=8)
    if typing:
        for i in range(3):
            a = 0.5 + 0.5 * math.sin(lt * 14 - i * 1.1)
            cx = w / 2 - 50 + i * 50; cy = h - bh / 2
            r = 13 + 4 * a
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PINK + (int(120 + 135 * a),))
    else:
        ta = ease_out(prog(lt, 0.75, 0.35))
        l1 = with_alpha(A.ecris, ta); l2 = with_alpha(A.prive, ease_out(prog(lt, 0.9, 0.35)))
        im.alpha_composite(l1, ((w - l1.width) // 2, h - bh + 70))
        im.alpha_composite(l2, ((w - l2.width) // 2, h - bh + 210))
    return glow(scanlines(im), passes=((16, 0.7), (5, 0.6))), grow

# ------------------------------------------------------------------ scènes
def s_offre(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    place(c, A.brand, W / 2, 270)
    bob = 14 * math.sin(t * 2.1)
    # reflet qui balaie la carte
    card = A.price_card.copy()
    sx = ((t * 0.75) % 1.6 - 0.3) * card.width
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.polygon([(sx, 0), (sx + 90, 0), (sx - 160, card.height), (sx - 250, card.height)], fill=WHITE + (90,))
    sh.putalpha(ImageChops.multiply(sh.getchannel("A"), card.getchannel("A")))
    card.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    place(c, card, W / 2, 860 + bob, 1, rot=1.2 * math.sin(t * 1.4))
    # socle de projection sous la carte
    base = Image.new("RGBA", (760, 160), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
    bd.ellipse((40, 40, 720, 120), outline=HOLO + (200,), width=5)
    bd.ellipse((150, 62, 610, 98), fill=HOLO + (90,))
    place(c, glow(base), W / 2, 1360, 0.9 + 0.1 * math.sin(t * 5))
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bm = ImageDraw.Draw(beam)
    bm.polygon([(250, 1360), (830, 1360), (990, 1150 + bob), (90, 1150 + bob)], fill=HOLO + (22,))
    c.alpha_composite(beam.filter(ImageFilter.GaussianBlur(20)))
    for (x, y, ph, im) in [(140, 470, 0.3, A.spark), (950, 1250, 1.4, A.spark), (930, 520, 2.2, A.spark_w)]:
        place(c, im, x, y, 0.95, 0.7 + 0.3 * math.sin(t * 3 + ph), t * 30 + ph * 50)
    return c

def s_portrait(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lt = t - CUE["moi"]
    z = 1 + 0.09 * ease_in_out(lt / 2.1)
    card = photo_card(os.path.join(PHOTOS, PHOTO[0]), A.photo_size, PHOTO[1], zoom=z, radius=50, border=12)
    card = glow(card, passes=((22, 0.55), (6, 0.5)))
    pd = prog(t, CUE["dissolve"], 0.45)
    card, a = glitch_out(card, pd, seed=4)
    place(c, card, 690, 830, a * ease_out(prog(lt, 0, 0.3)))
    # étiquette à côté du visage, reliée par une ligne lumineuse
    pe = prog(lt, 0.35, 0.45)
    a_lab = ease_out(pe) * (1 - ease_in_out(prog(t, CUE["dissolve"] - 0.05, 0.35)))
    if a_lab > 0:
        ln = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ln)
        x1 = 250 + (520 - 250) * ease_out(prog(lt, 0.45, 0.4))
        d.line([(250, 640), (x1, 640)], fill=HOLO + (230,), width=4)
        d.ellipse((x1 - 10, 630, x1 + 10, 650), fill=WHITE, outline=HOLO, width=4)
        place(c, ln, W / 2, H / 2, a_lab)
        put(c, A.esra, 235, 540, pe * 1.4, a_lab, seed=2)
        put(c, A.esra_tag, 245, 720, prog(lt, 0.6, 0.45) * 1.4, a_lab, seed=3)
    return c

def s_projet(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lt = t - CUE["projet"]
    pt = prog(lt, 0, 0.45)
    place(c, A.title1, W / 2, 265 + 30 * (1 - ease_out(pt)), ease_out(pt))
    place(c, A.title2, W / 2, 360 + 30 * (1 - ease_out(pt)), ease_out(prog(lt, 0.1, 0.45)))
    # ordinateur holographique
    lap = A.laptop.copy()
    xs = [60 + 900 * f for f in (0.19, 0.5, 0.81)]
    for i, key in enumerate(["idee", "offre_step", "contenu"]):
        off, on = A.steps[i]
        k = ease_out(prog(t, CUE[key], 0.3))
        node = off if k < 1 else on
        lap.alpha_composite(off if k < 1 else on, (int(xs[i] - 150), 120))
        if 0 < k < 1:
            lap.alpha_composite(with_alpha(on, k), (int(xs[i] - 150), 120))
        if i < 2:
            ka = ease_out(prog(t, CUE[["offre_step", "contenu"][i]] - 0.15, 0.25))
            arr = A.arrow_on if ka >= 0.5 else A.arrow_off
            mx = (xs[i] + xs[i + 1]) / 2
            lap.alpha_composite(arr, (int(mx - arr.width / 2), 160))
    # barre de progression de A à Z
    d = ImageDraw.Draw(lap); y = 470
    fA = font("Inter-Black.otf", 34)
    d.text((110, y - 22), "A", font=fA, fill=PINK); d.text((910, y - 22), "Z", font=fA, fill=PINK)
    d.rounded_rectangle((160, y - 7, 890, y + 9), 8, fill=(255, 200, 225, 180))
    pf = ease_in_out(prog(t, CUE["idee"] - 0.1, CUE["contenu"] - CUE["idee"] + 0.4))
    if pf > 0: d.rounded_rectangle((160, y - 7, 160 + 730 * pf, y + 9), 8, fill=PINK)
    lap = glow(lap, passes=((14, 0.55), (4, 0.5)))
    put(c, lap, W / 2, 800, prog(lt, 0.1, 0.6), seed=5)
    # fenêtre de visio
    pv = prog(t, CUE["coaching"], 0.55)
    if pv > 0:
        put(c, visio(t - CUE["coaching"]), 285, 1300, pv, seed=6)
        place(c, A.lab_coach, 285, 1565, ease_out(prog(t, CUE["coaching"] + 0.25, 0.3)), 0.8 + 0.2 * back_out(prog(t, CUE["coaching"] + 0.25, 0.35)))
    # carnet numérique + checklist
    pg = prog(t, CUE["guide"], 0.45)
    if pg > 0:
        g = CUE["guide"]
        put(c, carnet(t, g + 0.3, [g + 0.95, g + 1.3, g + 1.65]), 790, 1300, pg, seed=7)
        place(c, A.lab_guide, 790, 1565, ease_out(prog(t, g + 0.25, 0.3)), 0.8 + 0.2 * back_out(prog(t, g + 0.25, 0.35)))
    return c

def follow_card():
    w, h = 920, 330
    im = holo_panel((w, h), radius=48, fill_a=185, border=6)
    s_ = 230
    av = photo_card(os.path.join(PHOTOS, AVATAR[0]), (s_, s_), AVATAR[1], zoom=AVATAR[2], radius=s_ // 2, border=8)
    ring = Image.new("RGBA", (s_ + 24, s_ + 24), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((0, 0, s_ + 23, s_ + 23), outline=HOLO + (255,), width=7)
    ring.alpha_composite(av, (12, 12))
    d = ImageDraw.Draw(ring)
    d.ellipse((s_ - 52, s_ - 52, s_ + 18, s_ + 18), fill=PINK, outline=WHITE, width=6)
    d.line([(s_ - 17, s_ - 34), (s_ - 17, s_ + 0)], fill=WHITE, width=8)
    d.line([(s_ - 34, s_ - 17), (s_ + 0, s_ - 17)], fill=WHITE, width=8)
    im.alpha_composite(ring, (34, (h - ring.height) // 2))
    x = 34 + ring.width + 34
    n = text_layer("L’Élan by Esra", font("InterDisplay-ExtraBold.otf", 56), PLUM, pad=0)
    hd = text_layer(HANDLE, font("Inter-SemiBold.otf", 36), (190, 80, 140), pad=0)
    im.alpha_composite(n, (x, 44)); im.alpha_composite(hd, (x, 44 + n.height + 12))
    A.follow_btn_pos = (x, 44 + n.height + 12 + hd.height + 24)
    return im

def s_invite(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lt = t - CUE["ecris"]
    b, grow = bubble(lt)
    place(c, b, W / 2, 560 + 8 * math.sin(lt * 2.2), grow, 0.6 + 0.4 * back_out(prog(lt, 0, 0.4)))
    pa = prog(t, CUE["appel"], 0.5)
    if pa > 0:
        pulse = 1 + 0.03 * math.sin(max(0, t - CUE["appel"] - 0.6) * 5) * (t > CUE["appel"] + 0.6)
        place(c, A.appel, W / 2, 925, ease_out(prog(t, CUE["appel"], 0.2)), (0.5 + 0.5 * back_out(pa)) * pulse)
    # carte « Abonne-toi » avec ta photo
    pf = prog(t, CUE["abonne"], 0.55)
    if pf > 0:
        card = A.follow.copy()
        bx, by = A.follow_btn_pos
        bt = A.follow_btn
        tap = prog(t, CUE["abonne"] + 0.9, 0.5)       # petit « tap » sur le bouton
        bs = 1 - 0.08 * math.sin(math.pi * tap)
        if abs(bs - 1) > 1e-3: bt = bt.resize((round(bt.width * bs), round(bt.height * bs)), Image.BICUBIC)
        card.alpha_composite(bt, (int(bx - 60 + (A.follow_btn.width - bt.width) / 2), int(by - 60 + (A.follow_btn.height - bt.height) / 2)))
        if 0 < tap < 1:
            d = ImageDraw.Draw(card); cx, cy = bx - 60 + A.follow_btn.width / 2, by - 60 + A.follow_btn.height / 2
            r = 20 + 120 * ease_out(tap)
            d.ellipse((cx - r, cy - r * 0.55, cx + r, cy + r * 0.55), outline=WHITE + (int(220 * (1 - tap)),), width=6)
        put(c, glow(card), W / 2, 1290 + 40 * (1 - ease_out(pf)), pf, seed=12)
    for (x, y, ph, im) in [(150, 330, 0.2, A.spark), (960, 820, 1.0, A.spark), (930, 300, 2.0, A.spark_w), (120, 1080, 2.8, A.spark_w)]:
        place(c, im, x, y, ease_out(prog(lt, 0.3, 0.5)), 0.7 + 0.3 * math.sin(lt * 3 + ph), lt * 30 + ph * 50)
    return c

XF = 0.4
def frame(t):
    img = A.bg.copy(); img.alpha_composite(holo_floor(t))
    if t < CUE["moi"] + XF / 2:
        l = s_offre(t); p = prog(t, CUE["moi"] - XF / 2, XF)
        l, a = glitch_out(l, p, seed=9) if p > 0 else (l, 1)
        place(img, l, W / 2, H / 2, a)
    if CUE["moi"] - XF / 2 <= t < CUE["dissolve"] + 0.5:
        place(img, s_portrait(t), W / 2, H / 2, ease_in_out(prog(t, CUE["moi"] - XF / 2, XF)))
    if CUE["projet"] - 0.1 <= t < CUE["sortie"] + 0.45:
        l = s_projet(t); p = prog(t, CUE["sortie"], 0.4)
        l, a = glitch_out(l, p, seed=11) if p > 0 else (l, 1)
        place(img, l, W / 2, H / 2, a)
    if t >= CUE["ecris"]:
        place(img, s_invite(t), W / 2, H / 2)
    return img.convert("RGB")

def sfx_events():
    c = CUE; g = c["guide"]
    return [(0.05, "shimmer"), (1.4, "tick"), (c["moi"] - 0.15, "whoosh"), (c["moi"] + 0.4, "pop"),
            (c["dissolve"], "whoosh"), (c["projet"] + 0.1, "shimmer"),
            (c["idee"], "tick"), (c["offre_step"], "tick"), (c["contenu"], "tick"),
            (c["coaching"], "pop"), (g, "pop"), (g + 0.3, "whoosh"), (g + 0.95, "click"), (g + 1.3, "click"), (g + 1.65, "click"),
            (c["sortie"], "whoosh"), (c["ecris"] + 0.05, "pop"), (c["ecris"] + 0.6, "tick"), (c["appel"], "ding"), (c["abonne"], "shimmer"), (c["abonne"] + 0.9, "click")]

def main():
    build()
    os.makedirs(OUT, exist_ok=True)
    if "--stills" in sys.argv:
        d = os.path.join(OUT, "promo-apercus"); os.makedirs(d, exist_ok=True)
        for t in [0.0, 1.5, 3.25, 4.2, 4.85, 5.4, 7.2, 8.3, 10.5, 11.3, 12.6, 13.9]:
            frame(t).save(os.path.join(d, f"holo_{t:04.1f}.jpg"), quality=88)
        print("aperçus ->", d); return
    out = os.path.join(OUT, "promo-holo_sans-son.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-crf", "16", "-profile:v", "high", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
        if i % 60 == 0: print(f"  image {i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    json.dump({"end": DUR, "events": [{"t": t, "type": k} for t, k in sfx_events()]},
              open(os.path.join(OUT, "promo-holo_sfx.json"), "w"), indent=1)
    print("OK ->", out)

if __name__ == "__main__":
    main()
