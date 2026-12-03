#!/usr/bin/env python3
"""Render the 3 December 2026 news map as a 1024x1024 PNG.

Only Pillow is used, and only locally: the submitted entrypoint is
main.py, which copies the committed entry.png into the output folder
with nothing but the standard library.  The layout is a dated header,
a world map with six numbered story pins, a 3-by-2 grid of story
cards matching those pins, and a ticker strip along the bottom.
"""
from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
BACKGROUND = (8, 24, 44)
OCEAN_BLUE = (16, 54, 94)
GRATICULE = (30, 78, 122)
SAND = (217, 196, 143)
SAND_DARK = (188, 172, 122)
CARD_INK = (18, 28, 40)
CARD_PAPER = (247, 243, 233)
CARD_MUTED = (92, 104, 118)
GOLD = (255, 209, 102)
WHITE = (255, 255, 255)
PILL_RED = (196, 52, 52)

FONT_DIR = "/usr/share/fonts/truetype/noto/"


def typeface(points, bold=True):
    """Load Noto Sans at the requested size, bold unless told otherwise."""
    filename = "NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"
    return ImageFont.truetype(FONT_DIR + filename, points)


# The map panel occupies this rectangle; every coastline point below is
# stored as longitude/latitude and projected into it.
MAP_LEFT, MAP_TOP, MAP_RIGHT, MAP_BOTTOM = 24, 138, 1000, 452


def project(longitude, latitude):
    """Map a lon/lat pair into panel pixels (equirectangular, cropped)."""
    x = MAP_LEFT + (longitude + 172) / 362 * (MAP_RIGHT - MAP_LEFT)
    y = MAP_TOP + (78 - latitude) / 138 * (MAP_BOTTOM - MAP_TOP)
    return x, y


def coastline(spec):
    """Parse a compact 'lon,lat lon,lat ...' outline into point tuples."""
    points = []
    for pair in spec.split():
        lon, lat = pair.split(",")
        points.append((int(lon), int(lat)))
    return points


# Simplified continent outlines, coarse enough to read at panel size.
CONTINENTS = [
    (SAND, coastline(
        "-168,66 -140,70 -125,71 -110,68 -95,69 -85,66 -80,62 -78,58 "
        "-65,50 -55,47 -65,44 -70,42 -74,39 -76,35 -80,32 -81,26 "
        "-84,30 -89,30 -94,29 -97,26 -97,22 -94,18 -90,21 -87,21 "
        "-88,16 -83,9 -78,8 -83,15 -90,14 -95,16 -102,20 -105,23 "
        "-110,24 -114,30 -117,33 -122,37 -124,46 -130,54 -145,60 "
        "-158,58 -165,60")),
    (SAND_DARK, coastline(
        "-78,8 -72,12 -64,10 -52,5 -44,-3 -35,-8 -39,-15 -40,-22 "
        "-48,-26 -52,-33 -58,-39 -65,-41 -65,-45 -67,-50 -69,-54 "
        "-71,-54 -74,-50 -73,-44 -73,-37 -71,-30 -70,-20 -70,-18 "
        "-75,-15 -79,-8 -80,-4 -77,4")),
    (SAND, coastline(
        "-6,35 10,37 20,32 32,31 35,28 38,22 40,15 43,12 48,11 51,12 "
        "48,5 42,-2 40,-10 38,-18 35,-24 32,-29 26,-34 19,-35 17,-30 "
        "15,-22 13,-15 12,-6 9,-1 9,4 -2,5 -8,5 -13,8 -17,15 -17,21 "
        "-15,27 -10,31")),
    (SAND_DARK, coastline(
        "-9,37 -9,44 -2,49 0,51 5,53 8,55 8,57 12,56 18,56 21,59 "
        "24,59 28,60 30,64 32,70 45,68 60,69 75,72 90,75 105,77 "
        "120,73 140,72 160,70 178,66 170,60 158,52 150,45 142,42 "
        "140,35 129,33 122,30 120,25 110,20 108,12 104,8 100,6 98,10 "
        "94,17 91,22 88,22 85,19 80,13 77,8 72,20 68,23 61,25 57,26 "
        "59,22 54,16 48,14 43,12 42,15 38,20 35,28 34,31 36,36 30,36 "
        "27,37 23,36 20,40 16,38 12,44 7,44 3,43 0,39 -2,37")),
    (SAND, coastline(
        "113,-22 114,-28 115,-34 118,-35 124,-33 130,-32 136,-35 "
        "140,-38 145,-38 150,-37 153,-30 153,-25 151,-20 146,-19 "
        "143,-15 142,-11 141,-17 136,-15 135,-12 132,-11 126,-14 "
        "122,-17 118,-20")),
    (SAND, coastline(
        "-58,64 -52,69 -45,74 -32,76 -21,72 -24,68 -34,66 -43,60 "
        "-50,60")),
]

# Island blobs as (lon, lat, radius_lon_deg, radius_lat_deg): Britain,
# Japan, the Indonesian chain, the Philippines, New Zealand, Madagascar.
ISLAND_BLOBS = [
    (-3, 54, 2, 3), (138, 37, 3, 4), (102, 0, 6, 2), (113, -1, 5, 2),
    (120, -2, 4, 2), (131, -3, 5, 2), (122, 13, 2, 4), (172, -42, 2, 4),
    (47, -19, 2, 5),
]

# One record per story: pin number, pin position, accent colour, then
# the kicker, headline and supporting line printed on its card.
STORIES = [
    dict(number=1, lon=117, lat=39, colour=(196, 52, 52),
         kicker="ASIA - POLITICS", headline="Kim ends China state visit",
         detail="Tianjin tour caps a first in 44 years"),
    dict(number=2, lon=36, lat=50, colour=(52, 92, 168),
         kicker="EUROPE - WAR", headline="Kharkiv mourns six dead",
         detail="Day of mourning after station strike"),
    dict(number=3, lon=56, lat=26, colour=(224, 122, 26),
         kicker="MIDDLE EAST - ENERGY", headline="Hormuz tankers hit mines",
         detail="Oil climbs, Brent near $96 a barrel"),
    dict(number=4, lon=-17, lat=20, colour=(0, 128, 128),
         kicker="AFRICA - DISASTER", headline="100+ feared dead at sea",
         detail="Migrant boat capsizes off Mauritania"),
    dict(number=5, lon=-77, lat=39, colour=(110, 72, 168),
         kicker="AMERICAS - POLITICS", headline="Senate passes Epstein bill",
         detail="Unanimous vote sends bill to Trump"),
    dict(number=6, lon=2, lat=41, colour=(28, 148, 84),
         kicker="SPORT - FOOTBALL", headline="Barca beat Atletico 2-1",
         detail="Yamal scores, then limps off"),
]

TICKER_TEXT = ("GAIA maps 2.8bn stars  |  Gaza rain floods 20,000 tents  |  "
               "'slopaganda' is Oxford's Word of 2026")


def wrapped_lines(draw, text, face, max_width):
    """Greedy word wrap measured with the real font metrics."""
    lines, current = [], ""
    for word in text.split():
        candidate = (current + " " + word).strip()
        if draw.textlength(candidate, font=face) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def weekday_pill(draw, weekday):
    """Red rounded label at the header's right edge, sized to its text."""
    face = typeface(30)
    pill_width = draw.textlength(weekday, font=face) + 44
    right_edge = SIZE - 28
    draw.rounded_rectangle(
        [right_edge - pill_width, 66, right_edge, 118], 26, fill=PILL_RED)
    draw.text((right_edge - pill_width / 2, 92), weekday,
              font=face, fill=WHITE, anchor="mm")


def draw_header(draw):
    draw.text((28, 18), "THE WORLD IN ONE DAY", font=typeface(30), fill=GOLD)
    draw.text((26, 52), "3 December 2026", font=typeface(74), fill=WHITE)
    weekday_pill(draw, "THURSDAY")


def draw_map(draw):
    draw.rounded_rectangle(
        [MAP_LEFT, MAP_TOP, MAP_RIGHT, MAP_BOTTOM], 18, fill=OCEAN_BLUE)
    for lon in range(-150, 181, 30):
        x_top, _ = project(lon, 78)
        x_bottom, _ = project(lon, -60)
        draw.line([x_top, MAP_TOP + 8, x_bottom, MAP_BOTTOM - 8],
                  fill=GRATICULE, width=1)
    for lat in range(-45, 76, 15):
        _, y = project(-172, lat)
        draw.line([MAP_LEFT + 8, y, MAP_RIGHT - 8, y],
                  fill=GRATICULE, width=1)
    for colour, outline in CONTINENTS:
        draw.polygon([project(lon, lat) for lon, lat in outline], fill=colour)
    for lon, lat, radius_lon, radius_lat in ISLAND_BLOBS:
        centre_x, centre_y = project(lon, lat)
        span_x = radius_lon / 362 * (MAP_RIGHT - MAP_LEFT)
        span_y = radius_lat / 138 * (MAP_BOTTOM - MAP_TOP)
        draw.ellipse([centre_x - span_x, centre_y - span_y,
                      centre_x + span_x, centre_y + span_y], fill=SAND)
    for story in STORIES:
        centre_x, centre_y = project(story["lon"], story["lat"])
        draw.ellipse([centre_x - 21, centre_y - 21,
                      centre_x + 21, centre_y + 21],
                     fill=story["colour"], outline=WHITE, width=4)
        draw.text((centre_x, centre_y + 1), str(story["number"]),
                  font=typeface(30), fill=WHITE, anchor="mm")


def draw_cards(draw):
    margin, top, gap = 24, 466, 12
    card_width = (SIZE - 2 * margin - 2 * gap) // 3
    card_height = 214
    for index, story in enumerate(STORIES):
        x = margin + (index % 3) * (card_width + gap)
        y = top + (index // 3) * (card_height + gap)
        colour = story["colour"]
        draw.rounded_rectangle([x, y, x + card_width, y + card_height],
                               14, fill=CARD_PAPER)
        draw.rounded_rectangle([x, y, x + card_width, y + 14], 7, fill=colour)
        draw.rectangle([x, y + 8, x + card_width, y + 14], fill=colour)
        draw.ellipse([x + 16, y + 26, x + 58, y + 68], fill=colour)
        draw.text((x + 37, y + 48), str(story["number"]),
                  font=typeface(30), fill=WHITE, anchor="mm")
        draw.text((x + 68, y + 33), story["kicker"],
                  font=typeface(21), fill=colour)
        cursor_y = y + 72
        for line in wrapped_lines(draw, story["headline"], typeface(33),
                                  card_width - 32):
            draw.text((x + 16, cursor_y), line, font=typeface(33),
                      fill=CARD_INK)
            cursor_y += 37
        for line in wrapped_lines(draw, story["detail"],
                                  typeface(23, bold=False), card_width - 32):
            draw.text((x + 16, cursor_y + 2), line,
                      font=typeface(23, bold=False), fill=CARD_MUTED)
            cursor_y += 27
    return top + 2 * card_height + gap + 14


def draw_ticker(draw, top):
    draw.rounded_rectangle([24, top, SIZE - 24, top + 62], 14, fill=GOLD)
    points = 27
    while draw.textlength(TICKER_TEXT, font=typeface(points)) > SIZE - 80 \
            and points > 18:
        points -= 1
    draw.text((SIZE / 2, top + 32), TICKER_TEXT, font=typeface(points),
              fill=CARD_INK, anchor="mm")


def main():
    canvas = Image.new("RGB", (SIZE, SIZE), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw_header(draw)
    draw_map(draw)
    ticker_top = draw_cards(draw)
    draw_ticker(draw, ticker_top)
    canvas.save("entry.png", optimize=True)
    print("wrote entry.png", canvas.size)


if __name__ == "__main__":
    main()
