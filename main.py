"""A secret midnight pickle game. Python standard library only."""
import math
import os
import struct
import zlib

W = H = 1024
INK = (12, 25, 35)
CREAM = (255, 237, 185)
GREEN = (115, 170, 62)
pixels = bytearray(bytes((12, 24, 44)) * (W * H))


def span(y, x0, x1, color, alpha=1):
    y = int(y)
    if not 0 <= y < H:
        return
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    if x0 > x1:
        return
    start = (y * W + x0) * 3
    if alpha >= 1:
        pixels[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)
    else:
        for i in range(start, start + (x1 - x0 + 1) * 3, 3):
            for c in range(3):
                pixels[i + c] = int(pixels[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x, y, w, h, color):
    for yy in range(max(0, int(y)), min(H, int(y + h))):
        span(yy, x, x + w - 1, color)


def ellipse(x, y, rx, ry, color, alpha=1):
    for yy in range(max(0, math.ceil(y - ry)), min(H, math.floor(y + ry) + 1)):
        half = rx * math.sqrt(max(0, 1 - ((yy - y) / ry) ** 2))
        span(yy, math.ceil(x - half), math.floor(x + half), color, alpha)


def circle(x, y, r, color):
    ellipse(x, y, r, r, color)


def poly(points, color):
    for y in range(max(0, math.ceil(min(p[1] for p in points))),
                   min(H, math.ceil(max(p[1] for p in points)))):
        cuts = []
        for a, b in zip(points, points[1:] + points[:1]):
            if min(a[1], b[1]) <= y + .5 < max(a[1], b[1]):
                cuts.append(a[0] + (y + .5 - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
        cuts.sort()
        for a, b in zip(cuts[::2], cuts[1::2]):
            span(y, math.ceil(a), math.floor(b), color)


def line(a, b, width, color):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(1, int(math.hypot(dx, dy) / max(1, width / 3)))
    for i in range(n + 1):
        circle(a[0] + dx * i / n, a[1] + dy * i / n, width / 2, color)


def path(points, width, color):
    for a, b in zip(points, points[1:]):
        line(a, b, width, color)


def rounded(x, y, w, h, r, color):
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    for xx in (x + r, x + w - r - 1):
        for yy in (y + r, y + h - r - 1):
            circle(xx, yy, r, color)


def outlined(points, color, width=7):
    poly(points, color)
    path(points + points[:1], width, INK)


def heart(x, y, s, color):
    circle(x - s * .28, y - s * .15, s * .36, color)
    circle(x + s * .28, y - s * .15, s * .36, color)
    poly([(x - s * .62, y), (x + s * .62, y), (x, y + s * .75)], color)


def card(x, y, angle, suit=0, scale=1):
    def tr(a, b):
        a, b = a * scale, b * scale
        return (x + a * math.cos(angle) - b * math.sin(angle),
                y + a * math.sin(angle) + b * math.cos(angle))
    outlined([tr(-23, -34), tr(23, -34), tr(23, 34), tr(-23, 34)], (255, 245, 209), 6)
    cx, cy = tr(0, 0)
    if suit:
        poly([tr(0, -17), tr(14, 0), tr(0, 17), tr(-14, 0)], (188, 55, 43))
    else:
        heart(cx, cy - 3, 18 * scale, (188, 55, 43))


def coin(x, y, carrot=False):
    dark, light = ((154, 69, 30), (239, 149, 58)) if carrot else ((42, 81, 35), (159, 193, 78))
    ellipse(x, y + 6, 25, 12, INK)
    ellipse(x, y + 2, 23, 10, dark)
    ellipse(x, y - 3, 23, 10, light)
    if carrot:
        ellipse(x, y - 3, 9, 5, (207, 103, 36))
    else:
        for dx in (-10, 0, 10):
            ellipse(x + dx, y - 3, 3, 4, CREAM)


def stool(x, y):
    for dx in (-23, 23):
        line((x + dx, y), (x + dx * 1.3, y + 45), 10, (75, 65, 63))
    ellipse(x, y + 7, 43, 17, (126, 44, 68))
    ellipse(x, y, 43, 16, (210, 83, 103))
    ellipse(x, y - 2, 33, 11, (246, 210, 177))


def pickle_body(x, y, tilt=0):
    # The coordinate is the center of a tall, bumpy cucumber.
    ellipse(x, y + 21, 55, 93, INK)
    ellipse(x, y + 17, 48, 86, GREEN)
    ellipse(x - 12, y + 9, 24, 70, (144, 189, 77))
    for dx, dy, r in [(-34, -26, 7), (30, -35, 7), (-38, 31, 6),
                       (30, 48, 7), (-17, -55, 5), (9, 68, 5)]:
        circle(x + dx, y + dy, r, (72, 119, 49))
        circle(x + dx - 1, y + dy - 2, max(2, r - 3), (177, 204, 91))
    for dx in (-17, 17):
        ellipse(x + dx, y - 13, 13, 17, INK)
        ellipse(x + dx, y - 15, 9, 12, (255, 244, 197))
        circle(x + dx + tilt, y - 12, 5, INK)
    path([(x - 12, y + 18), (x, y + 23), (x + 13, y + 15)], 5, INK)


def hand(a, b, c):
    path([a, b, c], 17, INK)
    path([a, b, c], 10, GREEN)
    circle(*c, 10, (157, 190, 77))


def scene():
    # Deep-blue fridge cavity, with broad amber light descending from the bulb.
    rounded(43, 30, 936, 965, 50, (24, 43, 64))
    rounded(74, 51, 866, 912, 38, (19, 34, 52))
    for i in range(32, 0, -1):
        ellipse(526, 570, 90 + i * 9, 125 + i * 8, (239, 170, 76), .023)
    for i in range(14, 0, -1):
        ellipse(526, 154, 35 + i * 8, 30 + i * 9, (255, 197, 98), .018)
    poly([(74, 120), (112, 155), (112, 918), (74, 959)], (31, 51, 70))
    poly([(940, 91), (907, 155), (907, 920), (940, 959)], (8, 20, 36))
    # Simple top shelf and sleeping eggs, deliberately kept subdued.
    rect(112, 315, 796, 15, (9, 21, 34))
    rect(112, 313, 796, 4, (80, 91, 88))
    outlined([(170, 275), (435, 275), (420, 312), (184, 312)], (64, 77, 73), 5)
    for x in (215, 301, 387):
        ellipse(x, 263, 32, 43, (145, 148, 121))
        path([(x - 19, 263), (x - 13, 267), (x - 6, 264)], 4, (40, 53, 54))
        path([(x + 5, 264), (x + 12, 267), (x + 19, 263)], 4, (40, 53, 54))
    path([(179, 289), (205, 300), (245, 290), (290, 302), (335, 290), (380, 301), (425, 288)], 8, (90, 97, 82))
    # Bulb and warm light pool.
    ellipse(526, 117, 89, 37, (11, 24, 37))
    rounded(499, 88, 55, 35, 8, (91, 79, 54))
    ellipse(526, 135, 35, 31, (255, 207, 110))
    ellipse(526, 137, 24, 21, (255, 244, 188))
    rect(110, 823, 800, 27, (10, 23, 37))
    rect(110, 822, 800, 6, (125, 130, 104))
    ellipse(528, 786, 334, 35, (7, 19, 29))
    # A shy leftover container peeking toward the warm door crack.
    rounded(833, 614, 70, 129, 13, (47, 65, 71))
    rounded(823, 608, 86, 19, 7, (75, 93, 92))
    ellipse(883, 651, 13, 20, (216, 210, 167))
    ellipse(889, 651, 5, 11, INK)
    line((875, 622), (895, 629), 5, INK)
    rect(938, 167, 5, 675, (145, 105, 64))
    rect(943, 160, 5, 690, (255, 211, 134))
    # Small cake with a conspicuous triangular missing slice and doily halo.
    ellipse(800, 493, 94, 22, (8, 22, 33))
    ellipse(800, 477, 87, 26, (155, 161, 138))
    rounded(727, 409, 150, 67, 15, (144, 86, 67))
    rect(732, 440, 139, 9, (217, 171, 123))
    ellipse(802, 412, 76, 27, (220, 189, 156))
    outlined([(801, 411), (865, 427), (813, 446), (801, 474)], (35, 44, 48), 4)
    for x in (758, 787):
        ellipse(x, 425, 11, 14, (245, 231, 190))
        circle(x + 2, 419, 5, INK)
    for i in range(16):
        a = i * math.tau / 16
        ellipse(798 + 49 * math.cos(a), 359 + 10 * math.sin(a), 7, 5, (182, 177, 140))
    ellipse(798, 359, 46, 9, (198, 191, 154))
    ellipse(798, 359, 37, 5, (41, 51, 53))
    # Milk carton bouncer, blank red panel, crossed arms and toothpick spear.
    outlined([(144, 431), (175, 386), (238, 386), (266, 429),
              (266, 718), (144, 718)], (228, 218, 181), 8)
    outlined([(144, 431), (175, 386), (175, 431)], (163, 174, 157), 5)
    rect(178, 380, 60, 12, (186, 67, 53))
    poly([(241, 433), (266, 429), (266, 718), (241, 707)], (157, 169, 157))
    rect(153, 579, 86, 115, (183, 65, 51))
    line((154, 472), (247, 472), 8, INK)
    for x in (160, 206):
        rounded(x, 460, 37, 26, 7, INK)
        line((x + 6, 465), (x + 15, 465), 3, (98, 122, 129))
    path([(165, 548), (227, 574), (250, 540)], 20, INK)
    path([(246, 547), (191, 574), (153, 544)], 20, INK)
    path([(165, 548), (227, 574), (250, 540)], 11, (226, 215, 176))
    path([(246, 547), (191, 574), (153, 544)], 11, (243, 229, 187))
    line((278, 726), (283, 480), 7, (166, 119, 66))
    poly([(278, 493), (283, 454), (287, 493)], (237, 204, 131))
    # Back players and their radish stools.
    for x, y in ((420, 502), (635, 494)):
        stool(x, y + 108)
        pickle_body(x, y)
    # Plate is the round poker table: ellipse perspective, big bright rim.
    for x in (411, 652):
        line((x, 700), (x - 8, 794), 18, (58, 63, 52))
    ellipse(532, 684, 239, 103, INK)
    ellipse(532, 673, 239, 103, (186, 174, 131))
    ellipse(532, 664, 239, 103, (247, 224, 164))
    ellipse(532, 659, 214, 82, (64, 104, 76))
    ellipse(532, 658, 200, 71, (72, 118, 82))
    # Back-left keeps two cards close; back-right is slamming one of two.
    card(413, 568, -.27, 0)
    card(447, 568, .20, 1)
    hand((378, 537), (374, 579), (402, 585))
    hand((458, 539), (472, 581), (460, 589))
    card(646, 558, .20, 0)
    hand((675, 523), (691, 550), (665, 581))
    card(604, 619, -.45, 1)
    hand((598, 520), (568, 567), (592, 606))
    # Angular impact flashes are marks, never letters or numerals.
    for a, b in [((570, 616), (546, 596)), ((579, 634), (552, 646)), ((609, 592), (613, 567))]:
        line(a, b, 9, (255, 218, 129))
    # Cucumber and carrot currency, visibly stacked.
    for x, y, carrot, count in [(499, 650, False, 4), (545, 678, True, 4),
                                (574, 647, True, 2), (478, 686, False, 1)]:
        for j in range(count):
            coin(x, y - j * 9, carrot)
    card(459, 711, -.22, 0, .7)
    # Two foreground players frame the pot without hiding it.
    for x, y, tilt in ((329, 671, 4), (744, 683, -4)):
        stool(x, y + 107)
        pickle_body(x, y, tilt)
    card(369, 714, -.26, 1)
    card(402, 711, .22, 0)
    hand((355, 681), (374, 742), (391, 740))
    hand((295, 699), (303, 751), (354, 740))
    card(675, 722, -.22, 0)
    card(708, 725, .28, 1)
    hand((710, 693), (681, 757), (670, 748))
    hand((776, 711), (770, 764), (724, 748))
    # Restrained shelf reflections and dark foreground frame.
    rect(112, 850, 797, 7, (19, 38, 53))
    rounded(163, 897, 692, 47, 17, (14, 30, 47))
    line((195, 909), (823, 909), 3, (34, 53, 64))


def save_png(filename):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    raw = b''.join(b'\x00' + pixels[y * W * 3:(y + 1) * W * 3] for y in range(H))
    data = b'\x89PNG\r\n\x1a\n'
    data += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    data += chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
    with open(filename, 'wb') as f:
        f.write(data)
    print(f'{filename}: {W}x{H}, {len(data)} bytes')


if __name__ == '__main__':
    scene()
    save_png(os.environ.get('OUTPUT_PATH', '/output/entry.png'))
