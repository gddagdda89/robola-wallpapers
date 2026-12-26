import argparse
from profiles import selected, filename, PROFILES
from pathlib import Path
from scipy.ndimage import gaussian_filter
import numpy as np, random, subprocess
from PIL import Image, PngImagePlugin

def p(d):
    return '<path d="' + d + '"/>'

def c(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}"/>'

def box(x, y, w, h, r):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'

def dot(x, y, r=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="white" stroke="none"/>'

def thin(d):
    return '<g stroke-width="1.65">' + p(d) + '</g>'

def star(x, y, r):
    return f'<g transform="translate({x} {y}) scale({r / 10})" stroke-width="{19 / r}">' + p('M0 -10Q1 -1 9 0Q1 1 0 10Q-1 1 -9 0Q-1 -1 0 -10Z') + '</g>'

def rot(a, g):
    return f'<g transform="rotate({a})">' + g + '</g>'
icons = [
    p('M-23 4Q-14 -5 -10 -21Q-8 -29 2 -28L21 -23Q25 -21 20 -20L8 -16Q11 -4 22 4Q2 14 -23 4Z M-23 4C-50 8 -28 22 3 21S47 6 22 4 M-16.7 -5Q-3 1 15.9 -5') + star(23, -9, 5) + thin('M-3 -18Q-5 -12 2 -11Q-8 -7 -3 -18Z M-25 13q6 3 12 3') + box(-4, 0, 8, 7, 1),
    box(-29, 5, 58, 18, 6) + p('M-24 5l-4 -23 M24 5l4 -23 M-17 -15Q0 -30 17 -15 M-10 -9Q0 -18 10 -9 M-4 -3Q0 -7 4 -3') + dot(0, 1, 1.4) + dot(-20, 14) + dot(-13, 14) + dot(-6, 14) + thin('M10 16l2 -5 M16 16l2 -5'),
    box(-29, -23, 58, 46, 6) + p('M-29 -11H29 M-12 -1l-8 7 8 7 M12 -1l8 7 -8 7 M4 -4l-8 20') + ''.join((dot(x, -17, 1.6) for x in [-21, -15, -9])),
    p('M-20 13 C-18 8 -12 5 -10 1 Q0 -12 10 1 C12 5 18 8 20 13 Q24 29 7 24 Q0 21 -7 24 Q-24 29 -20 13Z') + ''.join((rot(a, f'<ellipse cx="0" cy="{(-19 if abs(a) < 30 else -24)}" rx="5.6" ry="8"/>') for a in [-72, -24, 24, 72])) + thin('M-13 17q-1 -3 3 -5'),
    p('M-30 13C-28 -13 -23 -24 -12 -20Q0 -17 12 -20C23 -24 28 -13 30 13Q31 29 20 21L10 10H-10L-20 21Q-31 29 -30 13Z M-21 -5h12 M-15 -11V1') + ''.join((dot(x, y, 2.2) for x, y in [(15, -11), (15, 1), (9, -5), (21, -5)])) + thin('M-3 -11h6 M-25 14l2 -6 M25 14l-2 -6'),
    box(-30, -16, 60, 39, 6) + c(3, 3, 14) + thin('M-7 4a10 10 0 0 1 10 -11 M9 11l2 -2 M-30 -6h15 M21 -6h9') + p('M-12 -16l4 -8h20l4 8 M-24 -21h6') + dot(-21, 3, 2.6),
    p('M-25 -1C-25 -34 23 -37 25 -1Q25 9 15 4Q8 10 0 5Q-8 10 -15 4Q-25 9 -25 -1Z M-16 10c-7 9 6 8 -1 16 M-5 12c-4 6 4 10 -1 17 M6 12c-5 7 5 9 0 15 M16 10c-4 6 7 9 3 14') + dot(-10, -6) + dot(10, -6) + thin('M-4 -4q4 5 8 0 M-17 -12q2 -5 7 -6') + star(24, -22, 5),
    ''.join((box(-27, y, 54, 20, 5) + dot(-19, y + 10) + dot(-12, y + 10) + thin(''.join((f'M{x} {y + 13}l2 -6 ' for x in (5, 11, 17)))) for y in [-23, 3])) + p('M-19 -3v6 M19 -3v6 M-19 23v3 M19 23v3'),
    p('M-26 -6Q-30 -33 -21 -25L-10 -16Q0 -19 10 -16L21 -25Q30 -33 26 -6C39 32 -39 32 -26 -6Z M-7 9Q-4 13 0 8Q4 13 7 9') + dot(0, 5) + dot(-12, 1, 2.3) + dot(12, 1, 2.3) + thin('M-32 5l11 2 M-30 13l10 -2 M32 5l-11 2 M30 13l-10 -2 M-5 -17l1 7 M2 -17v5'),
    p('M0 -30L18 -7L13 14L0 30L-15 12L-18 -7Z M0 -30L-7 -5L0 30L8 -5Z') + thin('M-18 -7L-7 -5L8 -5L18 -7 M-15 12L-7 -5 M13 14L8 -5') + star(21, -21, 6) + star(-23, 17, 4),
    box(-29, -24, 58, 41, 5) + p('M-16 -13l9 8 -9 8 M2 3h12 M-8 17l-3 8h22l-3 -8 M-17 25h34 M-29 10h58') + dot(0, 13.5, 1.2),
    p('M-29 12V4Q-29 0 -23 -4L-17 -16Q-14 -20 0 -20Q14 -20 17 -16L23 -4Q29 0 29 4V12Q29 17 23 17H-23Q-29 17 -29 12Z M-23 -4Q0 -7 23 -4 M-25 17v6h8v-6 M25 17v6h-8v-6 M-22 3l9 2 M22 3l-9 2 M-6 11h12 M-29 -8h4l3 4 M29 -8h-4l-3 4') + thin('M-11 -11l4 -4'),
    rot(-24, p('M-20 1A20 20 0 1 1 20 1 M-18 9Q0 33 18 9 M-20 -4C-54 1 -21 8 0 8S54 1 20 -4 M-20 1Q0 6 20 1') + thin('M-13 -7q2 -5 9 -7 M-8 -5l2 -2')) + star(-25, -16, 5) + c(25, 16, 3),
    p('M-24 -10H15V1Q15 21 -5 21Q-24 21 -24 1Z M15 -6C35 -11 30 9 15 9 M-24 26H18 M-13 -16c5 -5 -6 -6 -1 -12 M-3 -16c5 -5 -6 -6 -1 -12 M7 -16c5 -5 -6 -6 -1 -12') + thin('M-5 12C-21 1 -9 -5 -5 1C0 -5 10 1 -5 12Z'),
    rot(36, p('M0 -32Q20 -17 11 12H-11Q-20 -17 0 -32Z M-13 -3Q-24 1 -23 18L-11 12 M13 -3Q24 1 23 18L11 12 M-6 17Q-7 25 0 31Q7 25 6 17Z M-11 -17H11') + c(0, -5, 5.5) + thin('M-12 6h24')),
    p('M-30 20L-9 -23L13 20Z M4 2L14 -13L32 20H13 M-18 -5l7 3 4 -6 5 3') + c(13, -23, 5) + thin('M-11 6l-4 8 M-5 9l-2 5 M19 6l4 7'),
    p('M-24 3 C-40 -21 -11 -31 0 -14 C12 -31 40 -21 24 3 Q14 16 0 25 Q-14 16 -24 3Z') + thin('M-21 -7q1 -6 7 -6 M-4 13l4 3') + star(27, 15, 5),
    box(-17, -12, 34, 32, 6) + box(-12, -29, 24, 17, 2) + p('M-7 20v8H7v-8 M-6 -23v4 M6 -23v4') + dot(-8, 2) + dot(8, 2) + thin('M-3 8q3 4 6 0'),
    p('M-28 -17Q-12 -24 0 -15Q12 -24 28 -17V19Q13 13 0 22Q-13 13 -28 19Z M0 -15V22 M13 -19V0l5 -4 5 4v-19') + thin('M-21 -10q6 -2 13 1 M-21 -3q6 -2 13 1 M-21 4q6 -2 11 0 M8 9q6 -3 13 -2'),
    p('M-17 15C-36 15 -36 -8 -19 -9C-14 -28 13 -29 16 -11C35 -13 36 15 18 15Z') + dot(-10, 1) + dot(10, 1) + thin('M-4 3q4 5 8 0 M-11 -12l4 -3 M-14 21l-3 5 M0 21l-3 5 M14 21l-3 5'),
]

def svg(name, w, h, body, px):
    Path(name + '.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"><g stroke="white" stroke-width="2.65" stroke-linecap="round" stroke-linejoin="round" fill="none">' + body + '</g></svg>')
    subprocess.run(['inkscape', name + '.svg', '-w', str(px), '-o', name + '.png'], check=True)
icons += [
    p('M-30 -5L30 -25L12 26L-4 9L-15 19L-17 1Z M-17 1L18 -16L-4 9 M-15 19L-12 5') + thin('M-27 14l-6 4 M-22 21l-5 4'),
    p('M-24 9Q-26 -14 -3 -18Q14 -20 19 0Q24 0 29 -9Q34 12 16 19Q-8 29 -24 9Z M-23 7Q-9 16 1 11 M-6 -22q-4 -12 -12 -6 M-1 -22q5 -10 12 -7') + dot(-12, 0, 2.3) + thin('M-1 5q6 9 12 2'),
    box(-22, -30, 44, 60, 7) + box(-16, -23, 32, 23, 3) + p('M-16 13h12 M-10 7v12 M-3 25l5 -2') + dot(9, 15, 3) + dot(15, 9, 3) + thin('M-10 -13l5 -5 M-8 -8l4 -4'),
    p('M-20 -12Q-21 -28 -2 -27Q18 -28 20 -10Q20 -1 11 8L7 18H-7L-11 8Q-20 -1 -20 -12Z M-7 24H7 M-4 29H4 M0 16V1L-6 -6Q0 -3 6 -6L0 1 M-27 -3l-5 2 M27 -3l5 2') + thin('M-13 -12q1 -6 6 -8'),
    c(0, 0, 25) + p('M-29 0H29 M0 -29V-23 M0 23V29 M-21 -12Q0 -5 21 -12 M-21 12Q0 5 21 12 M0 -25C-16 -18 -16 18 0 25C16 18 16 -18 0 -25Z'),
    p('M-25 5V-3A25 25 0 0 1 25 -3V5 M-18 -8Q-13 -23 2 -22 M22 20Q20 29 6 27') + box(-29, -6, 12, 25, 5) + box(17, -6, 12, 25, 5) + box(-3, 24, 10, 6, 3),
    p('M-30 -12L-11 -8L-7 -28L5 -12L20 -25L18 -7L32 -6L15 11H-16Z M-15 17H14 M-11 23H10') + star(0, 0, 6),
    p('M-26 24Q-4 -4 24 -28Q17 18 -12 12 M-15 10Q-36 -19 24 -28 M-3 0L-5 -12 M4 -7L14 -8'),
    p('M-10 0Q-32 -17 -12 -27L14 -27Q33 -15 10 0L10 5Q32 18 14 27H-14Q-32 18 -10 5Z M-21 -27H21 M-21 27H21 M-14 -14H14L0 -4Z M-14 21L0 12L14 21Z') + dot(0, 4),
    c(0, 0, 25) + p('M-12 16L-4 -5L13 -17L5 5Z M-4 -5L5 5 M0 -25V-20 M0 25V20 M-25 0H-20 M25 0H20') + c(0, -30, 4),
    p('M-29 5L-2 -17L28 5 M-21 0V23H20V0 M-6 23V8H5V23 M12 -7V-17H19V-2') + c(0, -3, 4) + thin('M17 -22q-2 -6 6 -6'),
    p('M-27 0L-18 -16L-20 -28L-6 -20Q18 -27 24 -5L32 -2L25 3L19 18L20 26L7 26L4 20L-10 21L-16 27H-25L-22 16Q-31 12 -27 0Z M-5 -14H8 M-27 4q-11 -1 -6 -8') + dot(15, -5, 2.5) + thin('M-17 3h7 M-13 0v6'),
    p('M-7 -26Q-27 -18 -19 5Q-14 21 11 25Q-12 36 -26 15Q-42 -11 -7 -26Z') + star(9, -7, 14) + star(22, 12, 6) + dot(24, -21),
    p('M-23 18L-7 -26L1 -9L9 -25L23 18Z M-26 24H28 M-13 -9L-27 -5 M16 -6L27 -1 M-8 17L0 3L8 17') + star(0, -29, 4),
    box(-24, -24, 48, 48, 8) + box(-13, -13, 26, 26, 4) + ''.join((rot(a, p('M-11 -24v-7 M0 -24v-7 M11 -24v-7')) for a in (0, 90, 180, 270))) + dot(-6, -6),
    p('M-7 7V-22L21 -28V3 M-7 -12L21 -18 M-7 7C-29 0 -32 28 -14 22Q-6 20 -7 7 M21 3C1 -3 -2 23 15 18Q23 15 21 3') + star(-21, -11, 6),
    p('M-19 21Q-29 -2 -19 -16Q-4 -34 13 -15Q22 -4 13 6L24 10L13 14Q6 24 -19 21Z M-22 -11L-32 -5L-23 -3 M-12 2Q4 -6 8 6Q-5 15 -12 2 M-8 22V27 M1 21V27') + dot(-11, -10),
    p('M-29 9H29L17 22H-15Z M-2 9V-28L21 2H-2 M-8 -18L-24 2H-8Z') + thin('M-24 28q6 -4 12 0t12 0t12 0t12 0'),
    p('M-15 -26H15V-16H10V-7Q36 16 16 25H-16Q-36 16 -10 -7V-16H-15Z M-10 -16H10 M-19 4Q-8 -2 0 4Q9 10 19 4') + c(-8, 12, 3) + dot(6, 16) + star(23, -11, 5),
    p('M-23 22L-12 0L-21 1L-7 -15L-14 -14L0 -31L15 -14L8 -15L22 1L13 0L25 22Z M-4 22v6h9v-6') + thin('M-2 1l-5 8 M4 9l4 5'),
    p('M-24 -3Q-23 -26 0 -29Q23 -26 24 -3Q24 12 8 13L6 28H-6L-8 13Q-24 12 -24 -3Z M-8 13H8 M-11 11Q-19 -13 0 -29Q19 -13 11 11 M-7 20H7'),
    p('M-22 -9Q-16 -28 7 -22Q28 -18 24 5Q20 28 -4 23Q-25 20 -22 -9Z M-10 10l4 4 4 -4 M2 10l4 4 4 -4 M-20 -13L-30 -22L-12 -21 M17 -17L28 -23L24 -9') + c(-9, -5, 4) + c(10, -4, 4) + p('M-3 0L1 5L4 0'),
    p('M-16 17L-4 -22Q0 -30 6 -22L17 17Q2 29 -16 17Z M-16 17Q-24 14 -19 10L-13 7 M17 17Q25 14 20 10L14 6 M-5 -22L-15 -28 M0 -24V-33 M6 -22L14 -30') + c(0, -1, 3) + thin('M-5 9l5 2'),
    p('M-25 -12L-9 -15L-4 -26L9 -23L13 -11L26 -8L28 7L17 12L13 25L-4 26L-10 14L-24 12Z') + c(1, 0, 10) + c(1, 0, 4),
]

def both(d):
    return p(d) + '<g transform="scale(-1 1)">' + p(d) + '</g>'

def lite(d):
    return '<g stroke-width="1.85">' + both(d) + '</g>'
icons[41] = both('M0 -22Q5 -23 10 -21Q16 -20 21 -26Q24 -27 21 -15C29 -4 21 5 23 13Q26 20 16 18Q10 24 0 24') + p('M0 -12C-12 -25 -26 -9 -12 1Q-6 5 0 9Q6 5 12 1C26 -9 12 -25 0 -12Z') + both('M5 -5Q9 -10 13 -5') + lite('M20 -2Q11 6 16 18 M4 24v4 M8 23v4') + p('M-2 -2H2L0 1Z') + thin('M-5 13Q-3 16 -1 13 M1 13Q3 16 5 13')
icons[31] = p('M-26 1C-26 -13 -12 -21 5 -18C13 -26 19 -26 18 -14Q23 -11 24 -5L29 -4Q31 -4 30 4Q30 7 24 7Q22 12 16 15L15 21Q13 24 8 22L6 18Q0 19 -7 18L-10 22Q-16 24 -17 20L-18 14Q-26 9 -26 1Z M-26 1C-38 3 -35 -10 -30 -7Q-27 -4 -32 -3M-10 -12Q-5 -14 0 -13') + dot(15, -4, 2.1) + thin('M11 1l4 0 M-9 0L-6 3L-3 0 M-9 4H-3 M-6 4V8')
icons[21] = p('M-29 5C-29 -17 -5 -21 5 -7C10 0 13 2 19 -2Q12 -5 13 -13Q20 -14 24 -8Q28 -16 34 -14Q35 -5 27 -2C25 14 12 22 -5 22Q-29 21 -29 5Z M-28 10Q-21 14 -11 9 M-10 -20Q-9 -30 -2 -28 M-14 -20Q-17 -26 -22 -24') + dot(-17, 1, 2.15) + thin('M-4 5Q-2 15 7 8 M-16 16Q-12 16 -9 14')
icons[43] = c(0, 0, 9) + ''.join((rot(i * 45, p('M-8.036 -19.401Q-7 -20 -6 -20.2L-4.8 -25.5Q-4.5 -27 -3 -27H3Q4.5 -27 4.8 -25.5L6 -20.2Q7 -20 8.036 -19.401')) for i in range(8))) + thin('M-14 0Q-14 -10 -5 -13M14 0Q14 10 5 13')
icons[42] = p('M-18 18Q-16 10 -3 -18Q0 -24 3 -18Q16 10 18 18Q0 28 -18 18Z M-12 3Q-3 0 5 -14 M-16 13Q-3 11 10 -3 M-7 22Q3 19 14 7') + c(0, -26, 4) + star(20, -10, 6) + thin('M-15 -13q-7 -1 -7 -9 M-21 -5l-5 -1')
icons[33] = p('M-29 20L-6 -19L7 -19L29 20Z M-6 -19L16 20 M-14 20L-5 4L4 20 M-10 -26L-6 -19L-2 -26 M-32 24h64') + thin('M10 -8l8 14 M-5 4v16') + star(22, -17, 6)
icons[8] = both('M0 -16Q6 -16 11 -14Q24 -28 25 -20Q26 -13 24 -6C35 15 16 23 0 23 M-7 7Q-4 12 0 7') + dot(0, 4) + both('M7 0Q11 -4 15 0') + lite('M20 6l11 -2 M20 11l10 2 M15 -12l5 -4v6') + thin('M-4 -15l1 6 M3 -15v4')
icons[36] = p('M-22 -4Q-20 -28 2 -22Q14 -19 16 -2Q17 6 29 4Q27 18 0 19Q-24 19 -22 -4Z M-22 -6L-30 -2L-22 1 M-8 0Q-2 -7 11 7Q-7 15 -8 0Z M-7 19v5h-5 M3 19v5h-5') + dot(-12, -8, 2.2) + thin('M-2 -22Q-5 -28 -10 -27M1 -22Q2 -27 5 -28')

# Render the seamless tile and export both device sizes.
if __name__ == "__main__":
    import os
    parser = argparse.ArgumentParser()
    parser.add_argument('--group', choices=['all', *PROFILES], default='all')
    args = parser.parse_args()
    output = Path("output")
    output.mkdir(exist_ok=True)
    os.chdir(output)
    svg('closeup', 320, 160, ''.join((f'<g transform="translate({40 + i % 4 * 80} {40 + i // 4 * 80})">{icons[k]}</g>' for i, k in enumerate([41, 8, 21, 31, 36, 33, 42, 43]))), 1120)
    with Image.open('closeup.png') as detail:
        background = Image.new('RGB', detail.size, '#203459')
        background.paste(detail, mask=detail.getchannel('A'))
        background.save('Robola-Owl-Details.png')
    random.seed(506)
    mini = [star(0, 0, 10), c(0, 0, 6), p('M1 -13L-9 2H-1L-3 13L9 -3H1Z'), p('M-10 6Q-10 -9 10 -10Q10 9 -10 6L1 -3'), p('M-11 1q5 -10 11 0t11 0'), p('M0 9C-23 -5 -6 -13 0 -5C6 -13 23 -5 0 9Z'), c(0, 0, 8) + dot(0, 0), p('M-8 -3L0 -11L8 -3L0 11Z'), p('M-8 0H8M0 -8V8'), c(-4, 5, 5) + p('M1 5v-16l8 4'), dot(0, 0, 2.6) + dot(8, -5, 1.7)]
    W, H = (1216, 1792)
    s = ''
    
    def put(x, y, a, z, g):
        global s
        for u in (x - W, x, x + W):
            for v in (y - H, y, y + H):
                if -55 < u < W + 55 and -55 < v < H + 55:
                    s += f'<g transform="translate({u} {v}) rotate({a}) scale({z})" stroke-width="{2.65 / z ** 0.56}">{g}</g>'
    rng = np.random.default_rng(887)
    points = np.empty((1800, 3))
    types = []
    n = 0
    for main, num in [(True, 320), (False, 940)]:
        for z in sorted(rng.uniform(0.65, 1.3, num), reverse=True):
            rad = 34 * z + 10 if main else 12 * z + 6
            trial = rng.random((12, 2)) * [W, H]
            diff = abs(trial[:, None, :] - points[None, :n, :2])
            dx, dy = np.minimum(diff, [W, H] - diff).T
            d = np.sqrt(dx * dx + dy * dy)
            free = (d - points[:n, 2, None]).min(axis=0) if n else np.ones(12) * 999
            opts = np.flatnonzero(free >= rad)
            if not len(opts):
                continue
            j = opts[0]
            x, y = trial[j]
            if main:
                near = {types[i] for i in np.flatnonzero(d[:, j] < 290)}
                k = min(range(len(icons)), key=lambda i: types.count(i) + 100 * (i in near) + random.random() * 2)
                a = random.choice([-1, 1]) * random.uniform(46, 75) if random.random() < 0.17 else random.uniform(-45, 45)
                put(x, y, a * 0.55 if k in (41, 31, 8, 36) else a, z, icons[k])
            else:
                k = -random.randint(1, len(mini))
                put(x, y, random.uniform(-55, 55), z, mini[k])
            points[n] = [x, y, rad]
            types.append(k)
            n += 1
        print(n, flush=True)
    svg('plumtile', W, H, s, 4864)
    
    def render(name, w, h, tw, th, spots, scale):
        alpha = Image.open('plumtile.png').getchannel('A').resize((tw, th), Image.Resampling.LANCZOS)
        tile = np.asarray(alpha, dtype='f') / 255
        x = np.arange(w, dtype='f')[None, :] / w
        rng = np.random.default_rng(77)
        im = Image.new('RGB', (w, h))
        for i in range(0, h, 256):
            j = min(i + 256, h)
            y = np.arange(i, j, dtype='f')[:, None] / h
            m = tile[np.arange(i, j)[:, None] % th, np.arange(w)[None, :] % tw]
            a, b, c = [np.exp(-((x - u) / r) ** 2 - ((y - v) / s) ** 2) for u, v, r, s in spots]
            noise = rng.standard_normal(m.shape, dtype='f')
            noise = 0.8 * (noise - 0.44 * gaussian_filter(noise, 1))
            ink = m * scale * (0.87 + 0.12 * a + 0.1 * b + 0.12 * c)
            rgb = np.stack([base + l * a + q * b + t * c + line * ink + noise for base, l, q, t, line in [(12, 1, 35, 1, 25), (24, 49, 11, 32, 32), (52, 34, 49, 34, 36)]], axis=2)
            im.paste(Image.fromarray(np.rint(rgb).astype('uint8')), (0, i))
        meta = PngImagePlugin.PngInfo()
        meta.add(b'sRGB', bytes([0]))
        im.save(filename(name, w, h), pnginfo=meta, compress_level=3)
        im.thumbnail((768, 670), Image.Resampling.LANCZOS)
        im.save('owlproof' + name + '.png')
    for preset in selected(args.group):
        print("Rendering", preset[:3], flush=True)
        render(*preset)
