#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news map image (1024x1024 PNG).

Local generation only (Pillow). The submitted program is main.py, which
copies the committed entry.png to /output using the standard library.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
NAVY = (8, 24, 44)
OCEAN = (16, 54, 94)
LAND = (217, 196, 143)
LAND2 = (188, 172, 122)
INK = (18, 28, 40)
PAPER = (247, 243, 233)
MUTED = (92, 104, 118)

BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)


# --- map projection: lon/lat -> pixels inside the map panel ---
MX0, MY0, MX1, MY1 = 24, 138, 1000, 452


def proj(lon, lat):
    x = MX0 + (lon + 172) / 362 * (MX1 - MX0)
    y = MY0 + (78 - lat) / 138 * (MY1 - MY0)
    return (x, y)


NORTH_AMERICA = [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
                 (-85, 66), (-80, 62), (-78, 58), (-65, 50), (-55, 47),
                 (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32),
                 (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26),
                 (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16),
                 (-83, 9), (-78, 8), (-83, 15), (-90, 14), (-95, 16),
                 (-102, 20), (-105, 23), (-110, 24), (-114, 30), (-117, 33),
                 (-122, 37), (-124, 46), (-130, 54), (-145, 60), (-158, 58),
                 (-165, 60)]
SOUTH_AMERICA = [(-78, 8), (-72, 12), (-64, 10), (-52, 5), (-44, -3),
                 (-35, -8), (-39, -15), (-40, -22), (-48, -26), (-52, -33),
                 (-58, -39), (-65, -41), (-65, -45), (-67, -50), (-69, -54),
                 (-71, -54), (-74, -50), (-73, -44), (-73, -37), (-71, -30),
                 (-70, -20), (-70, -18), (-75, -15), (-79, -8), (-80, -4),
                 (-77, 4)]
AFRICA = [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (38, 22),
          (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2),
          (40, -10), (38, -18), (35, -24), (32, -29), (26, -34),
          (19, -35), (17, -30), (15, -22), (13, -15), (12, -6), (9, -1),
          (9, 4), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-17, 21),
          (-15, 27), (-10, 31)]
EURASIA = [(-9, 37), (-9, 44), (-2, 49), (0, 51), (5, 53), (8, 55),
           (8, 57), (12, 56), (18, 56), (21, 59), (24, 59), (28, 60),
           (30, 64), (32, 70), (45, 68), (60, 69), (75, 72), (90, 75),
           (105, 77), (120, 73), (140, 72), (160, 70), (178, 66),
           (170, 60), (158, 52), (150, 45), (142, 42), (140, 35),
           (129, 33), (122, 30), (120, 25), (110, 20), (108, 12),
           (104, 8), (100, 6), (98, 10), (94, 17), (91, 22), (88, 22),
           (85, 19), (80, 13), (77, 8), (72, 20), (68, 23), (61, 25),
           (57, 26), (59, 22), (54, 16), (48, 14), (43, 12), (42, 15), (38, 20), (35, 28), (34, 31),
           (36, 36), (30, 36), (27, 37), (23, 36), (20, 40), (16, 38),
           (12, 44), (7, 44), (3, 43), (0, 39), (-2, 37)]
AUSTRALIA = [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33),
             (130, -32), (136, -35), (140, -38), (145, -38), (150, -37),
             (153, -30), (153, -25), (151, -20), (146, -19), (143, -15),
             (142, -11), (141, -17), (136, -15), (135, -12), (132, -11),
             (126, -14), (122, -17), (118, -20)]
ISLANDS = [  # (lon, lat, rx_deg, ry_deg) rough blobs: UK, Japan, Indonesia, NZ
    (-3, 54, 2, 3), (138, 37, 3, 4), (102, 0, 6, 2), (113, -1, 5, 2),
    (120, -2, 4, 2), (131, -3, 5, 2), (122, 13, 2, 4), (172, -42, 2, 4),
    (47, -19, 2, 5),
]

# (number, lon, lat, colour, kicker, headline, sub)
STORIES = [
    (1, 117, 39, (196, 52, 52), "ASIA - POLITICS",
     "Kim ends China state visit",
     "Tianjin tour caps a first in 44 years"),
    (2, 36, 50, (52, 92, 168), "EUROPE - WAR",
     "Kharkiv mourns six dead",
     "Day of mourning after station strike"),
    (3, 56, 26, (224, 122, 26), "MIDDLE EAST - ENERGY",
     "Hormuz tankers hit mines",
     "Oil climbs, Brent near $96 a barrel"),
    (4, -17, 20, (0, 128, 128), "AFRICA - DISASTER",
     "100+ feared dead at sea",
     "Migrant boat capsizes off Mauritania"),
    (5, -77, 39, (110, 72, 168), "AMERICAS - POLITICS",
     "Senate passes Epstein bill",
     "Unanimous vote sends bill to Trump"),
    (6, 2, 41, (28, 148, 84), "SPORT - FOOTBALL",
     "Barca beat Atletico 2-1",
     "Yamal scores, then limps off"),
]

TICKER = "GAIA maps 2.8bn stars  |  Gaza rain floods 20,000 tents  |  " \
         "'slopaganda' is Oxford's Word of 2026"


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # header
    d.text((28, 18), "THE WORLD IN ONE DAY", font=font(30), fill=(255, 209, 102))
    d.text((26, 52), "3 December 2026", font=font(74), fill=(255, 255, 255))
    pill = "THURSDAY"
    pw = d.textlength(pill, font=font(30)) + 44
    d.rounded_rectangle([W - 28 - pw, 66, W - 28, 118], 26, fill=(196, 52, 52))
    d.text((W - 28 - pw / 2, 92), pill, font=font(30), fill=(255, 255, 255),
           anchor="mm")

    # map panel
    d.rounded_rectangle([MX0, MY0, MX1, MY1], 18, fill=OCEAN)
    for lon in range(-150, 181, 30):  # graticule
        x0, y0 = proj(lon, 78)
        x1, y1 = proj(lon, -60)
        d.line([x0, MY0 + 8, x1, MY1 - 8], fill=(30, 78, 122), width=1)
    for lat in range(-45, 76, 15):
        x0, y0 = proj(-172, lat)
        x1, y1 = proj(190, lat)
        d.line([MX0 + 8, y0, MX1 - 8, y1], fill=(30, 78, 122), width=1)
    for poly, col in [(NORTH_AMERICA, LAND), (SOUTH_AMERICA, LAND2),
                      (AFRICA, LAND), (EURASIA, LAND2), (AUSTRALIA, LAND)]:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=col)
    greenland = [(-58, 64), (-52, 69), (-45, 74), (-32, 76), (-21, 72),
                 (-24, 68), (-34, 66), (-43, 60), (-50, 60)]
    d.polygon([proj(lon, lat) for lon, lat in greenland], fill=LAND)
    for lon, lat, rx, ry in ISLANDS:
        cx, cy = proj(lon, lat)
        sx = rx / 362 * (MX1 - MX0)
        sy = ry / 138 * (MY1 - MY0)
        d.ellipse([cx - sx, cy - sy, cx + sx, cy + sy], fill=LAND)

    # numbered pins on the map
    for num, lon, lat, col, *_ in STORIES:
        cx, cy = proj(lon, lat)
        d.ellipse([cx - 21, cy - 21, cx + 21, cy + 21], fill=col,
                  outline=(255, 255, 255), width=4)
        d.text((cx, cy + 1), str(num), font=font(30), fill=(255, 255, 255),
               anchor="mm")

    # story panels, 3 x 2
    gx, gy, gap = 24, 466, 12
    pw = (W - 2 * gx - 2 * gap) // 3
    ph = 214
    for i, (num, lon, lat, col, kicker, head, sub) in enumerate(STORIES):
        x = gx + (i % 3) * (pw + gap)
        y = gy + (i // 3) * (ph + gap)
        d.rounded_rectangle([x, y, x + pw, y + ph], 14, fill=PAPER)
        d.rounded_rectangle([x, y, x + pw, y + 14], 7, fill=col)
        d.rectangle([x, y + 8, x + pw, y + 14], fill=col)
        d.ellipse([x + 16, y + 26, x + 58, y + 68], fill=col)
        d.text((x + 37, y + 48), str(num), font=font(30),
               fill=(255, 255, 255), anchor="mm")
        d.text((x + 68, y + 33), kicker, font=font(21), fill=col)
        ty = y + 72
        for line in wrap(d, head, font(33), pw - 32):
            d.text((x + 16, ty), line, font=font(33), fill=INK)
            ty += 37
        for line in wrap(d, sub, font(23, bold=False), pw - 32):
            d.text((x + 16, ty + 2), line, font=font(23, bold=False),
                   fill=MUTED)
            ty += 27

    # ticker strip
    ty0 = gy + 2 * ph + gap + 14
    d.rounded_rectangle([24, ty0, W - 24, ty0 + 62], 14, fill=(255, 209, 102))
    size = 27
    while d.textlength(TICKER, font=font(size)) > W - 80 and size > 18:
        size -= 1
    d.text((W / 2, ty0 + 32), TICKER, font=font(size), fill=INK, anchor="mm")

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
