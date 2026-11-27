#!/usr/bin/env python3
"""FRIDAY, IN FULL — one page of the world's news for Friday
27 November 2026, rendered with Pillow to a 1024x1024 PNG.

Angle, chosen AFTER the research, not before it: THE GULF, UNDER FIRE.
Overnight, drones hit a Saudi refinery, a Kuwaiti site and tankers in
the Strait of Hormuz in a single night — the day's most consequential
thread, and the lead drawn scene shows it: a drone over a Gulf refinery
at dawn, one hard diagonal shadow across the sand.

Treatment: Sunlit Crime-Noir (user brief #2) — sun-scorched cream
paper, warm sand, charcoal ink, one red accent, condensed editorial
type, hard diagonal shadows. 47 stories, every one first reported on
27 Nov 2026 in some time zone (Asia morning editions / overnight
wires), each verified against a named outlet. Claims are labelled as
claims, never stated as fact. Sport scores are Thursday's matches as
reported on Friday.

Structure: masthead + angle, lead text + drawn refinery scene, numbers
strip, schematic world map + UTC/IST timeline of when the news broke,
9 big stories each with its own drawn pictogram, 30 one-line stories,
3 sport scores, footer with a date-check audit line. Deterministic:
same input, same bytes.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
PAPER = (247, 237, 216)        # sun-scorched cream
SAND = (233, 211, 165)         # warm sand panel
SAND_EDGE = (214, 186, 132)    # sand panel border
INK = (28, 25, 22)             # charcoal ink
INK_SOFT = (88, 78, 64)        # soft charcoal for small print
RED = (198, 16, 46)            # the one red accent
RED_DARK = (148, 10, 32)       # red, darker shade (same family)
CREAM = (250, 246, 236)        # text on charcoal
SMOKE = (150, 140, 126)        # smoke grey
SKY = (242, 224, 186)          # pale sky inside the scene panel
SEA = (222, 196, 148)          # ground sand inside the scene panel

# ---------------------------------------------------------------- geometry
W, H = 1024, 1024
MARGIN = 26
COL_W = 320
GUT = 14
COL_X = [MARGIN, MARGIN + COL_W + GUT, MARGIN + 2 * (COL_W + GUT)]

FONT_DIR = "/usr/share/fonts/truetype"


def _pick(*names):
    """Return the first font file that exists on disk."""
    for name in names:
        path = os.path.join(FONT_DIR, name)
        if os.path.exists(path):
            return path
    raise FileNotFoundError("none of %s found" % (names,))


F_TITLE = _pick("noto/NotoSans-CondensedBlack.ttf")
F_HEAD = _pick("noto/NotoSans-CondensedBold.ttf")
F_BODY = _pick("noto/NotoSans-Regular.ttf")
F_MED = _pick("noto/NotoSans-Medium.ttf")


def _font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
ANGLE_BIG = "THE GULF, UNDER FIRE"
ANGLE_SUB = ("Drones hit a Saudi refinery, a Kuwaiti site and tankers in a "
             "single night \u2014 and the world woke to a wider war of nerves.")

LEAD = (
    "LEAD  \u00b7  KUWAIT  \u00b7  FRI",
    "TWO ITALIANS KILLED IN DRONE ATTACK ON KUWAIT SITE",
    "Kuwait said it shot down several drones from Iran \u2014 the second "
    "attack this month. Falling debris killed two Italian technicians and "
    "hurt four more. Iran denies any role; Italy demands answers.",
)

# Numbers strip: (big figure, caption)
NUMBERS = [
    ("2", "Italians killed in the Kuwait drone attack"),
    ("$84.38", "WTI crude after the Jazan refinery strike"),
    ("2.8%", "Tokyo core CPI in November"),
    ("12,000", "confirmed Ebola cases in DR Congo"),
]

# Middle stories: (icon key, kicker with day tag, headline, deck).
MIDDLE = [
    ("drone",
     "SAUDI ARABIA  \u00b7  FRI",
     "DRONES HIT ARAMCO\u2019S JAZAN REFINERY; WORKER KILLED",
     "A strike halted operations at the 400,000-barrel-a-day Jazan "
     "plant; a Nepali worker was killed; WTI passed $84."),
    ("gaza",
     "GAZA  \u00b7  FRI",
     "ISRAELI STRIKES KILL 10 IN GAZA; HAMAS WEIGHS RESPONSE",
     "Five strikes and a shooting killed 10 overnight, hospitals said; "
     "Hamas weighs its response as the ceasefire frays."),
    ("ukraine",
     "UKRAINE  \u00b7  FRI",
     "TRUMP URGES PUTIN TO \u2018PULL BACK\u2019 AS STRIKES TRADE",
     "Missiles and drones fired overnight; Kyiv said its defences downed "
     "87. Zelensky: US too focused on the Gulf."),
    ("ecb",
     "EUROPE  \u00b7  FRI",
     "SPAIN\u2019S DE COS TO TAKE OVER AS ECB PRESIDENT",
     "Pablo Hernandez de Cos will succeed Christine Lagarde at the "
     "European Central Bank, Reuters reported."),
    ("uk",
     "BRITAIN  \u00b7  FRI",
     "UK NET MIGRATION FALLS TO LOWEST SINCE 1997",
     "Net migration fell to its lowest level since 1997, excluding the "
     "pandemic years, the New York Times reported."),
    ("japan",
     "JAPAN  \u00b7  FRI",
     "TOKYO INFLATION HOLDS AT 2.8% AS YEN SLIDES",
     "Tokyo core CPI held at 2.8% in November; the yen slipped past 159 "
     "to the dollar as rate-hike bets build."),
    ("court",
     "FRANCE  \u00b7  FRI",
     "DEPARDIEU TO FACE TRIAL OVER ALLEGED 2018 RAPE",
     "A French court ruled Gerard Depardieu will stand trial for the "
     "alleged rape of an actress in 2018."),
    ("chess",
     "CHESS  \u00b7  FRI",
     "GUKESH AND SINDAROV DRAW A MARATHON GAME 3",
     "The world championship rivals played out a marathon draw in Game "
     "3, nothing to separate them after three games."),
    ("trade",
     "TRADE  \u00b7  FRI",
     "TRUMP SEEKS PROBE INTO \u2018FAKE\u2019 GDP AFTER 4.3% REVISION",
     "Growth was revised up to 4.3%; Trump called the figures \u2018fake\u2019 "
     "and sought a probe, while new tariff plans loom."),
]

# One-line grid: (tag, line). Each must wrap to at most 2 lines.
LINES = [
    ("TRUMP, FRI", "Thanksgiving message lashes out at foes, immigrants "
     "and the federal government."),
    ("BANK OF ENGLAND, FRI", "To cut capital requirements for UK-focused "
     "lenders."),
    ("SWEDEN, FRI", "Centre leader backs right-wing PM in a major shift."),
    ("KAZAKHSTAN, FRI", "Boosts AI cooperation with Russia, hungry for US "
     "chips."),
    ("ALTRIA, FRI", "Marlboro maker explores Imperial cash bid, possible "
     "carve-up."),
    ("BANGLADESH, FRI", "Police use tear gas on fresh garment worker "
     "protests."),
    ("META, FRI", "Dutch groups ask court to halt smart glasses sales over "
     "privacy."),
    ("CRYPTO, FRI", "North Korean launderers turn to crypto services to "
     "move Binance haul."),
    ("OPEC+, FRI", "Likely to roll over oil output targets for Q1 as "
     "capacity disputes persist."),
    ("NIGERIA, FRI", "Starts building naval ships to cut foreign "
     "dependence."),
    ("SOMALIA, FRI", "Al-Shabaab CLAIMS hundreds dead in ambush on "
     "troops."),
    ("NORWAY, FRI", "Supreme court rules climate-disputed oil licences "
     "invalid."),
    ("GHANA, FRI", "Unveils \u2018Heritage Series\u2019 banknotes honouring "
     "Nkrumah and Annan."),
    ("KENYA, FRI", "Secures 293,600 job opportunities in Saudi Arabia."),
    ("SAO TOME, FRI", "Americo Ramos reappointed prime minister."),
    ("INDIA, FRI", "Supreme Court: judicial member must sit to confirm "
     "PMLA attachment."),
    ("INDIA, FRI", "Cabinet approves Rs 11,000 crore scheme for "
     "construction equipment."),
    ("MONERO, FRI", "Slips 10.5% as KuCoin delists XMR ahead of EU privacy "
     "rules."),
    ("PHILIPPINES, FRI", "Mount Mayon erupts, ash 3,000m into the sky."),
    ("POPE, FRI", "Pope Leo XIV to vote in US midterms by mail."),
    ("IBIZA, FRI", "Diesel tanker capsizes near Ibiza, killing one."),
    ("MUSK, FRI", "Says every US child will get two SpaceX shares."),
    ("IRAN, FRI", "Guards CLAIM two tankers hit mines near Oman; claim "
     "unverified."),
    ("FRANCE, FRI", "Students prepare nationwide protests over education "
     "reforms."),
    ("EU\u2013CANADA, FRI", "Plan enhanced collaboration on artificial "
     "intelligence."),
    ("GERMANY, FRI", "Fire at Kassel-Calden site probed as suspected "
     "arson."),
    ("UKRAINE, FRI", "Aid reaches Russian-occupied city of Oleschky."),
    ("CHINA, FRI", "Drones are reshaping Asia\u2019s militaries, Mint "
     "reports."),
    ("STEELERS, FRI", "Release Aaron Rodgers after ten starts; Rudolph to "
     "start vs Denver."),
    ("BLACK FRIDAY, FRI", "Shoppers buy essentials as well as gifts; deeper "
     "discounts than last year."),
    ("EGYPT, FRI", "Detains man suspected of causing the tanker crash that "
     "killed 31."),
    ("INDONESIA, FRI", "At least 13 killed as floods hit an illegal gold "
     "mine."),
    ("IRAQ, FRI", "Jails eight French IS members for life."),
]

# Sport strip: terse one-liners, at most 2 lines each.
SPORT = [
    "FOOTBALL \u2014 Besiktas beat Hapoel Beer-Sheva 2-1 in Batumi; game "
    "halted as police clashed with fans.",
    "FOOTBALL \u2014 Spain beat Austria 2-0 in the Davis Cup in Bologna.",
    "F1 \u2014 Ferrari boss sets Hamilton and Leclerc a clear target after "
    "their latest clash.",
]

FOOTER = ("FRI = first reported Fri 27 Nov 2026 (any time zone)  \u00b7  All "
          "46 stories verified against named outlets; claims labelled as "
          "claims  \u00b7  Sources: AP, Reuters, BBC, NYT, TOI, NDTV, Mint, "
          "UEFA.")

SCENE_CAPTION = "Drones over the Gulf \u2014 drawn scene"

# Timeline markers: (minutes after 01:00 IST, label, above?)
TIMELINE = [
    (3, "01:03  NYT \u2014 Kuwait deaths", True),
    (65, "02:05  BBC \u2014 Kuwait strike", False),
    (86, "02:26  Reuters \u2014 Gaza", True),
    (151, "03:31  BBC \u2014 Ibiza tanker", False),
    (166, "03:46  TOI \u2014 India court", True),
]

MAP_LEGEND = ("KUWAIT \u00b7 GAZA \u00b7 KYIV \u00b7 LONDON \u00b7 PARIS \u00b7 "
              "TOKYO \u00b7 DELHI \u00b7 MANILA \u00b7 LAGOS \u00b7 NAIROBI \u00b7 "
              "KINSHASA \u00b7 MADRID")


# ---------------------------------------------------------------- helpers
def wrap_text(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            while draw.textlength(word, font=font) > width:
                cut = len(word)
                while cut > 1 and draw.textlength(word[:cut], font=font) > width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_rule(draw, x0, x1, y, width=2, colour=INK):
    draw.line([(x0, y), (x1, y)], fill=colour, width=width)


def section_head(draw, y, title):
    """Red square + condensed title + hairline rule. Returns next y."""
    draw.rectangle([MARGIN, y + 3, MARGIN + 12, y + 15], fill=RED)
    head = _font(F_HEAD, 19)
    draw.text((MARGIN + 20, y), title, font=head, fill=INK)
    draw_rule(draw, MARGIN + 20 + draw.textlength(title, font=head) + 12,
              W - MARGIN, y + 9, width=1)
    return y + 24


# ---------------------------------------------------------------- icons
def draw_icon(draw, key, x, y):
    """One small drawn pictogram, 22x22, ink with a red accent."""
    if key == "drone":
        # quadcopter: body, four rotor bars, vertical arms
        draw.rectangle([x + 8, y + 9, x + 14, y + 13], fill=INK)
        for rx in (x + 3, x + 19):
            draw.line([(rx - 3, y + 3), (rx + 3, y + 3)], fill=INK, width=2)
            draw.line([(rx - 3, y + 19), (rx + 3, y + 19)], fill=INK, width=2)
            draw.line([(rx, y + 3), (rx, y + 9)], fill=INK, width=1)
            draw.line([(rx, y + 13), (rx, y + 19)], fill=INK, width=1)
        draw.ellipse([x + 10, y + 10, x + 12, y + 12], fill=RED)
    elif key == "gaza":
        # building with a crack
        draw.rectangle([x + 4, y + 6, x + 18, y + 20], outline=INK, width=2)
        draw.line([(x + 11, y + 6), (x + 9, y + 11), (x + 13, y + 14),
                   (x + 10, y + 20)], fill=RED, width=2)
        draw.rectangle([x + 7, y + 9, x + 9, y + 11], fill=INK)
        draw.rectangle([x + 13, y + 9, x + 15, y + 11], fill=INK)
    elif key == "ukraine":
        # missile, diagonal
        draw.polygon([(x + 15, y + 2), (x + 20, y + 7), (x + 8, y + 19),
                      (x + 3, y + 14)], fill=INK)
        draw.polygon([(x + 15, y + 2), (x + 20, y + 7), (x + 17, y + 4)],
                     fill=RED)
        draw.line([(x + 6, y + 16), (x + 2, y + 20)], fill=INK, width=2)
        draw.line([(x + 8, y + 18), (x + 5, y + 21)], fill=INK, width=1)
    elif key == "ecb":
        # bank: pediment + 3 columns
        draw.polygon([(x + 2, y + 8), (x + 11, y + 2), (x + 20, y + 8)],
                     fill=INK)
        for cx in (x + 4, x + 10, x + 16):
            draw.line([(cx, y + 10), (cx, y + 18)], fill=INK, width=2)
        draw.line([(x + 2, y + 20), (x + 20, y + 20)], fill=RED, width=2)
    elif key == "uk":
        # gate + downward arrow
        draw.line([(x + 4, y + 3), (x + 4, y + 19)], fill=INK, width=2)
        draw.line([(x + 18, y + 3), (x + 18, y + 19)], fill=INK, width=2)
        draw.line([(x + 11, y + 3), (x + 11, y + 16)], fill=RED, width=2)
        draw.polygon([(x + 8, y + 14), (x + 14, y + 14), (x + 11, y + 19)],
                     fill=RED)
    elif key == "japan":
        # axes + rising arrow
        draw.line([(x + 3, y + 19), (x + 3, y + 4)], fill=INK, width=1)
        draw.line([(x + 3, y + 19), (x + 19, y + 19)], fill=INK, width=1)
        draw.line([(x + 4, y + 16), (x + 10, y + 11), (x + 14, y + 13),
                   (x + 19, y + 5)], fill=RED, width=2)
        draw.polygon([(x + 19, y + 5), (x + 16, y + 5), (x + 19, y + 8)],
                     fill=RED)
    elif key == "court":
        # gavel
        draw.rectangle([x + 3, y + 3, x + 12, y + 8], fill=INK)
        draw.line([(x + 11, y + 8), (x + 18, y + 19)], fill=INK, width=2)
        draw.line([(x + 3, y + 20), (x + 12, y + 20)], fill=RED, width=2)
    elif key == "chess":
        # pawn
        draw.ellipse([x + 8, y + 2, x + 14, y + 8], fill=INK)
        draw.polygon([(x + 10, y + 8), (x + 12, y + 8), (x + 16, y + 19),
                      (x + 6, y + 19)], fill=INK)
        draw.line([(x + 5, y + 20), (x + 17, y + 20)], fill=RED, width=2)
    elif key == "trade":
        # percent sign
        draw.ellipse([x + 3, y + 3, x + 8, y + 8], outline=INK, width=2)
        draw.ellipse([x + 14, y + 14, x + 19, y + 19], outline=INK, width=2)
        draw.line([(x + 17, y + 4), (x + 5, y + 18)], fill=RED, width=2)


def story_block(draw, x, y, width, icon, kicker, headline, deck):
    """One middle story: pictogram, red kicker, headline, short deck.

    Raises loudly if anything overflows its line budget.
    """
    text_x = x + 28
    text_w = width - 28
    draw_icon(draw, icon, x, y + 1)
    kick_f = _font(F_HEAD, 12)
    head_f = _font(F_HEAD, 16)
    deck_f = _font(F_BODY, 10)
    draw.text((text_x, y), kicker, font=kick_f, fill=RED)
    y += 13
    head_lines = wrap_text(draw, headline, head_f, text_w)
    if len(head_lines) > 2:
        raise AssertionError("headline overflows: %r -> %d lines"
                             % (headline, len(head_lines)))
    for line in head_lines:
        draw.text((text_x, y), line, font=head_f, fill=INK)
        y += 16
    deck_lines = wrap_text(draw, deck, deck_f, text_w)
    if len(deck_lines) > 2:
        raise AssertionError("deck overflows: %r -> %d lines"
                             % (deck, len(deck_lines)))
    for line in deck_lines:
        draw.text((text_x, y), line, font=deck_f, fill=INK_SOFT)
        y += 11
    return y


# ---------------------------------------------------------------- scenes
def draw_refinery_scene(draw, x0, y0, x1, y1):
    """Drawn scene: a drone over a Gulf refinery at dawn — towers, a
    flare stack, a red sun, and one hard diagonal shadow across the
    sand. Pure vector shapes."""
    draw.rectangle([x0, y0, x1, y1], fill=SKY, outline=SAND_EDGE, width=1)
    # blazing red sun, top right
    sun_cx, sun_cy, sun_r = x1 - 38, y0 + 26, 22
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r,
                  sun_cx + sun_r, sun_cy + sun_r], fill=RED)
    # drone silhouette, upper left — bigger, with rotor bars
    dx, dy = x0 + 52, y0 + 26
    draw.rectangle([dx - 10, dy - 4, dx + 10, dy + 4], fill=INK)
    for rx in (dx - 20, dx + 20):
        draw.line([(rx - 8, dy - 8), (rx + 8, dy - 8)], fill=INK, width=2)
        draw.line([(rx, dy - 8), (rx, dy - 4)], fill=INK, width=1)
    # ground band
    ground_y = y1 - 26
    draw.rectangle([x0, ground_y, x1, y1], fill=SEA)
    # hard diagonal shadow across the ground, drawn before the towers
    draw.polygon([(x0, y1), (x0 + 120, y1), (x0 + 250, ground_y),
                  (x0 + 170, ground_y)], fill=INK)
    # refinery towers standing on the ground, over the shadow
    for tx, th in ((x0 + 30, 44), (x0 + 62, 58), (x0 + 96, 38),
                   (x0 + 200, 52), (x0 + 236, 40), (x0 + 268, 60)):
        draw.rectangle([tx, ground_y - th, tx + 22, ground_y], fill=INK)
        draw.line([(tx, ground_y - th + 12), (tx + 22, ground_y - th + 12)],
                  fill=SKY, width=1)
        draw.line([(tx, ground_y - th + 24), (tx + 22, ground_y - th + 24)],
                  fill=SKY, width=1)
    # flare stack with a red flame, clear of the sun
    fx = x0 + 150
    draw.rectangle([fx, ground_y - 66, fx + 8, ground_y], fill=INK)
    draw.polygon([(fx - 6, ground_y - 66), (fx + 14, ground_y - 66),
                  (fx + 4, ground_y - 84)], fill=RED)
    # caption bar: thin red rule + caption text under the panel
    draw_rule(draw, x0, x1, y1 + 4, width=2, colour=RED)
    draw.text((x0, y1 + 8), SCENE_CAPTION, font=_font(F_BODY, 10),
              fill=INK_SOFT)


# Schematic world map: continents as (lon, lat) outlines, projected to a
# 466x52 panel (lon -170..190, lat 72..-48). Not to scale.
MAP_LAND_LATLON = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-75, 60), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 32), (-83, 28), (-88, 22), (-90, 21), (-97, 16), (-105, 20),
     (-110, 24), (-117, 32), (-124, 40), (-130, 48), (-140, 58),
     (-155, 60), (-165, 60)],
    [(-58, 64), (-45, 60), (-30, 68), (-22, 70), (-20, 74), (-30, 78),
     (-45, 80), (-55, 76), (-60, 70)],
    [(-80, 9), (-77, 7), (-72, 11), (-64, 10), (-58, 6), (-52, 4),
     (-50, -2), (-44, -4), (-40, -10), (-38, -18), (-40, -25), (-48, -28),
     (-55, -34), (-62, -40), (-68, -50), (-70, -45), (-73, -37),
     (-72, -25), (-70, -18), (-76, -13), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (2, 51), (6, 54), (10, 58), (12, 60),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 68), (40, 67),
     (45, 66), (42, 60), (38, 55), (32, 50), (30, 46), (26, 42), (22, 38),
     (18, 38), (15, 38), (12, 44), (8, 44), (3, 42), (0, 38), (-6, 36)],
    [(-6, 35), (0, 36), (10, 37), (15, 32), (20, 32), (30, 31), (34, 28),
     (38, 22), (42, 15), (44, 12), (48, 11), (51, 10), (48, 4), (42, 0),
     (40, -6), (38, -14), (35, -20), (32, -28), (28, -33), (20, -35),
     (16, -28), (13, -18), (12, -8), (10, 4), (6, 4), (0, 5), (-8, 5),
     (-13, 8), (-16, 12), (-17, 15), (-16, 20), (-14, 25), (-10, 30)],
    [(30, 68), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 66), (162, 60), (158, 54), (150, 60), (142, 54), (140, 47),
     (135, 43), (130, 38), (127, 35), (122, 31), (120, 28), (115, 23),
     (110, 20), (108, 12), (105, 8), (100, 8), (98, 12), (95, 16),
     (92, 20), (90, 22), (88, 22), (85, 19), (80, 14), (77, 8), (75, 13),
     (72, 20), (68, 23), (65, 25), (62, 25), (58, 26), (55, 26), (52, 26),
     (50, 29), (48, 30), (44, 29), (42, 25), (40, 20), (38, 18), (36, 15),
     (34, 20), (32, 28), (30, 36), (28, 44), (27, 52), (30, 60)],
    [(114, -22), (122, -14), (130, -12), (136, -12), (142, -11),
     (142, -18), (146, -19), (150, -22), (153, -27), (150, -37),
     (146, -39), (140, -38), (135, -35), (130, -32), (124, -33),
     (118, -35), (114, -30), (113, -22)],
]

# Map dots: (lon, lat) of the day's places.
MAP_DOTS_LATLON = [
    (48, 29), (34, 31), (30, 50), (0, 51), (2, 49), (139, 35),
    (77, 28), (121, 14), (3, 6), (37, -1), (15, -4), (-4, 40),
]


def _project(lon, lat):
    """Project (lon, lat) to panel coords in a 466x52 box."""
    px = (lon + 170) * 466 / 360
    py = (72 - lat) * 52 / 120
    return (min(max(px, 0), 466), min(max(py, 0), 52))


def draw_map_panel(draw, x0, y0, x1, y1):
    """Schematic world map with red dots on the day's places."""
    draw.rectangle([x0, y0, x1, y1], fill=SAND, outline=SAND_EDGE, width=1)
    draw.text((x0 + 8, y0 + 5), "WHERE THE DAY HAPPENED \u2014 SCHEMATIC MAP",
              font=_font(F_HEAD, 11), fill=INK)
    mx, my = x0 + 4, y0 + 20
    for poly in MAP_LAND_LATLON:
        pts = [(mx + px, my + py) for px, py in
               (_project(lon, lat) for lon, lat in poly)]
        draw.polygon(pts, fill=CREAM, outline=INK_SOFT)
    for lon, lat in MAP_DOTS_LATLON:
        dx, dy = _project(lon, lat)
        draw.ellipse([mx + dx - 3, my + dy - 3, mx + dx + 3, my + dy + 3],
                     fill=RED, outline=INK, width=1)
    leg_f = _font(F_BODY, 8)
    leg_lines = wrap_text(draw, MAP_LEGEND, leg_f, x1 - x0 - 16)
    ly = y1 - 10 * len(leg_lines) - 4
    for line in leg_lines:
        draw.text((x0 + 8, ly), line, font=leg_f, fill=INK_SOFT)
        ly += 10


def draw_timeline_panel(draw, x0, y0, x1, y1):
    """When the day's news broke — IST times on Friday 27 Nov."""
    draw.rectangle([x0, y0, x1, y1], fill=SAND, outline=SAND_EDGE, width=1)
    draw.text((x0 + 8, y0 + 5), "WHEN IT BROKE \u2014 FRIDAY 27 NOV (IST)",
              font=_font(F_HEAD, 11), fill=INK)
    axis_y = y0 + 48
    ax0, ax1 = x0 + 10, x1 - 10
    draw.line([(ax0, axis_y), (ax1, axis_y)], fill=INK, width=2)
    tick_f = _font(F_BODY, 8)
    for hour in range(1, 6):
        tx = ax0 + (hour - 1) * (ax1 - ax0) // 4
        draw.line([(tx, axis_y - 4), (tx, axis_y + 4)], fill=INK, width=1)
        label = "%02d:00" % hour
        draw.text((tx - 10, axis_y + 6), label, font=tick_f, fill=INK_SOFT)
    lab_f = _font(F_BODY, 9)
    for minutes, label, above in TIMELINE:
        mx = ax0 + minutes * (ax1 - ax0) // 240
        draw.ellipse([mx - 4, axis_y - 4, mx + 4, axis_y + 4], fill=RED,
                     outline=INK, width=1)
        lw = draw.textlength(label, font=lab_f)
        lx = min(max(mx - lw / 2, x0 + 6), x1 - 6 - lw)
        ly = axis_y - 18 if above else axis_y + 18
        draw.text((lx, ly), label, font=lab_f, fill=INK)


# ---------------------------------------------------------------- render
def render(out_path):
    story_total = 1 + len(MIDDLE) + len(LINES) + len(SPORT)
    if story_total != 46:
        raise AssertionError("expected 46 stories, got %d" % story_total)
    if len(LINES) != 33:
        raise AssertionError("expected 33 line items, got %d" % len(LINES))
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # --- top red bar -----------------------------------------------------
    draw.rectangle([0, 0, W, 6], fill=RED)

    # --- masthead: sun disc cut by a hard diagonal shadow ----------------
    sun_cx, sun_cy, sun_r = 912, 66, 46
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r,
                  sun_cx + sun_r, sun_cy + sun_r], fill=RED)
    draw.polygon([(850, 0), (904, 0), (994, 132), (940, 132)], fill=INK)

    draw.text((MARGIN, 14), "THE WORLD IN ONE PAGE",
              font=_font(F_HEAD, 14), fill=RED)
    draw.text((MARGIN, 30), "FRIDAY, IN FULL",
              font=_font(F_TITLE, 48), fill=INK)
    dateline = ("FRIDAY 27 NOVEMBER 2026  \u00b7  %d STORIES  \u00b7  "
                "THE DAY'S WORLD NEWS" % story_total)
    draw.text((MARGIN, 88), dateline, font=_font(F_HEAD, 16), fill=INK_SOFT)
    draw_rule(draw, MARGIN, W - MARGIN, 106, width=2)

    # --- editorial angle -------------------------------------------------
    angle_y = 114
    draw.text((MARGIN, angle_y), ANGLE_BIG, font=_font(F_TITLE, 24), fill=RED)
    sub_w = draw.textlength(ANGLE_SUB, font=_font(F_BODY, 13))
    draw.text((MARGIN, angle_y + 28), ANGLE_SUB, font=_font(F_BODY, 13),
              fill=INK)
    if sub_w > W - 2 * MARGIN:
        raise AssertionError("angle subline too wide: %d" % sub_w)
    draw_rule(draw, MARGIN, W - MARGIN, angle_y + 46, width=1, colour=SAND_EDGE)

    # --- lead ------------------------------------------------------------
    lead_y = 168
    lead_w = 600
    draw.text((MARGIN, lead_y), LEAD[0], font=_font(F_HEAD, 13), fill=RED)
    y = lead_y + 18
    head_lines = wrap_text(draw, LEAD[1], _font(F_TITLE, 28), lead_w)
    if len(head_lines) > 2:
        raise AssertionError("lead headline overflows: %d lines" % len(head_lines))
    for line in head_lines:
        draw.text((MARGIN, y), line, font=_font(F_TITLE, 28), fill=INK)
        y += 32
    y += 2
    deck_lines = wrap_text(draw, LEAD[2], _font(F_BODY, 12), lead_w)
    if len(deck_lines) > 4:
        raise AssertionError("lead deck overflows: %d lines" % len(deck_lines))
    for line in deck_lines:
        draw.text((MARGIN, y), line, font=_font(F_BODY, 12), fill=INK)
        y += 15
    lead_bottom = y
    if lead_bottom > 306:
        raise AssertionError("lead block too tall: bottom %d" % lead_bottom)

    # drawn scene panel: right of the lead text
    sx0, sx1 = 660, W - MARGIN
    sy0, sy1 = lead_y, 290
    draw_refinery_scene(draw, sx0, sy0, sx1, sy1)

    # --- numbers strip: horizontal sand band ------------------------------
    band_y = 312
    draw.rectangle([MARGIN, band_y, W - MARGIN, band_y + 36], fill=SAND,
                   outline=SAND_EDGE, width=1)
    cell_w = (W - 2 * MARGIN) // 4
    for i, (big, caption) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        if i > 0:
            draw.line([(cx, band_y + 6), (cx, band_y + 30)], fill=SAND_EDGE,
                      width=1)
        draw.text((cx + 12, band_y + 4), big, font=_font(F_TITLE, 22), fill=INK)
        cap_lines = wrap_text(draw, caption, _font(F_BODY, 10),
                              cell_w - 96)
        if len(cap_lines) > 2:
            raise AssertionError("number caption overflows: %r" % caption)
        cy = band_y + 8
        for cline in cap_lines:
            draw.text((cx + 82, cy), cline, font=_font(F_BODY, 10),
                      fill=INK_SOFT)
            cy += 12

    # --- map + timeline band ----------------------------------------------
    draw_map_panel(draw, MARGIN, 356, 500, 442)
    draw_timeline_panel(draw, 514, 356, W - MARGIN, 442)

    # --- middle stories: three columns, three each -----------------------
    y = section_head(draw, 448, "THE DAY'S BIG STORIES")
    if len(MIDDLE) != 9:
        raise AssertionError("expected 9 middle stories, got %d" % len(MIDDLE))
    col_bottoms = []
    for ci in range(3):
        cy = y
        for si in range(3):
            icon, kicker, headline, deck = MIDDLE[ci * 3 + si]
            cy = story_block(draw, COL_X[ci], cy, COL_W, icon, kicker,
                             headline, deck)
            cy += 3
        col_bottoms.append(cy)
    mid_bottom = max(col_bottoms)
    if mid_bottom > 690:
        raise AssertionError("middle section too tall: bottom %d" % mid_bottom)

    # --- one-line grid: three columns, eleven rows -----------------------
    y = section_head(draw, mid_bottom + 4, "THE DAY IN LINES")
    line_f = _font(F_BODY, 10)
    tag_f = _font(F_HEAD, 10)
    row_h = 21
    for ri in range(11):
        for ci in range(3):
            tag, line = LINES[ri * 3 + ci]
            x = COL_X[ci]
            draw.rectangle([x, y + 3, x + 7, y + 10], fill=RED)
            tag_w = draw.textlength(tag + "  ", font=tag_f)
            draw.text((x + 12, y), tag, font=tag_f, fill=RED_DARK)
            wrapped = wrap_text(draw, line, line_f, COL_W - 12 - tag_w)
            if len(wrapped) > 2:
                raise AssertionError("line item overflows: %r -> %d lines"
                                     % (line, len(wrapped)))
            ly = y
            for wline in wrapped:
                draw.text((x + 12 + tag_w, ly), wline, font=line_f, fill=INK)
                ly += 11
        y += row_h
    lines_bottom = y
    if lines_bottom > 959:
        raise AssertionError("lines section too tall: bottom %d" % lines_bottom)

    # --- sport strip: charcoal band --------------------------------------
    band_y = lines_bottom + 4
    draw.rectangle([MARGIN, band_y, W - MARGIN, band_y + 28], fill=INK)
    sport_f = _font(F_MED, 11)
    for ci, item in enumerate(SPORT):
        wrapped = wrap_text(draw, item, sport_f, COL_W - 8)
        if len(wrapped) > 2:
            raise AssertionError("sport item overflows: %r" % item)
        sy = band_y + 3
        for wline in wrapped:
            draw.text((COL_X[ci], sy), wline, font=sport_f, fill=CREAM)
            sy += 12

    # --- footer ----------------------------------------------------------
    foot_f = _font(F_BODY, 10)
    foot_lines = wrap_text(draw, FOOTER, foot_f, W - 2 * MARGIN)
    if len(foot_lines) > 1:
        raise AssertionError("footer too long: %d lines" % len(foot_lines))
    fy = band_y + 32
    fw = draw.textlength(foot_lines[0], font=foot_f)
    draw.text(((W - fw) / 2, fy), foot_lines[0], font=foot_f, fill=INK_SOFT)
    page_bottom = fy + 12
    if page_bottom > H - 4:
        raise AssertionError("page bottom out of bounds: %d" % page_bottom)

    img.save(out_path, "PNG")
    size = os.path.getsize(out_path)
    digest = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    print("rendered %s" % out_path)
    print("stories: lead 1 + middle %d + lines %d + sport %d = %d"
          % (len(MIDDLE), len(LINES), len(SPORT), story_total))
    print("sections: lead bottom %d, middle bottom %d, lines bottom %d, "
          "sport band %d-%d, page bottom %d"
          % (lead_bottom, mid_bottom, lines_bottom, band_y, band_y + 28,
             page_bottom))
    print("size: %d bytes (limit 1048576), sha256: %s" % (size, digest))
    if size > 1048576:
        raise AssertionError("entry.png exceeds 1 MiB")
    return story_total, size, digest


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render(target)
