"""Flat cut-out stickers (drawn in code, free and original), in the style of the user's reference reel:
flat illustrations, no outline or box, that sit on the wall around the speaker in groups of 3-4.
Each function returns an RGBA PIL image. S = supersample, then shrink for clean edges."""
from PIL import Image, ImageDraw, ImageFont

S = 3
SKIN, SKIN2 = (226, 160, 120), (204, 136, 98)
NAVY, NAVY2 = (40, 45, 62), (60, 66, 88)
BLUE, BLUE2 = (74, 144, 217), (52, 112, 186)
CORAL, YELLOW, GREEN, TEAL, WHITE = (242, 107, 91), (246, 195, 67), (52, 168, 83), (88, 196, 190), (255, 255, 255)
PURPLE, GREY, LIGHT = (124, 98, 214), (205, 211, 222), (238, 242, 247)
FONT = '../screen-time-talk/fonts/GoogleSans-700.ttf'


def canvas(w, h):
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def done(im):
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def R(d, x0, y0, x1, y1, r, fill):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=fill)

def E(d, x0, y0, x1, y1, fill):
    d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill)

def P(d, pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)

def T(d, x, y, text, size, fill, anchor='mm'):
    d.text((x * S, y * S), text, font=ImageFont.truetype(FONT, size * S), fill=fill, anchor=anchor)


def screen(d, x0, y0, x1, y1, kind):
    """what a phone / tablet / laptop screen shows"""
    w, h = x1 - x0, y1 - y0
    R(d, x0, y0, x1, y1, min(w, h) * .08, WHITE)
    if kind == 'video':                                   # a video playing, with a progress bar
        R(d, x0 + w * .06, y0 + h * .08, x1 - w * .06, y0 + h * .55, w * .05, TEAL)
        cx, cy, r = x0 + w * .5, y0 + h * .315, min(w, h) * .11
        P(d, [(cx - r * .6, cy - r), (cx - r * .6, cy + r), (cx + r, cy)], WHITE)
        R(d, x0 + w * .06, y0 + h * .62, x1 - w * .06, y0 + h * .65, 1, GREY)
        R(d, x0 + w * .06, y0 + h * .62, x0 + w * .55, y0 + h * .65, 1, CORAL)
        for i in range(3): R(d, x0 + w * .06, y0 + h * (.72 + i * .08), x0 + w * (.9 - i * .2), y0 + h * (.75 + i * .08), 1, GREY)
    elif kind == 'search':                                # a search bar and results
        R(d, x0 + w * .08, y0 + h * .1, x1 - w * .08, y0 + h * .2, h * .05, LIGHT)
        E(d, x0 + w * .14, y0 + h * .125, x0 + w * .24, y0 + h * .175, BLUE)
        for i in range(4):
            R(d, x0 + w * .08, y0 + h * (.3 + i * .15), x0 + w * .3, y0 + h * (.38 + i * .15), 2, [YELLOW, TEAL, CORAL, PURPLE][i])
            R(d, x0 + w * .36, y0 + h * (.31 + i * .15), x1 - w * .1, y0 + h * (.335 + i * .15), 1, GREY)
            R(d, x0 + w * .36, y0 + h * (.355 + i * .15), x1 - w * .3, y0 + h * (.375 + i * .15), 1, GREY)
    elif kind == 'class':                                 # an online class: teacher big, classmates in tiles
        R(d, x0 + w * .05, y0 + h * .07, x1 - w * .05, y0 + h * .68, w * .03, (212, 232, 248))
        cx = x0 + w * .5
        E(d, cx - w * .09, y0 + h * .16, cx + w * .09, y0 + h * .16 + w * .18, SKIN)
        R(d, cx - w * .18, y0 + h * .46, cx + w * .18, y0 + h * .68, w * .08, PURPLE)
        for i, c in enumerate([YELLOW, TEAL, CORAL, BLUE]):
            tx = x0 + w * (.05 + i * .2375)
            R(d, tx, y0 + h * .74, tx + w * .2, y0 + h * .92, w * .02, c)
            E(d, tx + w * .065, y0 + h * .77, tx + w * .135, y0 + h * .77 + w * .07, SKIN)
    elif kind == 'shield':                                # a shield with a tick: safe online
        cx, cy, s = x0 + w * .5, y0 + h * .42, min(w, h) * .32
        P(d, [(cx - s, cy - s * .8), (cx, cy - s * 1.1), (cx + s, cy - s * .8), (cx + s * .85, cy + s * .4), (cx, cy + s * 1.15), (cx - s * .85, cy + s * .4)], GREEN)
        d.line([((cx - s * .45) * S, cy * S), ((cx - s * .1) * S, (cy + s * .38) * S), ((cx + s * .5) * S, (cy - s * .4) * S)], fill=WHITE, width=int(s * .2 * S), joint='curve')
        R(d, x0 + w * .15, y0 + h * .8, x1 - w * .15, y0 + h * .86, h * .03, LIGHT)
    elif kind == 'lock':                                  # a padlock: block apps
        cx, cy, s = x0 + w * .5, y0 + h * .45, min(w, h) * .28
        d.arc([(cx - s * .6) * S, (cy - s * 1.25) * S, (cx + s * .6) * S, (cy - s * .05) * S], 180, 360, fill=NAVY2, width=int(s * .22 * S))
        d.line([((cx - s * .6) * S, (cy - s * .65) * S), ((cx - s * .6) * S, cy * S)], fill=NAVY2, width=int(s * .22 * S))
        d.line([((cx + s * .6) * S, (cy - s * .65) * S), ((cx + s * .6) * S, cy * S)], fill=NAVY2, width=int(s * .22 * S))
        R(d, cx - s, cy - s * .15, cx + s, cy + s * 1.1, s * .2, YELLOW)
        E(d, cx - s * .16, cy + s * .25, cx + s * .16, cy + s * .57, NAVY)
    elif kind == 'chat':                                  # chat bubbles
        for i, (a, b, c) in enumerate([(.08, .6, LIGHT), (.4, .92, TEAL), (.08, .7, LIGHT), (.35, .92, TEAL)]):
            R(d, x0 + w * a, y0 + h * (.1 + i * .2), x0 + w * b, y0 + h * (.24 + i * .2), h * .04, c)


def phone(w, h, kind, pad=0):
    im, d = canvas(w + 2 * pad, h + 2 * pad)
    R(d, pad, pad, pad + w, pad + h, w * .14, NAVY)
    screen(d, pad + w * .07, pad + h * .05, pad + w * .93, pad + h * .95, kind)
    return im, d


def hand_phone(kind='video', side='right', h=420):
    """a forearm coming in from the frame edge, the hand holding a phone (like the reference's 'hand + phone')"""
    pw, ph = int(h * .5), h
    W_, H_ = int(pw * 2.6), int(h * 1.25)
    im, d = canvas(W_, H_)
    px0, py0 = int(pw * .25), int(h * .05)
    R(d, px0 + pw * .55, py0 + ph * .55, W_, py0 + ph * .55 + pw * .55, pw * .2, SKIN)          # forearm to the edge
    R(d, px0 + pw * .6, py0 + ph * .52, px0 + pw * 1.1, py0 + ph * .9, pw * .2, SKIN)           # palm behind the phone
    R(d, px0, py0, px0 + pw, py0 + ph, pw * .14, NAVY)
    screen(d, px0 + pw * .07, py0 + ph * .05, px0 + pw * .93, py0 + ph * .95, kind)
    for i in range(3):                                                                             # fingers over the far edge
        R(d, px0 - pw * .1, py0 + ph * (.5 + i * .1), px0 + pw * .14, py0 + ph * (.58 + i * .1), pw * .06, SKIN)
    R(d, px0 + pw * .78, py0 + ph * .42, px0 + pw * 1.0, py0 + ph * .66, pw * .1, SKIN2)          # thumb
    out = done(im)
    return out if side == 'right' else out.transpose(Image.FLIP_LEFT_RIGHT)


def laptop(kind='class', w=520):
    h = int(w * .72)
    im, d = canvas(w, h)
    R(d, w * .1, 0, w * .9, h * .78, w * .03, NAVY)
    screen(d, w * .13, h * .04, w * .87, h * .74, kind)
    P(d, [(0, h * .8), (w, h * .8), (w * .94, h * .96), (w * .06, h * .96)], GREY)
    R(d, w * .42, h * .8, w * .58, h * .84, 3, (176, 184, 198))
    return done(im)


def tablet(kind='video', w=520):
    h = int(w * .7)
    im, d = canvas(w, h)
    R(d, 0, 0, w, h, w * .06, NAVY)
    screen(d, w * .05, h * .07, w * .95, h * .93, kind)
    return done(im)


def kid_phone(h=520):
    """a boy looking at a phone (half body), like the reference's 'boy with phone'"""
    w = int(h * .7)
    im, d = canvas(w, h)
    R(d, w * .12, h * .42, w * .88, h * 1.05, w * .2, BLUE)                    # shirt
    R(d, w * .4, h * .34, w * .6, h * .46, 4, SKIN2)                            # neck
    E(d, w * .27, h * .08, w * .73, h * .4, SKIN)                               # head
    d.chord([w * .25 * S, h * .05 * S, w * .75 * S, h * .32 * S], 180, 360, fill=NAVY)   # hair
    R(d, w * .25, h * .16, w * .75, h * .2, 4, NAVY)
    R(d, w * .2, h * .62, w * .62, h * .72, w * .05, BLUE2)                     # arm up to the phone
    R(d, w * .5, h * .5, w * .78, h * .84, w * .04, NAVY)                       # phone
    screen(d, w * .52, h * .52, w * .76, h * .82, 'video')
    E(d, w * .45, h * .66, w * .58, h * .76, SKIN)                              # hand
    return done(im)


def play_card(w=200, colour=CORAL):
    """a small floating video card with a play button"""
    h = int(w * .62)
    im, d = canvas(w, h)
    R(d, 0, 0, w, h, w * .1, WHITE)
    R(d, w * .06, h * .1, w * .94, h * .72, w * .06, colour)
    cx, cy, r = w * .5, h * .41, h * .16
    P(d, [(cx - r * .6, cy - r), (cx - r * .6, cy + r), (cx + r, cy)], WHITE)
    R(d, w * .06, h * .8, w * .7, h * .88, 2, GREY)
    return done(im)


def bubble(text, w=None, colour=WHITE, fg=NAVY):
    f = 34
    tw = ImageFont.truetype(FONT, f).getlength(text)
    w = int(tw + 56); h = 74
    im, d = canvas(w, h + 16)
    R(d, 0, 0, w, h, 26, colour)
    P(d, [(26, h - 2), (52, h - 2), (24, h + 16)], colour)
    T(d, w / 2, h / 2 + 1, text, f, fg)
    return done(im)


def family_pair(h=520):
    """a parent and a child, each with a phone, joined by a dotted 'link' line"""
    w = int(h * 1.1)
    im, d = canvas(w, h)
    def person(x, s, shirt, hair):
        R(d, x - s * .5, h - s * 1.0, x + s * .5, h + s * .2, s * .25, shirt)
        E(d, x - s * .26, h - s * 1.5, x + s * .26, h - s * .98, SKIN)
        d.chord([(x - s * .28) * S, (h - s * 1.55) * S, (x + s * .28) * S, (h - s * 1.15) * S], 180, 360, fill=hair)
        R(d, x + s * .1, h - s * .8, x + s * .42, h - s * .3, s * .05, NAVY)
    person(w * .27, h * .55, PURPLE, NAVY)
    person(w * .76, h * .4, BLUE, NAVY)
    for i in range(7):                                                            # dotted arc between the phones
        t = i / 6; x = w * (.4 + .34 * t); y = h * (.28 - .16 * (1 - (2 * t - 1) ** 2))
        E(d, x - 7, y - 7, x + 7, y + 7, GREEN)
    return done(im)


# sticker groups per moment (her video's time): each item = (sticker, x, y as share of frame, width share, tilt)
GROUPS = {
    'necessity': [(lambda: hand_phone('chat', 'right'), .86, .2, .30, -8), (lambda: hand_phone('video', 'left'), .14, .24, .30, 8),
                  (lambda: play_card(colour=CORAL), .78, .38, .16, 6)],
    'online':    [(lambda: laptop('class'), .2, .2, .36, -6), (lambda: hand_phone('search', 'right'), .85, .22, .30, -8),
                  (lambda: tablet('video'), .82, .42, .26, 8)],
    'videos':    [(lambda: kid_phone(), .16, .27, .27, 0), (lambda: play_card(colour=CORAL), .84, .14, .18, 8),
                  (lambda: play_card(colour=TEAL), .78, .3, .16, -6), (lambda: play_card(colour=PURPLE), .88, .43, .15, 10)],
    'knowledge': [(lambda: tablet('video'), .5, .255, .22, 4), (lambda: hand_phone('class', 'left'), .1, .33, .22, 8)],
    'safe':      [(lambda: hand_phone('lock', 'left'), .1, .33, .22, 8), (lambda: hand_phone('shield', 'right'), .92, .3, .2, -8)],
    'parents':   [(lambda: family_pair(), .22, .2, .36, -4), (lambda: hand_phone('shield', 'right'), .86, .22, .28, -8)],
}
