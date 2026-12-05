# -*- coding: utf-8 -*-
"""
樱花螺旋树 · Cherry Blossom Spiral Tree
=====================================
一条螺旋光带从地面卷成龙卷，凝聚成一棵发光的樱花树；
随后一颗流星坠落砸中树尖，化作树顶的那颗星。

运行:
    pip install pygame-ce
    python cherry_tree.py

操作:
    空格 / R    重播
    鼠标拖动    手动旋转（松手会有惯性）
    <- -> / A D 旋转
    F           全屏切换
    ESC / Q     退出
"""

import math
import os
import random
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
os.environ.setdefault("SDL_VIDEO_CENTERED", "1")

try:
    import pygame
except ImportError:
    sys.exit(
        "没有找到 pygame。\n"
        "终端执行:  pip install pygame-ce\n"
        "(Python 3.13/3.14 装 pygame 会编译失败，用 pygame-ce 替代，代码完全兼容)"
    )

# ============================== 参数 ==============================
BASE_W, BASE_H = 1200, 760
FPS = 60
BG = (9, 2, 6)

TURNS = 5.4          # 螺旋圈数
STRANDS = 3          # 光带条数
STRAND_DOTS = 560    # 每条光带的点数
TIERS = 7            # 树的层数（一层层的裙边）
FUZZ_DOTS = 2400     # 树身浮尘
GROUND_DOTS = 1500   # 地面星尘
RING_COUNT = 15      # 地面同心圆圈数
STARS = 210          # 背景星星
AUTO_SPIN = 0.17     # 自动旋转速度（弧度/秒），改 0 就纯手动

# 开场时间轴（秒），改这些就能调节奏
T_VORTEX = 0.35      # 龙卷开始凝聚
VORTEX_DUR = 1.60    # 每个粒子从地面螺旋升到落点所需时间
T_METEOR = 2.30      # 流星开始坠落的时刻
T_IMPACT = 3.50      # 砸中树尖的时刻（冲击波、白光、光晕都从这里开始）
GROW = 0.95          # 树从下往上长满所用的时间
TWIST = 1.7          # 升腾过程中多转的圈数

TR_H, TR_R = 420.0, 172.0
CAM_DIST = 1500.0

# 调色板：前 5 个偏白，后 5 个偏粉
PAL = [
    (255, 230, 240),
    (255, 205, 225),
    (255, 175, 205),
    (255, 145, 185),
    (245, 115, 165),
    (255, 180, 210),
    (255, 150, 190),
    (255, 120, 170),
    (235, 90, 145),
    (215, 60, 120),
]

DOT_SIZES = (1.0, 1.5, 2.1)          # 三种粒子大小（像素）
LEVELS = (0.50, 0.80, 1.0)           # 三档亮度
BLOOM = True                         # 泛光，关掉会更清晰、也更快

# ============================== 布局 ==============================
WIDTH, HEIGHT = BASE_W, BASE_H
S = 1.0
CX, CY = BASE_W / 2.0, BASE_H * 0.5
K = 1.0
FOCAL = 1.0
HORIZON = BASE_H * 0.82
TILT = 0.2


def layout(w, h):
    global WIDTH, HEIGHT, S, CX, CY, K, FOCAL, HORIZON, TILT
    WIDTH = max(480, int(w))
    HEIGHT = max(360, int(h))
    S = min(WIDTH / float(BASE_W), HEIGHT / float(BASE_H))
    CX = WIDTH / 2.0
    CY = HEIGHT * 0.5
    K = (HEIGHT * 0.60) / TR_H
    FOCAL = K * CAM_DIST
    HORIZON = HEIGHT * 0.82
    TILT = 0.20 * K


# ============================== 造点 ==============================
def build_points():
    """返回 (树上的点, 地面的点)。

    树点 (x, y, z, 尺寸, 颜色, 出现时刻, 时长, 半径, 角度, 起始半径, 相位)
    地面点 (x, y, z, 尺寸, 颜色, 出现时刻, 相位)
    y 向上，树底 y=0，地面 y=-2。
    """
    tree = []
    ground = []

    def add_tree(x, y, z, si, ci, app, dur):
        r = math.hypot(x, z)
        th = math.atan2(z, x)
        r0 = max(r * 1.9, TR_R * 0.55) * random.uniform(0.90, 1.15)
        tree.append((x, y, z, si, ci, app, dur, r, th, r0, random.uniform(0, 6.283)))

    # ---- 螺旋光带 ----
    for sd in range(STRANDS):
        ao = sd * 2.0 * math.pi / STRANDS
        for i in range(STRAND_DOTS):
            f = i / float(STRAND_DOTS - 1)
            base_r = TR_R * pow(1.0 - f, 1.05)
            scallop = 1.0 + 0.14 * math.sin(f * TURNS * TIERS * 0.9)
            r = base_r * scallop
            th = f * TURNS * 2.0 * math.pi + ao
            app = T_VORTEX + f * GROW + random.uniform(0.0, 0.18)
            dur = VORTEX_DUR * random.uniform(0.85, 1.15)

            si = random.choices((0, 1, 2), weights=(0.45, 0.35, 0.20))[0]
            if f > 0.62:     # 越往树尖越白，越往树根越粉
                ci = random.choices((0, 1, 2, 3), weights=(0.42, 0.32, 0.18, 0.08))[0]
            else:
                ci = random.choices((1, 2, 3, 4, 5), weights=(0.24, 0.26, 0.24, 0.16, 0.10))[0]
            add_tree(math.cos(th) * r, f * TR_H, math.sin(th) * r, si, ci, app, dur)

            si2 = random.choices((0, 1, 2), weights=(0.50, 0.33, 0.17))[0]
            ci2 = random.choices((1, 2, 3, 4), weights=(0.30, 0.30, 0.24, 0.16))[0]
            add_tree(math.cos(th) * r * 0.90, f * TR_H, math.sin(th) * r * 0.90,
                     si2, ci2, app + random.uniform(0.0, 0.10), dur)

    # ---- 树身浮尘 ----
    for _ in range(FUZZ_DOTS):
        f = random.random() ** 0.8
        base_r = TR_R * pow(1.0 - f, 1.05)
        r = base_r * random.uniform(0.50, 1.02)
        th = random.uniform(0.0, 2.0 * math.pi)
        si = random.choices((0, 1), weights=(0.62, 0.38))[0]
        ci = random.choices((1, 2, 3, 4), weights=(0.34, 0.32, 0.22, 0.12))[0]
        add_tree(math.cos(th) * r, f * TR_H, math.sin(th) * r, si, ci,
                 T_VORTEX + f * GROW + random.uniform(0.0, 0.25),
                 VORTEX_DUR * random.uniform(0.85, 1.20))

    # ---- 地面粉色星尘 ----
    for _ in range(GROUND_DOTS):
        ang = random.uniform(0.0, 2.0 * math.pi)
        rad = (random.random() ** 0.45) * TR_R * 3.4
        si = random.choices((0, 1), weights=(0.55, 0.45))[0]
        ci = random.choices((5, 6, 7, 8, 9), weights=(0.30, 0.30, 0.20, 0.12, 0.08))[0]
        ground.append((math.cos(ang) * rad, -2.0, math.sin(ang) * rad, si, ci,
                       0.15 + (rad / (TR_R * 3.4)) * 0.65, random.uniform(0, 6.283)))

    # ---- 地面同心星环 ----
    for ring in range(RING_COUNT):
        rad = TR_R * (0.55 + ring * 0.21)
        n = int(56 + ring * 16)
        app = 0.18 + (rad / (TR_R * 3.4)) * 0.70
        for i in range(n):
            ang = i / float(n) * 2.0 * math.pi + ring * 0.42
            jit = random.uniform(-1.5, 1.5)
            si = random.choices((0, 1), weights=(0.6, 0.4))[0]
            ci = random.choices((5, 6, 7, 8), weights=(0.32, 0.30, 0.24, 0.14))[0]
            ground.append((math.cos(ang) * (rad + jit), -2.0, math.sin(ang) * (rad + jit),
                           si, ci, app + random.uniform(-0.06, 0.06),
                           random.uniform(0, 6.283)))

    return tree, ground


# ============================== 贴图 ==============================
def build_star_shape():
    outer, inner = 1.0, 0.42
    verts = []
    for i in range(10):
        ang = -math.pi / 2.0 + i * math.pi / 5.0
        r = outer if i % 2 == 0 else inner
        verts.append((math.cos(ang) * r, math.sin(ang) * r))

    dense = []
    for i in range(len(verts)):
        a, b = verts[i], verts[(i + 1) % len(verts)]
        for k in range(10):
            u = k / 10.0
            dense.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))

    filled = []
    while len(filled) < 220:
        rx = random.uniform(-0.95, 0.95)
        ry = random.uniform(-0.95, 0.95)
        hits = 0
        for j in range(len(verts)):
            a, b = verts[j], verts[(j + 1) % len(verts)]
            if (a[1] > ry) != (b[1] > ry):
                xi = a[0] + (ry - a[1]) / (b[1] - a[1]) * (b[0] - a[0])
                if rx < xi:
                    hits += 1
        if hits % 2 == 1:
            filled.append((rx, ry))
    return dense, filled


STAR_OUTLINE, STAR_FILL = build_star_shape()


def make_star_surface(px):
    size = max(12, int(px))
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size / 2.0
    rad = size * 0.42
    for k in range(4):                      # 背后的四道光芒
        a = k * math.pi / 2.0
        dx, dy = math.cos(a), math.sin(a)
        long = rad * (1.60 if k % 2 == 0 else 1.15)
        pygame.draw.polygon(surf, (255, 205, 230), [
            (c + dx * long, c + dy * long),
            (c - dy * 2.0, c + dx * 2.0),
            (c + dy * 2.0, c - dx * 2.0),
        ])
    pts = [(c + u * rad, c - v * rad) for (u, v) in STAR_OUTLINE]
    pygame.draw.polygon(surf, (255, 232, 244), pts)
    inner = [(c + u * rad * 0.55, c - v * rad * 0.55) for (u, v) in STAR_OUTLINE]
    pygame.draw.polygon(surf, (255, 250, 253), inner)
    for (u, v) in STAR_FILL[::5]:
        pygame.draw.circle(surf, (255, 255, 255),
                           (int(c + u * rad * 0.9), int(c - v * rad * 0.9)), 1)
    return surf


def make_dot(radius, color, mul):
    r = max(1, int(round(radius)))
    size = r * 2 + 3
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size / 2.0
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c)
            f = 1.0 - d / (r + 1.0)
            if f <= 0.0:
                continue
            f = f * f
            surf.set_at((x, y), (
                min(255, int(color[0] * f * mul)),
                min(255, int(color[1] * f * mul)),
                min(255, int(color[2] * f * mul)),
                255,
            ))
    return surf


def build_sprites():
    out = []
    for ci in range(len(PAL)):
        for si in range(len(DOT_SIZES)):
            for mul in LEVELS:
                out.append(make_dot(DOT_SIZES[si], PAL[ci], mul))
    return out


GLOW_LEVELS = (0.08, 0.14, 0.24, 0.38, 0.60, 1.00)   # 泛光亮度档位
# 注意：BLEND_ADD 会忽略 alpha，亮度只能烘进 RGB，所以做成几档


def make_glow(size=256, k=1.0):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    for i in range(48, 0, -1):
        rad = int(c * i / 48.0)
        f = ((48 - i) / 48.0) ** 2.2
        pygame.draw.circle(surf, (
            min(255, int(255 * f * 0.70 * k)),
            min(255, int(160 * f * 0.60 * k)),
            min(255, int(210 * f * 0.60 * k)), 255), (c, c), rad)
    return surf


def make_sky(w, h):
    sky = pygame.Surface((w, h))
    top, bot = (9, 2, 6), (27, 6, 21)
    for y in range(h):
        k = (y / float(max(1, h - 1))) ** 2
        sky.fill((int(top[0] + (bot[0] - top[0]) * k),
                  int(top[1] + (bot[1] - top[1]) * k),
                  int(top[2] + (bot[2] - top[2]) * k)), (0, y, w, 1))

    neb = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(70):
        rad = random.randint(int(70 * S), int(280 * S))
        x = random.uniform(0, w)
        y = random.uniform(h * 0.20, h * 1.0)
        pygame.draw.circle(neb, (60, 14, 40, 5), (int(x), int(y)), rad)
    sky.blit(neb, (0, 0))

    star = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(STARS):
        x, y = random.uniform(0, w), random.uniform(0, h * 0.92)
        if random.random() < 0.14:
            r, a = random.choice((2, 3)), random.randint(170, 255)
        else:
            r, a = random.choice((1, 1, 2)), random.randint(55, 185)
        star.fill((255, 220, 240, a), (int(x), int(y), r, r))
    sky.blit(star, (0, 0))
    return sky


def pick_cjk_font():
    for name in ("microsoftyahei", "msyh", "simhei", "pingfangsc", "hiraginosansgb",
                 "notosanscjksc", "notosanscjk", "wenquanyimicrohei", "sourcehansanssc"):
        path = pygame.font.match_font(name)
        if path:
            return path
    return None


# ============================== 场景 ==============================
class Scene(object):
    def __init__(self, w, h):
        layout(w, h)
        self.sky = make_sky(WIDTH, HEIGHT)
        self.sprites = build_sprites()
        self.tree, self.ground = build_points()
        self.nbucket = len(self.sprites)
        self.buckets = [[] for _ in range(self.nbucket)]
        self.glows = [make_glow(256, k) for k in GLOW_LEVELS]
        self.burst = []
        for _ in range(240):                # 冲击波的球面方向
            u = random.uniform(-1.0, 1.0)
            a = random.uniform(0, 2 * math.pi)
            s2 = math.sqrt(max(0.0, 1.0 - u * u))
            self.burst.append((math.cos(a) * s2, u * 0.92 + 0.08, math.sin(a) * s2,
                               random.uniform(0.62, 1.18)))
        self.star_base = make_star_surface(96)
        self.flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        font_path = pick_cjk_font()
        if font_path:
            self.font = pygame.font.Font(font_path, 16)
            text = "空格 重播   ·   拖动旋转   ·   F 全屏   ·   ESC 退出"
        else:
            self.font = pygame.font.SysFont(None, 18)
            text = "SPACE replay  ·  DRAG rotate  ·  F fullscreen  ·  ESC quit"
        self.hint = self.font.render(text, True, (255, 214, 232))

        self.t = 0.0
        self.ang = 0.0
        self.spin_vel = 0.0
        self.star_rot = 0.0
        self.impacted = False
        self.sparks = []
        self.petals = []
        # 投影用的临时值
        self.ca = 1.0
        self.sa = 0.0
        self.foc = FOCAL
        self.cxd = CX
        self.hz = HORIZON
        self.tilt = TILT

    # ---------------- 尺寸变化 ----------------
    def resize(self, w, h):
        layout(w, h)
        self.sky = make_sky(WIDTH, HEIGHT)
        self.flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    def restart(self):
        self.t = 0.0
        self.impacted = False
        self.sparks = []
        self.petals = []
        self.star_rot = 0.0
        self.spin_vel = 0.0

    # ---------------- 投影 ----------------
    def proj(self, x, y, z):
        rx = x * self.ca + z * self.sa
        rz = -x * self.sa + z * self.ca
        d = rz + CAM_DIST
        if d < 60.0:
            return None
        s = self.foc / d
        return (self.cxd + rx * s,
                self.hz - y * s + (CAM_DIST - d) * self.tilt,
                d)

    # ---------------- 每帧状态 ----------------
    def update(self, dt):
        self.t += dt
        self.ang += (AUTO_SPIN if AUTO_SPIN else 0.0) * dt
        self.ang += self.spin_vel * dt
        self.spin_vel *= math.pow(0.02, dt)
        if abs(self.spin_vel) < 0.01:
            self.spin_vel = 0.0
        self.star_rot += dt * 0.6

        if (not self.impacted) and self.t >= T_IMPACT:
            self.impacted = True
            self._impact()

        for sp in self.sparks:
            sp[4] += 380.0 * dt * -1.0        # 重力（y 向下为负）
            sp[0] += sp[3] * dt
            sp[1] += sp[4] * dt
            sp[2] += sp[5] * dt
            sp[8] -= dt
        self.sparks = [sp for sp in self.sparks if sp[8] > 0.0 and sp[1] > -6.0]

        for p in self.petals:
            if self.t < p[7]:
                continue
            p[1] -= p[3] * dt
            if p[1] < -2.0:
                p[1] = TR_H * random.uniform(0.80, 1.02)
                p[0] = random.uniform(-TR_R * 0.9, TR_R * 0.9)
                p[2] = random.uniform(-TR_R * 0.9, TR_R * 0.9)

    def _impact(self):
        ti = self.t
        for _ in range(220):
            a = random.uniform(0, 2 * math.pi)
            sp = random.uniform(0.3, 1.0) ** 0.6
            vr = 380.0 * sp
            life = random.uniform(0.5, 1.7)
            self.sparks.append([
                math.cos(a) * 12.0, TR_H + random.uniform(-6, 12), math.sin(a) * 12.0,
                math.cos(a) * vr, random.uniform(120.0, 620.0), math.sin(a) * vr,
                random.choices((0, 1, 2), weights=(0.5, 0.32, 0.18))[0],
                random.choices((0, 1, 2, 3), weights=(0.4, 0.3, 0.2, 0.1))[0],
                life, life,          # [8] 剩余寿命  [9] 寿命初值
            ])
        for _ in range(170):
            self.petals.append([
                random.uniform(-TR_R * 0.95, TR_R * 0.95),
                random.uniform(TR_H * 0.35, TR_H * 1.02),
                random.uniform(-TR_R * 0.95, TR_R * 0.95),
                random.uniform(26.0, 62.0),
                random.uniform(6.0, 26.0),
                random.uniform(0, 6.283),
                random.choices((0, 1), weights=(0.6, 0.4))[0],
                ti + random.uniform(0.0, 1.6),
            ])

    # ---------------- 画一帧 ----------------
    def frame(self, dt, screen):
        self.update(dt)
        t = self.t

        screen.fill(BG)
        screen.blit(self.sky, (0, 0))

        # 砸中瞬间的镜头抖动
        if t >= T_IMPACT:
            amp = 12.0 * math.exp(-(t - T_IMPACT) * 5.5) * K
        else:
            amp = 0.0
        self.cxd = CX + random.uniform(-amp, amp)
        self.hz = HORIZON + random.uniform(-amp, amp)
        self.ca = math.cos(self.ang)
        self.sa = math.sin(self.ang)
        self.foc = FOCAL
        self.tilt = TILT

        cxd, hz = self.cxd, self.hz
        ca, sa = self.ca, self.sa
        foc, tilt, cd = self.foc, self.tilt, CAM_DIST
        W, H = WIDTH, HEIGHT
        buckets = self.buckets
        for b in buckets:
            b.clear()
        spr = self.sprites

        # ---------- 地面：星尘 + 同心星环 ----------
        for (x, y, z, si, ci, app, ph) in self.ground:
            u = (t - app) / 0.9
            if u <= 0.0:
                continue
            if u > 1.0:
                u = 1.0
            rx = x * ca + z * sa
            rz = -x * sa + z * ca
            d = rz + cd
            if d < 60.0:
                continue
            s = foc / d
            sx = cxd + rx * s
            sy = hz - y * s + (cd - d) * tilt
            if sx < -10 or sx > W + 10 or sy < -10 or sy > H + 10:
                continue
            tw = 0.84 + 0.16 * math.sin(t * 1.4 + ph)
            a = u * tw
            lv = 0 if a < 0.45 else (1 if a < 0.80 else 2)
            buckets[(ci * 3 + si) * 3 + lv].append((spr[(ci * 3 + si) * 3 + lv], (sx, sy)))

        # ---------- 树：螺旋光带 + 浮尘 ----------
        for (x, y, z, si, ci, app, dur, r, th, r0, ph) in self.tree:
            u = (t - app) / dur
            if u <= 0.0:
                continue
            if u > 1.0:
                u = 1.0
            e = 1.0 - (1.0 - u) ** 2.2
            yy = y * e
            aa = th + (1.0 - e) * TWIST + 0.10 * math.sin(t * 1.7 + ph)
            rr = r + (r0 - r) * (1.0 - e) * (1.0 - e)
            px = math.cos(aa) * rr
            pz = math.sin(aa) * rr
            rx = px * ca + pz * sa
            rz = -px * sa + pz * ca
            d = rz + cd
            if d < 60.0:
                continue
            s = foc / d
            sx = cxd + rx * s
            sy = hz - yy * s + (cd - d) * tilt
            if sx < -10 or sx > W + 10 or sy < -10 or sy > H + 10:
                continue
            a = u / 0.30 if u < 0.30 else 1.0
            a *= 0.84 + 0.16 * math.sin(t * 2.3 + ph * 3.0)
            lv = 0 if a < 0.45 else (1 if a < 0.80 else 2)
            idx = (ci * 3 + si) * 3 + lv
            buckets[idx].append((spr[idx], (sx, sy)))

        # ---------- 花瓣 ----------
        for p in self.petals:
            if t < p[7]:
                continue
            tt = t - p[7]
            px = p[0] + math.sin(tt * 1.1 + p[5]) * p[4]
            pz = p[2] + math.cos(tt * 0.9 + p[5]) * p[4] * 0.7
            rx = px * ca + pz * sa
            rz = -px * sa + pz * ca
            d = rz + cd
            if d < 60.0:
                continue
            s = foc / d
            sx = cxd + rx * s
            sy = hz - p[1] * s + (cd - d) * tilt
            if sx < -10 or sx > W + 10 or sy < -10 or sy > H + 10:
                continue
            idx = (7 * 3 + p[6]) * 3 + 1
            buckets[idx].append((spr[idx], (sx, sy)))

        # ---------- 冲击波：球状迸裂 + 地面涟漪 ----------
        if t >= T_IMPACT:
            q = t - T_IMPACT
            fade = math.exp(-q * 1.6)
            if fade > 0.04:
                rad = 26.0 + q * 460.0
                lv = 2 if fade > 0.60 else (1 if fade > 0.28 else 0)
                idx = (2 * 3 + 1) * 3 + lv
                for (ux, uy, uz, kk) in self.burst:
                    rr = rad * kk
                    p3 = self.proj(ux * rr, TR_H + uy * rr, uz * rr)
                    if not p3:
                        continue
                    sx, sy = p3[0], p3[1]
                    if sx < -10 or sx > W + 10 or sy < -10 or sy > H + 10:
                        continue
                    buckets[idx].append((spr[idx], (sx, sy)))

            rad2 = 60.0 + q * 760.0
            fade2 = math.exp(-q * 1.1) * 0.85
            if fade2 > 0.05:
                n = 210
                lv = 2 if fade2 > 0.55 else (1 if fade2 > 0.22 else 0)
                idx = (7 * 3 + 1) * 3 + lv
                for i in range(n):
                    a2 = i / float(n) * 2.0 * math.pi - q * 0.5
                    p3 = self.proj(math.cos(a2) * rad2, -2.0, math.sin(a2) * rad2)
                    if not p3:
                        continue
                    sx, sy = p3[0], p3[1]
                    if sx < -10 or sx > W + 10 or sy < -10 or sy > H + 10:
                        continue
                    buckets[idx].append((spr[idx], (sx, sy)))

        # ---------- 火星 ----------
        for sp in self.sparks:
            p3 = self.proj(sp[0], sp[1], sp[2])
            if not p3:
                continue
            sx, sy = p3[0], p3[1]
            if sx < -10 or sx > W + 10 or sy < -10 or sy > H + 10:
                continue
            life = max(0.0, sp[8] / max(0.001, sp[9]))
            a = 0.35 + life * 0.65
            lv = 0 if a < 0.45 else (1 if a < 0.80 else 2)
            idx = (sp[7] * 3 + sp[6]) * 3 + lv
            buckets[idx].append((spr[idx], (sx, sy)))

        for b in buckets:
            if b:
                screen.blits(b, doreturn=False)

        # ---------- 树身内部辉光：让整棵树有体积感 ----------
        if t > 1.5:
            grow = min(1.0, (t - 1.5) / 1.5)
            gw = int(TR_R * 3.0 * K * (0.55 + 0.45 * grow))
            gh = int(TR_H * 1.25 * K * (0.55 + 0.45 * grow))
            if gw > 2 and gh > 2:
                lvl = 0 if grow < 0.55 else 1
                g = pygame.transform.smoothscale(self.glows[lvl], (gw, gh))
                screen.blit(g, (cxd - gw / 2.0, hz - TR_H * 0.52 * K - gh / 2.0),
                            special_flags=pygame.BLEND_ADD)

        # ---------- 泛光 ----------
        if BLOOM:
            bw, bh = max(2, W // 4), max(2, H // 4)
            small = pygame.transform.smoothscale(screen, (bw, bh))
            small.fill((80, 80, 80), special_flags=pygame.BLEND_RGB_MULT)
            screen.blit(pygame.transform.smoothscale(small, (W, H)), (0, 0),
                        special_flags=pygame.BLEND_ADD)

        # ---------- 流星 ----------
        if T_METEOR <= t <= T_IMPACT:
            p = (t - T_METEOR) / (T_IMPACT - T_METEOR)
            head = None
            for k in range(11):
                pp = p - k * 0.035
                if pp <= 0.0:
                    break
                e2 = pp * pp
                mx = 760.0 * (1.0 - e2)
                my = 1500.0 + (TR_H - 1500.0) * e2
                mz = -700.0 * (1.0 - e2)
                p3 = self.proj(mx, my, mz)
                if not p3:
                    continue
                if head is None:
                    head = p3
                if k == 0:
                    continue
                f2 = 1.0 - k / 11.0
                lv = 2 if f2 > 0.70 else (1 if f2 > 0.40 else 0)
                idx = (0 * 3 + 1) * 3 + lv
                screen.blits([(spr[idx], (p3[0], p3[1]))], doreturn=False)

            if head:
                gsz = int(150 * K)
                g = pygame.transform.smoothscale(self.glows[2], (gsz, gsz))
                screen.blit(g, (head[0] - gsz / 2, head[1] - gsz / 2), special_flags=pygame.BLEND_ADD)
                ssz = int(46 * K)
                star = pygame.transform.rotozoom(self.star_base, -self.star_rot * 180.0, ssz / 96.0)
                screen.blit(star, (head[0] - star.get_width() / 2, head[1] - star.get_height() / 2))

        # ---------- 树顶的星 ----------
        if t >= T_IMPACT:
            q = t - T_IMPACT
            p3 = self.proj(0.0, TR_H + 4.0, 0.0)
            if p3:
                pulse = 1.0 + 0.55 * math.exp(-q * 2.6) + 0.10 * math.sin(t * 2.1)
                gsz = int(230 * K * pulse)
                g = pygame.transform.smoothscale(self.glows[3], (gsz, gsz))
                screen.blit(g, (p3[0] - gsz / 2, p3[1] - gsz / 2), special_flags=pygame.BLEND_ADD)
                ssz = int(62 * K * (1.0 + 0.10 * math.sin(t * 2.1)))
                star = pygame.transform.rotozoom(self.star_base, -self.star_rot * 180.0, ssz / 96.0)
                screen.blit(star, (p3[0] - star.get_width() / 2, p3[1] - star.get_height() / 2))

        # ---------- 白光 ----------
        if t >= T_IMPACT:
            q = t - T_IMPACT
            fa = math.exp(-q * 9.0) * 0.45
            if fa > 0.01:
                self.flash_surf.fill((int(255 * fa), int(222 * fa), int(238 * fa), 255))
                screen.blit(self.flash_surf, (0, 0), special_flags=pygame.BLEND_ADD)

            fa2 = math.exp(-q * 3.2)                  # 树尖爆开的柔光
            if fa2 > 0.04:
                p3 = self.proj(0.0, TR_H, 0.0)
                if p3:
                    gsz = int((760 + 820 * min(1.0, q * 2.2)) * K)
                    lvl = 3 if fa2 > 0.55 else (2 if fa2 > 0.30 else (1 if fa2 > 0.12 else 0))
                    g = pygame.transform.smoothscale(self.glows[lvl], (gsz, gsz))
                    screen.blit(g, (p3[0] - gsz / 2.0, p3[1] - gsz / 2.0),
                                special_flags=pygame.BLEND_ADD)

        # ---------- 操作提示 ----------
        if t < 9.0:
            if t < 6.5:
                alpha = 210
            else:
                alpha = max(0, int(210 * (9.0 - t) / 2.5))
            if alpha > 0:
                hint = self.hint.copy()
                hint.fill((255, 255, 255, alpha), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(hint, ((W - hint.get_width()) / 2, H - 34))


# ============================== 主程序 ==============================
def main():
    pygame.init()
    pygame.display.set_caption("樱花螺旋树 · Cherry Blossom Spiral Tree")
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode((BASE_W, BASE_H), flags)
    clock = pygame.time.Clock()
    scene = Scene(*screen.get_size())

    fullscreen = False
    dragging = False
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                if not fullscreen:
                    screen = pygame.display.set_mode((event.w, event.h), flags)
                    scene.resize(*screen.get_size())
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_r):
                    scene.restart()
                elif event.key == pygame.K_f:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((BASE_W, BASE_H), flags)
                    scene.resize(*screen.get_size())
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                dragging = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                scene.ang += event.rel[0] * 0.007
                scene.spin_vel = event.rel[0] * 0.007 * FPS * 0.5
            elif event.type == pygame.MOUSEWHEEL:
                scene.spin_vel -= event.y * 0.6

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            scene.ang -= 1.4 * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            scene.ang += 1.4 * dt

        scene.frame(dt, screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()