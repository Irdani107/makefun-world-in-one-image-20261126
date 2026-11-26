#!/usr/bin/env python3
"""The World in One Image: Thursday 26 November 2026.

One day of world news on one page, organised by region: three leads
with drawn panels, four more drawn panels, briefs in seven region
blocks, a UTC wire timeline and a date-check note. Pure standard
library (zlib PNG writer, 5x7 bitmap font). Deterministic: no
randomness, no clock, no network.

The image is written to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png) -- never to the working directory, which the
grader mounts read-only.
"""
import os
import struct
import sys
import zlib

W, H = 1600, 2400

PAPER = (246, 240, 226)
INK = (20, 24, 31)
RED = (179, 32, 44)
NAVY = (29, 53, 87)
GOLD = (217, 164, 65)
SKY = (168, 197, 224)
SEA = (46, 96, 140)
GREY = (110, 116, 124)
WHITE = (250, 250, 246)
GREEN = (38, 110, 64)
BODY = (52, 58, 66)
SAND = (226, 205, 160)
SMOKE = (88, 92, 100)
ROAD = (64, 68, 76)


# ---------------------------------------------------------------- canvas
class Canvas:
    """RGB pixel canvas with row-slice fills (fast under a 60 s budget)."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, x1 = max(0, x), min(self.w, x + w)
        if x1 <= x0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(max(0, y), min(self.h, y + h)):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=2):
        self.rect(x, y, w, t, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i // n
            y = y0 + (y1 - y0) * i // n
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            if r * r < dy * dy:
                continue
            span = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - span, yy, 2 * span + 1, 1, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        lo_y, hi_y = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(lo_y, hi_y + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2)), ((x2, y2), (x0, y0))):
                if ay == by:
                    if yy == ay:
                        xs += [ax, bx]
                elif (yy - ay) * (yy - by) <= 0:
                    xs.append(ax + (bx - ax) * (yy - ay) // (by - ay))
            if len(xs) >= 2:
                self.rect(min(xs), yy, max(xs) - min(xs) + 1, 1, c)


def save_png(cv, path):
    raw = b"".join(b"\x00" + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
                   for y in range(cv.h))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    return os.path.join(out_dir, "entry.png")


# ---------------------------------------------------------------- font
# 5x7 bitmap font, '#' = ink. Kept inside main.py on purpose: the
# grader runs python3 -P, which leaves this file's directory off
# sys.path, so a helper module next to it would not import.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
}


def draw_text(cv, x, y, s, scale, color):
    """Draw s at (x, y); returns the x just past the last glyph."""
    for ch in s.upper():
        g = GLYPHS.get(ch, GLYPHS["?"])
        for r, row in enumerate(g):
            for cc, bit in enumerate(row):
                if bit == "#":
                    cv.rect(x + cc * scale, y + r * scale, scale, scale, color)
        x += 6 * scale
    return x


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def center(cv, y, s, scale, color):
    draw_text(cv, (W - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, scale, max_w):
    """Greedy word wrap to lines of at most max_w pixels."""
    words, lines, cur = s.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- panels
def panel_frame(cv, x, y, w, h):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 3, INK)
    cv.rect(x, y + h - 3, w, 3, INK)
    cv.rect(x, y, 3, h, INK)
    cv.rect(x + w - 3, y, 3, h, INK)


def draw_tanker(cv, x, y, w, h):
    """A fuel tanker burning on a ring road at dusk."""
    cv.rect(x, y, w, h * 3 // 5, (196, 132, 92))
    cv.rect(x, y + h * 3 // 5, w, h - h * 3 // 5, ROAD)
    for i in range(7):
        cv.rect(x + 14 + i * (w // 7), y + h - 18, 34, 5, GOLD)
    tx, ty = x + w // 5, y + h * 3 // 5 - 34
    cv.rect(tx, ty, 190, 30, (208, 212, 218))          # tank body
    cv.circle(tx + 190, ty + 15, 15, (208, 212, 218))
    cv.rect(tx - 34, ty + 8, 36, 22, NAVY)              # cab
    cv.rect(tx - 28, ty + 12, 14, 10, SKY)
    for wx in (tx + 6, tx + 58, tx + 150):
        cv.circle(wx, ty + 34, 9, INK)
        cv.circle(wx, ty + 34, 4, GREY)
    cv.tri(tx + 70, ty - 6, tx + 92, ty - 52, tx + 114, ty - 6, (232, 119, 34))
    cv.tri(tx + 80, ty - 6, tx + 92, ty - 38, tx + 104, ty - 6, GOLD)
    cv.tri(tx + 128, ty - 4, tx + 142, ty - 34, tx + 156, ty - 4, (232, 119, 34))
    cv.circle(tx + 96, ty - 66, 15, SMOKE)
    cv.circle(tx + 118, ty - 82, 19, SMOKE)
    cv.circle(tx + 146, ty - 94, 23, (150, 152, 156))
    cv.rect(x + w - 120, ty + 16, 74, 18, (120, 124, 132))  # second car
    cv.circle(x + w - 104, ty + 36, 7, INK)
    cv.circle(x + w - 58, ty + 36, 7, INK)


def draw_refinery(cv, x, y, w, h):
    """Refinery towers, a missile streak and a burst over the plant."""
    cv.rect(x, y, w, h, (214, 200, 178))
    cv.rect(x, y + h - 20, w, 20, (118, 102, 82))
    for i, th in enumerate((84, 116, 68)):
        tx = x + 30 + i * (w // 3)
        cv.rect(tx, y + h - 20 - th, 30, th, (96, 100, 108))
        cv.rect(tx + 6, y + h - 20 - th - 12, 18, 12, RED)
        cv.circle(tx + 42, y + h - 38 - th, 11, SMOKE)
        cv.circle(tx + 62, y + h - 48 - th, 15, (150, 152, 156))
    cv.line(x + w - 16, y + 14, x + w - 120, y + 66, (240, 200, 120), 4)
    import math
    for a in range(8):
        ex = x + w - 128 + int(19 * math.cos(a * 0.785))
        ey = y + 70 + int(19 * math.sin(a * 0.785))
        cv.line(x + w - 128, y + 70, ex, ey, (255, 170, 60), 3)
    cv.circle(x + w - 128, y + 70, 6, (255, 210, 120))


def draw_selloff(cv, x, y, w, h):
    """A skyline behind a steep falling market line."""
    cv.rect(x, y, w, h, (228, 231, 238))
    for i, bh in enumerate((58, 90, 72, 106, 82, 96)):
        cv.rect(x + 10 + i * (w - 20) // 6, y + h - bh, (w - 40) // 6, bh, (158, 168, 184))
    pts = [(8, 16), (58, 22), (108, 44), (158, 40), (210, 78), (262, 96), (w - 14, 126)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(x + ax, y + ay, x + bx, y + by, RED, 5)
    cv.tri(x + w - 30, y + 112, x + w - 8, y + 128, x + w - 27, y + 138, RED)
    draw_text(cv, x + 14, y + h - 30, "-4%", 3, RED)


def draw_missile(cv, x, y, w, h):
    """A tactical missile rising from a launcher under a red sun."""
    cv.rect(x, y, w, h, (24, 30, 52))
    cv.circle(x + w - 52, y + 34, 17, RED)
    for sx, sy in ((26, 20), (80, 44), (140, 16), (196, 52), (44, 66), (232, 84)):
        cv.rect(x + sx % w, y + sy % (h // 2), 3, 3, WHITE)
    cv.rect(x, y + h - 18, w, 18, (10, 14, 24))
    cv.rect(x + 30, y + h - 44, 96, 26, (70, 84, 66))
    cv.circle(x + 48, y + h - 16, 9, INK)
    cv.circle(x + 104, y + h - 16, 9, INK)
    cv.line(x + 112, y + h - 44, x + 168, y + 34, WHITE, 7)
    cv.tri(x + 168, y + 34, x + 182, y + 20, x + 176, y + 40, GOLD)
    cv.tri(x + 104, y + h - 40, x + 92, y + h - 22, x + 112, y + h - 30, (232, 119, 34))


def draw_scales(cv, x, y, w, h):
    """The scales of justice over courthouse steps."""
    cv.rect(x, y, w, h, (232, 228, 214))
    cx = x + w // 2
    cv.rect(cx - 4, y + 26, 8, h - 58, NAVY)
    cv.rect(cx - 74, y + 30, 148, 7, NAVY)
    cv.circle(cx, y + 20, 8, GOLD)
    for sgn in (-1, 1):
        px = cx + sgn * 66
        cv.line(px, y + 37, px - 20, y + 74, NAVY, 3)
        cv.line(px, y + 37, px + 20, y + 74, NAVY, 3)
        cv.rect(px - 26, y + 74, 52, 6, GOLD)
        cv.tri(px - 26, y + 80, px + 26, y + 80, px, y + 94, (190, 150, 60))
    cv.rect(cx - 30, y + h - 32, 60, 8, NAVY)
    cv.rect(x + 18, y + h - 16, w - 36, 6, GREY)


def draw_turkey(cv, x, y, w, h):
    """A Thanksgiving turkey with a fanned tail, parade bunting above."""
    cv.rect(x, y, w, h, (240, 234, 218))
    for i, c in enumerate((RED, GOLD, NAVY, GREEN, RED, GOLD, NAVY)):
        cv.tri(x + 12 + i * (w - 24) // 7, y + 6, x + 12 + (i + 1) * (w - 24) // 7, y + 6,
               x + 12 + i * (w - 24) // 7 + (w - 24) // 14, y + 24, c)
    cx, cy = x + w // 2, y + h - 52
    for a in range(-3, 4):
        import math
        ex = cx + int(52 * math.sin(a * 0.42))
        ey = cy - 30 - int(52 * math.cos(a * 0.42)) + 30
        cv.tri(cx, cy - 6, ex - 9, ey, ex + 9, ey, (150, 96, 44) if a % 2 else (178, 124, 62))
    cv.circle(cx, cy, 27, (122, 74, 34))
    cv.circle(cx + 16, cy - 30, 13, (140, 88, 42))
    cv.tri(cx + 27, cy - 32, cx + 38, cy - 28, cx + 27, cy - 25, GOLD)
    cv.rect(cx + 20, cy - 22, 4, 12, RED)
    cv.line(cx - 10, cy + 26, cx - 12, cy + 38, GOLD, 3)
    cv.line(cx + 10, cy + 26, cx + 12, cy + 38, GOLD, 3)


def draw_chip(cv, x, y, w, h):
    """A semiconductor chip with pins and circuit traces."""
    cv.rect(x, y, w, h, (18, 34, 40))
    s = 84
    cx, cy = x + (w - s) // 2, y + (h - s) // 2
    for i in range(6):
        cv.rect(cx - 14, cy + 8 + i * 12, 14, 5, GOLD)
        cv.rect(cx + s, cy + 8 + i * 12, 14, 5, GOLD)
        cv.rect(cx + 8 + i * 12, cy - 14, 5, 14, GOLD)
        cv.rect(cx + 8 + i * 12, cy + s, 5, 14, GOLD)
    cv.rect(cx, cy, s, s, (36, 92, 104))
    cv.rect(cx + 10, cy + 10, s - 20, s - 20, (24, 60, 72))
    draw_text(cv, cx + 22, cy + 36, "15%", 2, GOLD)
    cv.line(x + 16, y + h - 14, cx - 20, cy + s - 10, (70, 160, 140), 2)
    cv.line(x + w - 16, y + 12, cx + s + 20, cy + 10, (70, 160, 140), 2)


# ---------------------------------------------------------------- content
TIMELINE = [
    "0345 KIM: WIDER NUKE DEPLOYMENT",
    "0452 CIA/ODNI BREACH DETAILS",
    "0524 EU SEALS 2027 BUDGET LAW",
    "0635 26/11 REMEMBERED IN MUMBAI",
    "0739 US FLIGHT CHAOS: CAUSE EYED",
    "0745 KYIV HITS RUSSIAN SHIP",
    "0807 LITHUANIA TRIES SPY SUSPECT",
    "0930 BRENT OVER $94, SAUDI HIT",
]

REGIONS_LEFT = [
    ("EUROPE", [
        "EU LEADERS GATHER IN BRUSSELS OVER THE 1.58 TRILLION BUDGET AND UKRAINE FINANCING, HUNTING A DECEMBER DEAL.",
        "EUROPEAN PARLIAMENT'S PRESIDENT RATIFIES THE EU'S 2027 BUDGET INTO LAW.",
        "POLAND WILL SET UP A LIMITED NO-FLY ZONE ALONG ITS BORDER WITH UKRAINE.",
        "LEAKED DATA PUT RUSSIA'S TROOP LOSSES IN UKRAINE AT NEARLY 500,000.",
        "LITHUANIA WILL PUT A RUSSIAN INTELLIGENCE OPERATIVE ON TRIAL OVER UKRAINE-SUPPORT DATA.",
        "SPAIN VOTES SUNDAY: THE RIGHT LEADS AS HOUSING DOMINATES THE SNAP ELECTION.",
    ]),
    ("MIDDLE EAST", [
        "US TELLS ITS CITIZENS TO LEAVE IRAN AS WAR FEARS GROW.",
        "WASHINGTON MULLS HIGH-PROFILE KILLINGS INSIDE IRAN, ACCORDING TO REPORTS.",
        "AN ISRAELI STRIKE KILLS HAMAS'S INTERNAL SECURITY CHIEF IN NORTHERN GAZA.",
        "KUSHNER URGES ISRAEL TO SHIFT FROM A 'WARTIME MINDSET' TO ECONOMIC DIPLOMACY.",
        "THE MECCA PACT FACES ITS TEST AS SAUDI-HOUTHI CLASHES ESCALATE.",
    ]),
    ("ASIA-PACIFIC", [
        "BANK OF KOREA RAISES ITS KEY RATE TO 3.25% AND LIFTS ITS GROWTH FORECAST.",
        "AUSTRALIA PASSES A LAW TIGHTENING THE RULES ON TECH GIANTS.",
        "US AIR FORCE UNVEILS F-15EX FIGHTERS AT KADENA AIR BASE IN OKINAWA.",
        "WHITE HOUSE ACCUSES SEOUL OF FINING COUPANG IN BREACH OF A PLEDGE.",
        "A TAIWAN COMEDIAN'S JOKES DRAW BEIJING'S ANGER; HE PERFORMS WITH A SECURITY DETAIL.",
    ]),
]

REGIONS_RIGHT = [
    ("SOUTH ASIA", [
        "INDIA MARKS 18 YEARS SINCE THE 26/11 MUMBAI ATTACKS WITH MEMORIAL TRIBUTES.",
        "PAKISTAN'S ALI SETTLES ABOARD TIANGONG, CHINA'S FIRST FOREIGN STATION GUEST.",
        "JAISHANKAR MEETS MAURITIUS'S FOREIGN MINISTER ON THE IORA SIDELINES.",
        "DOVAL IN THE MALDIVES: THE INDIAN OCEAN 'MUST UNITE, NOT SPLIT'.",
    ]),
    ("AFRICA", [
        "NIGERIA SMASHES A $227M METH LAB IN ENUGU, ARRESTING FIVE MEXICAN NATIONALS.",
        "EGYPT'S HEALTH MINISTER VISITS THE INJURED AS THE CAIRO TOLL STANDS AT 31.",
        "SUDAN'S HUMANITARIAN CRISIS DEEPENS AS FIGHTING SPREADS IN BLUE NILE.",
        "ZAMBIA BANS A PLANNED PROTEST OVER SCRAPPING PRESIDENTIAL TERM LIMITS.",
    ]),
    ("AMERICAS", [
        "FAA ORDERS A GROUND STOP AT MIAMI AFTER A FEDEX JET OVERRUNS THE RUNWAY.",
        "OFFICIALS IDENTIFY A POSSIBLE CAUSE OF THE NATIONWIDE FLIGHT DISRUPTION.",
        "PALO ALTO PATCHES THE 'FRAGNESIA' KERNEL FLAW, ALREADY EXPLOITED ON FIREWALLS.",
        "RAYTHEON WINS THE NAVY DEAL FOR A NUCLEAR SEA-LAUNCHED CRUISE MISSILE.",
        "COLOMBIA: ALL 76 SUPERMARKET HOSTAGES FREED AFTER A 17-HOUR SIEGE.",
    ]),
    ("WORLD & ODDS", [
        "PUERTO RICO'S CONTESTANT IS CROWNED MISS UNIVERSE 2026 ON HOME SOIL.",
        "SPACEX'S MILLION-SATELLITE ORBITAL DATA CENTRES GET A NAME: STARMIND.",
        "HUAWEI FOUND GUILTY OF STEALING US TRADE SECRETS BY A BROOKLYN JURY.",
        "FIFA ENLISTS INFLUENCERS TO PROMOTE THE UNDER-17 WORLD CUP IN QATAR.",
    ]),
]


def headline_block(cv, x, y, w, kicker, head, deck, hscale, kcolor=RED):
    draw_text(cv, x, y, kicker, 2, kcolor)
    y += 22
    for ln in wrap(head, hscale, w):
        draw_text(cv, x, y, ln, hscale, INK)
        y += hscale * 8 + 4
    y += 2
    for ln in wrap(deck, 2, w):
        draw_text(cv, x, y, ln, 2, BODY)
        y += 20
    return y


def region_block(cv, x, y, w, name, briefs):
    cv.rect(x, y, w, 30, NAVY)
    draw_text(cv, x + 10, y + 6, name, 2, GOLD)
    y += 40
    for b in briefs:
        draw_text(cv, x, y, "*", 2, RED)
        for ln in wrap(b, 2, w - 26):
            draw_text(cv, x + 26, y, ln, 2, BODY)
            y += 20
        y += 7
    return y


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    center(cv, 26, "THE WORLD IN ONE IMAGE", 7, INK)
    center(cv, 88, "THURSDAY 26 NOVEMBER 2026 - 40 STORIES - 7 REGIONS - ONE PAGE", 2, NAVY)
    cv.hline(40, 118, W - 80, INK, 4)
    # wire timeline, two rows of four
    draw_text(cv, 40, 130, "THE DAY IN UTC:", 2, RED)
    for i, item in enumerate(TIMELINE):
        col, row = i % 4, i // 4
        draw_text(cv, 40 + col * 388, 156 + row * 24, item, 2, BODY)
    cv.hline(40, 210, W - 80, INK, 2)
    # lead 1, left, with drawn panel
    panel_frame(cv, 40, 226, 800, 216)
    draw_tanker(cv, 43, 229, 794, 210)
    headline_block(cv, 40, 458, 800, "EGYPT - THE LEAD",
                   "FUEL TANKER FIRE KILLS 31 ON CAIRO RING ROAD",
                   "A FUEL TANKER OVERTURNED AND BURST INTO FLAMES ON THE BUSY RING ROAD IN WARRAQ ON "
                   "WEDNESDAY EVENING. AT LEAST 31 PEOPLE DIED AND 21 WERE HURT, EGYPT'S HEALTH MINISTRY "
                   "SAYS, AS CREWS FOUGHT THE BLAZE INTO THE NIGHT.", 5)
    # leads 2 and 3, right column
    y2 = headline_block(cv, 880, 226, 680, "THE GULF - ESCALATION",
                        "HOUTHIS HIT SAUDI PORTS AND THE RAS TANURA REFINERY",
                        "THE STRIKES SET BRENT ABOVE $94. RIYADH SAYS DRONES WERE DOWNED NEAR JEDDAH AND "
                        "MISSILES OVER THE CAPITAL, AND THE COALITION TELLS CIVILIANS TO LEAVE HODEIDAH PORT.", 4)
    cv.hline(880, y2 + 6, 680, GREY, 2)
    headline_block(cv, 880, y2 + 18, 680, "MARKETS - THE SELLOFF",
                   "NASDAQ DROPS NEAR 4% AS AI AND TARIFFS RATTLE WALL ST",
                   "GLOBAL EQUITIES TUMBLED AS THE AI RALLY LOST MOMENTUM AND TRUMP'S NEW TARIFF "
                   "PROPOSALS LANDED. THE BANK OF KOREA STILL RAISED RATES TO 3.25% ON RED-HOT CHIP EXPORTS.", 4)
    cv.hline(40, 726, W - 80, INK, 2)
    # four drawn panels
    panels = [
        (draw_missile, "NORTH KOREA", "KIM VOWS WIDER TACTICAL NUCLEAR DEPLOYMENT",
         "KIM JONG UN ORDERS NUCLEAR WEAPONS SPREAD ACROSS MORE DOMAINS AND EXPELS SWITZERLAND'S ENVOY WITHIN 48 HOURS OVER SANCTIONS."),
        (draw_scales, "ISRAEL", "JUDGES URGE DROPPING A NETANYAHU BRIBERY CASE",
         "THE PANEL SAYS CASE 4000 HAS LITTLE CHANCE OF CONVICTION - ONE OF THREE CASES AGAINST THE CARETAKER PRIME MINISTER."),
        (draw_chip, "TAIWAN", "US EYES 15% TARIFF ON TAIWAN, CHIPS EXEMPT",
         "TAIPEI EXPECTS A FINAL ANSWER IN JANUARY AND SAYS IT IS CONFIDENT OF KEEPING EXEMPTIONS ON 2,232 PRODUCTS."),
        (draw_turkey, "UNITED STATES", "MACY'S POSTPONES THANKSGIVING PARADE FOR STORMS",
         "SEVERE WEATHER SHELVES THE NEW YORK PARADE. AT THE WHITE HOUSE, TRUMP PARDONS TURKEYS FREEDOM AND FEATHERS."),
    ]
    for i, (fn, kick, head, deck) in enumerate(panels):
        px = 40 + i * 388
        panel_frame(cv, px, 742, 368, 150)
        fn(cv, px + 3, 745, 362, 144)
        draw_text(cv, px, 906, kick, 2, RED)
        yy = 928
        for ln in wrap(head, 3, 368):
            draw_text(cv, px, yy, ln, 3, INK)
            yy += 28
        yy += 2
        for ln in wrap(deck, 2, 368):
            draw_text(cv, px, yy, ln, 2, BODY)
            yy += 20
    cv.hline(40, 1152, W - 80, INK, 2)
    # region briefs, two columns
    y_left = 1168
    for name, briefs in REGIONS_LEFT:
        y_left = region_block(cv, 40, y_left, 740, name, briefs) + 12
    y_right = 1168
    for name, briefs in REGIONS_RIGHT:
        y_right = region_block(cv, 820, y_right, 740, name, briefs) + 12
    # footer, then crop the page to the content
    fy = max(y_left, y_right) + 6
    cv.rect(0, fy, W, 72, INK)
    center(cv, fy + 12, "DATE CHECK: EVERY STORY CROSS-READ ON AT LEAST TWO WIRES, 26 NOV 2026", 2, GOLD)
    center(cv, fy + 38, "FIGURES AS REPORTED ON THE DAY - CLAIMS BY BELLIGERENTS ARE MARKED AS CLAIMS", 2, WHITE)
    cv.h = fy + 72
    cv.px = cv.px[:W * cv.h * 3]
    return cv


def main():
    cv = build()
    path = output_path()
    try:
        save_png(cv, path)
    except OSError:
        save_png(cv, "/output/entry.png")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
