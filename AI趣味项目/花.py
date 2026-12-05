# -*- coding: utf-8 -*-
"""
水晶玫瑰 · Crystal Rose
======================
深空里一朵冰晶玫瑰：半透明的晶体花瓣逐层叠压，边缘泛着冷光，
外圈一道倾斜的光环缓缓旋转，碎晶在周围漂浮。

运行:
    pip install pygame-ce
    python crystal_rose.py

操作:
    鼠标拖动   手动旋转视角
    空格       复位
    F          全屏
    ESC        退出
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
SCALE = 800.0         # 模型单位 -> 像素
CAM_DIST = 3.4        # 相机距离
HEAD_TILT = math.radians(68.0)   # 花头朝镜头倾斜的角度
BLOOM_Z = 0.60        # 花头在屏幕上的高度
BLOOM = 1.0           # 泛光强度，0 = 关闭
SEED = 12

C_DEEP = (14, 26, 78)
C_MID = (58, 116, 235)
C_TIP = (168, 220, 255)
C_RIM = (96, 152, 242)
C_EDGE = (214, 236, 255)

LIGHT = (-0.36, -0.52, 0.78)     # 视角空间里的光方向（指向光源）

W, H = BASE_W, BASE_H
CX, CY = BASE_W / 2.0, BASE_H / 2.0

# ============================== 向量 ==============================
def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])

def vmul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)

def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]

def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])

def vnorm(a):
    l = math.sqrt(vdot(a, a))
    if l < 1e-9:
        return (0.0, 0.0, 1.0)
    return (a[0] / l, a[1] / l, a[2] / l)

def lerp3(c1, c2, t):
    return (c1[0] + (c2[0] - c1[0]) * t,
            c1[1] + (c2[1] - c1[1]) * t,
            c1[2] + (c2[2] - c1[2]) * t)

def clamp(v, a, b):
    return a if v < a else (b if v > b else v)

def head_rot(p):
    """把花头从 +Z 轴转向镜头（-Y 方向），并抬到 BLOOM_Z 高度"""
    ca, sa = math.cos(HEAD_TILT), math.sin(HEAD_TILT)
    return (p[0], p[1] * ca - p[2] * sa, p[1] * sa + p[2] * ca + BLOOM_Z)

# ============================== 建模 ==============================
def make_petal(phi, r0, h0, L, Wd, tilt, kap, cup, twist, tone):
    """一片花瓣。返回 (verts, quads, outline)"""
    nu, nv = 6, 4
    u = (math.cos(phi), math.sin(phi), 0.0)
    side = (-math.sin(phi), math.cos(phi), 0.0)
    up = (0.0, 0.0, 1.0)
    d = vadd(vmul(u, math.sin(tilt)), vmul(up, math.cos(tilt)))
    n = vnorm(vcross(d, side))
    base = vadd(vmul(u, r0), (0.0, 0.0, h0))

    verts = []
    for j in range(nu + 1):
        s = j / float(nu)
        wid = Wd * (math.sin(math.pi * (0.12 + 0.88 * s)) ** 0.50)
        if abs(kap) > 1e-4:
            dy = math.sin(kap * s * L) / kap
            dz = (1.0 - math.cos(kap * s * L)) / kap
        else:
            dy, dz = s * L, 0.0
        for i in range(nv + 1):
            t = -1.0 + 2.0 * i / nv
            x = t * wid
            z = cup * (t * t) * wid + dz
            ca, sa = math.cos(twist * s), math.sin(twist * s)
            xr, zr = x * ca - z * sa, x * sa + z * ca
            p = (base[0] + side[0] * xr + d[0] * dy + n[0] * zr,
                 base[1] + side[1] * xr + d[1] * dy + n[1] * zr,
                 base[2] + side[2] * xr + d[2] * dy + n[2] * zr)
            verts.append(head_rot(p))

    quads = []
    row = nv + 1
    for j in range(nu):
        s = (j + 0.5) / float(nu)
        c0 = lerp3(C_DEEP, C_MID, clamp(s * 1.30, 0.0, 1.0))
        c0 = lerp3(c0, C_TIP, clamp((s - 0.44) * 1.7, 0.0, 1.0) * 0.60)
        c0 = lerp3(c0, tone, 0.18)
        a = int(128 + 78 * s)
        f = random.uniform(0.80, 1.22)
        for i in range(nv):
            i0 = j * row + i
            quads.append((i0, i0 + 1, i0 + row + 1, i0 + row, c0, a, f))

    outline = []
    for j in range(nu + 1):
        outline.append(j * row)
    for i in range(1, row):
        outline.append(nu * row + i)
    for j in range(nu - 1, -1, -1):
        outline.append(j * row + nv)
    for i in range(nv - 1, 0, -1):
        outline.append(i)
    veins = []
    for i in (1, 2, 3):
        veins.append([j * row + i for j in range(nu + 1)])
    return verts, quads, outline, veins

def make_leaf(az, z0, L, Wd):
    # 叶片朝外下方伸出，叶面含竖直轴 -> 正面可见
    ca, sa = math.cos(az), math.sin(az)
    d = vnorm((ca * 0.95, 0.0, sa * 0.95 - 0.38))     # 叶片长轴：朝外下方
    dz = d[2]
    side = vnorm((-d[0] * dz, -d[1] * dz, 1.0 - d[2] * dz))   # 叶宽：垂直于长轴的竖直方向
    n = vnorm(vcross(d, side))                        # 叶面法线（朝镜头）
    base = (0.0, 0.0, z0)
    verts, quads = [], []
    nu, nv = 6, 3
    for j in range(nu + 1):
        s = j / float(nu)
        wid = Wd * (math.sin(math.pi * (0.04 + 0.96 * s)) ** 0.55)
        for i in range(nv + 1):
            t = -1.0 + 2.0 * i / nv
            x = t * wid
            y = s * L
            bend = -0.16 * (t * t) * wid + 0.05 * math.sin(s * 2.8)
            verts.append((base[0] + d[0] * y + side[0] * x + n[0] * bend,
                          base[1] + d[1] * y + side[1] * x + n[1] * bend,
                          base[2] + d[2] * y + side[2] * x + n[2] * bend))
    row = nv + 1
    for j in range(nu):
        s = (j + 0.5) / nu
        c0 = lerp3((16, 46, 112), (86, 166, 246), s)
        f = random.uniform(0.86, 1.14)
        for i in range(nv):
            i0 = j * row + i
            quads.append((i0, i0 + 1, i0 + row + 1, i0 + row, c0, 250, f))
    outline = []
    for j in range(nu + 1):
        outline.append(j * row)
    for i in range(1, row):
        outline.append(nu * row + i)
    for j in range(nu - 1, -1, -1):
        outline.append(j * row + nv)
    for i in range(nv - 1, 0, -1):
        outline.append(i)
    veins = [[j * row + nv // 2 for j in range(nu + 1)]]
    return verts, quads, outline, veins

def build_scene():
    random.seed(SEED)
    objs = []

    # ---------------- 花瓣 ----------------
    N = 30
    golden = math.radians(137.508)
    for i in range(N):
        k = i / float(N - 1)
        phi = i * golden + random.uniform(-0.04, 0.04)
        r0 = 0.02 + 0.20 * k ** 1.5
        h0 = 0.02 + 0.27 * (1.0 - k) ** 1.7
        L = 0.30 + 0.56 * k ** 0.95
        Wd = 0.15 + 0.26 * k ** 1.05
        tilt = math.radians(12.0 + 76.0 * k ** 0.85)
        kap = 2.0 - 3.2 * k
        cup = 0.42 + 0.80 * (1.0 - k)
        twist = math.radians(-16.0 + 34.0 * k)
        tone = lerp3((110, 146, 236), (190, 218, 255), random.random())
        v, q, o, vn = make_petal(phi, r0, h0, L, Wd, tilt, kap, cup, twist, tone)
        objs.append({"verts": v, "quads": q, "outline": o, "veins": vn, "kind": "petal"})

    # ---------------- 叶片 ----------------
    for idx, (az, z0, ln) in enumerate(((math.radians(32), -0.62, 0.50),
                                       (math.radians(202), -0.90, 0.40))):
        v, q, o, vn = make_leaf(az, z0, ln, 0.155)
        objs.append({"verts": v, "quads": q, "outline": o, "veins": vn, "kind": "leaf"})

    # ---------------- 碎晶 ----------------
    for i in range(9):
        ang = random.uniform(0, 6.283)
        while abs(math.cos(ang)) < 0.36:
            ang = random.uniform(0, 6.283)
        objs.append({"shard": (ang,
                               random.uniform(1.05, 1.85),
                               BLOOM_Z + random.uniform(-0.55, 0.88),
                               random.uniform(0.026, 0.050),
                               random.uniform(-1.0, 1.0)),
                     "verts": [], "quads": [], "outline": None, "veins": None, "kind": "shard"})
    return objs

def shard_geom(size):
    s = size
    verts = [(s, 0, 0), (-s * 0.6, s * 0.45, 0), (-s * 0.6, -s * 0.45, 0),
             (0, 0, s * 1.8), (0, 0, -s * 1.8), (0, s * 0.75, 0), (0, -s * 0.75, 0)]
    faces = [(0, 5, 3), (0, 3, 6), (0, 6, 4), (0, 4, 5),
             (1, 3, 5), (1, 5, 4), (1, 4, 3),
             (2, 6, 3), (2, 3, 4), (2, 4, 6)]
    quads = [(f[0], f[1], f[2], f[2], lerp3(C_MID, C_TIP, 0.65), 245,
              random.uniform(0.80, 1.20)) for f in faces]
    return verts, quads

# ============================== 背景 ==============================
def make_sky(w, h):
    sky = pygame.Surface((w, h))
    top, bot = (4, 6, 16), (12, 16, 42)
    for y in range(h):
        k = (y / float(max(1, h - 1))) ** 1.4
        sky.fill((int(top[0] + (bot[0] - top[0]) * k),
                  int(top[1] + (bot[1] - top[1]) * k),
                  int(top[2] + (bot[2] - top[2]) * k)), (0, y, w, 1))

    neb = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(90):
        rad = random.randint(int(60 * w / 1200.0), int(300 * w / 1200.0))
        pygame.draw.circle(neb, (40, 60, 140, 4),
                           (int(random.uniform(0, w)), int(random.uniform(h * 0.10, h))), rad)
    for _ in range(30):
        pygame.draw.circle(neb, (58, 28, 108, 5),
                           (int(random.uniform(0, w)), int(random.uniform(0, h * 0.85))),
                           random.randint(40, 160))
    sky.blit(neb, (0, 0))

    planet = pygame.Surface((w, h), pygame.SRCALPHA)
    px, py, pr = int(w * 0.12), int(h * 1.55), int(h * 0.85)
    for i in range(50):
        rr = int(pr * (1.0 - i / 50.0))
        pygame.draw.circle(planet, (70, 110, 210, int(1 + 14 * (i / 50.0) ** 2)), (px, py), rr)
    pygame.draw.circle(planet, (150, 200, 255, 18), (px, py), pr, 2)
    sky.blit(planet, (0, 0))

    star = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(260):
        x, y = random.uniform(0, w), random.uniform(0, h)
        if random.random() < 0.12:
            r, a = random.choice((2, 3)), random.randint(150, 240)
        else:
            r, a = random.choice((1, 1, 2)), random.randint(40, 150)
        star.fill((200, 220, 255, a), (int(x), int(y), r, r))
    sky.blit(star, (0, 0))
    return sky

def make_vignette(w, h):
    small = pygame.Surface((40, 40), pygame.SRCALPHA)
    for y in range(40):
        for x in range(40):
            dx = (x - 19.5) / 19.5
            dy = (y - 19.5) / 19.5
            r = math.sqrt(dx * dx + dy * dy) / 1.414
            a = int(clamp((r - 0.42) / 0.58, 0.0, 1.0) ** 2 * 120)
            small.set_at((x, y), (2, 4, 12, a))
    return pygame.transform.smoothscale(small, (w, h))

def make_glow(size=256, k=1.0):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    for i in range(48, 0, -1):
        rad = int(c * i / 48.0)
        f = ((48 - i) / 48.0) ** 2.4
        pygame.draw.circle(surf, (min(255, int(130 * f * k)),
                                  min(255, int(185 * f * k)),
                                  min(255, int(255 * f * k)), 255), (c, c), rad)
    return surf

# ============================== 场景 ==============================
class Scene(object):
    def __init__(self, w, h):
        global W, H, CX, CY
        W, H = max(480, int(w)), max(360, int(h))
        CX, CY = W / 2.0, H * 0.53
        self.sky = make_sky(W, H)
        self.objects = build_scene()
        self.scratch = pygame.Surface((W, H), pygame.SRCALPHA)
        self.glow = make_glow(256)
        self.glow2 = make_glow(256, 0.33)
        self.t = 0.0
        self.yaw = 0.0
        self.pitch = 0.0
        self.drag = False
        self.spin = 0.0
        self.font = pygame.font.SysFont(None, 18)
        self.hint = self.font.render("DRAG rotate   SPACE reset   F fullscreen   ESC quit",
                                     True, (150, 182, 238))
        self.hint_t = 0.0
        self.vignette = make_vignette(W, H)
        self.stem = self.build_stem()

    def build_stem(self):
        pts = []
        n = 18
        for i in range(n):
            s = i / float(n - 1)
            z = 0.50 - 1.52 * s
            x = 0.15 * (s ** 1.5) * math.sin(s * 1.9)
            y = 0.05 * math.sin(s * 2.4) * (1.0 - s)
            pts.append((x, y, z, 0.046 * (1.0 - 0.62 * s) + 0.010))
        return pts

    def reset(self):
        self.t = 0.0
        self.yaw = 0.0
        self.spin = 0.0

    # ---------------- 投影 ----------------
    def project(self, p, ca, sa, cb, sb):
        x1 = p[0] * ca - p[1] * sa
        y1 = p[0] * sa + p[1] * ca
        z1 = p[2]
        y2 = y1 * cb - z1 * sb
        z2 = y1 * sb + z1 * cb
        d = y2 + CAM_DIST
        if d < 0.35:
            d = 0.35
        s = SCALE / d
        return (CX + x1 * s, CY - z2 * s, d)

    def draw(self, dt, screen):
        self.t += dt
        self.yaw += self.spin * dt
        self.spin *= math.pow(0.03, dt)
        if abs(self.spin) < 0.02:
            self.spin = 0.0

        t = self.t
        screen.blit(self.sky, (0, 0))

        yaw = self.yaw + 0.40 * math.sin(t * 0.26)
        pitch = self.pitch + 0.10 + 0.045 * math.sin(t * 0.23 + 1.1)
        ca, sa = math.cos(yaw), math.sin(yaw)
        cb, sb = math.cos(pitch), math.sin(pitch)
        bob = 0.018 * math.sin(t * 0.9)
        hx, hy, hz = vnorm((LIGHT[0], LIGHT[1] - 1.0, LIGHT[2]))

        # 底部托光
        gsz = int(640 * W / 1200.0)
        g = pygame.transform.smoothscale(self.glow, (gsz, int(gsz * 0.34)))
        base = self.project((0.0, 0.0, -1.02), ca, sa, cb, sb)
        screen.blit(g, (base[0] - g.get_width() / 2, base[1] - g.get_height() / 2),
                    special_flags=pygame.BLEND_ADD)

        self.draw_stem(screen, ca, sa, cb, sb, bob)

        items = []
        for ob in self.objects:
            if ob["kind"] == "shard":
                ang, rad, hz, size, spin = ob["shard"]
                a = ang + t * (0.20 + spin * 0.10)
                cx, cy = math.cos(a) * rad, math.sin(a) * rad
                zz = hz + 0.04 * math.sin(t * 1.3 + ang) + bob
                verts, quads = shard_geom(size)
                rot = a * 0.7 + t * spin
                cr, sr = math.cos(rot), math.sin(rot)
                verts = [(v[0] * cr - v[1] * sr + cx,
                          v[0] * sr + v[1] * cr + cy,
                          v[2] + zz) for v in verts]
            else:
                verts = [(v[0], v[1], v[2] + bob) for v in ob["verts"]]
                quads = ob["quads"]

            proj = [self.project(v, ca, sa, cb, sb) for v in verts]
            faces = []
            dsum = 0.0
            for (i0, i1, i2, i3, c0, alpha, facet) in quads:
                p0, p1, p2, p3 = proj[i0], proj[i1], proj[i2], proj[i3]
                dsum += p0[2] + p2[2]
                nrm = vnorm(vcross(
                    (verts[i1][0] - verts[i0][0], verts[i1][1] - verts[i0][1], verts[i1][2] - verts[i0][2]),
                    (verts[i3][0] - verts[i0][0], verts[i3][1] - verts[i0][1], verts[i3][2] - verts[i0][2])))
                nv = (nrm[0] * ca - nrm[1] * sa, nrm[0] * sa + nrm[1] * ca, nrm[2])
                nv = (nv[0], nv[1] * cb - nv[2] * sb, nv[1] * sb + nv[2] * cb)
                lit = max(0.0, nv[0] * LIGHT[0] + nv[1] * LIGHT[1] + nv[2] * LIGHT[2])
                rim = (1.0 - abs(nv[1])) ** 2.0
                spec = max(0.0, nv[0] * hx + nv[1] * hy + nv[2] * hz) ** 26
                b = (0.20 + 1.02 * lit + 0.14 * max(0.0, -nv[2])) * facet
                col = (c0[0] * b + C_RIM[0] * rim * 1.10 + 255 * spec,
                       c0[1] * b + C_RIM[1] * rim * 1.10 + 253 * spec,
                       c0[2] * b + C_RIM[2] * rim * 1.10 + 255 * spec)
                a2 = int(clamp(alpha * (0.62 + 0.62 * rim), 70, 255))
                poly = ((p0[0], p0[1]), (p1[0], p1[1]), (p2[0], p2[1]), (p3[0], p3[1]))
                faces.append((poly, (int(clamp(col[0], 0, 255)),
                                     int(clamp(col[1], 0, 255)),
                                     int(clamp(col[2], 0, 255)), a2)))
            if not faces:
                continue
            depth = dsum / (2.0 * len(quads))
            items.append((depth, faces, proj, ob.get("outline"), ob.get("veins")))

        items.sort(key=lambda it: -it[0])

        for depth, faces, proj, outline, veins in items:
            xs = [p[0] for p in proj]
            ys = [p[1] for p in proj]
            x0 = int(max(0, min(xs) - 2))
            y0 = int(max(0, min(ys) - 2))
            x1 = int(min(W, max(xs) + 2))
            y1 = int(min(H, max(ys) + 2))
            if x1 <= x0 or y1 <= y0:
                continue
            rect = pygame.Rect(x0, y0, x1 - x0, y1 - y0)
            self.scratch.fill((0, 0, 0, 0), rect)
            for poly, col in faces:
                pygame.draw.polygon(self.scratch, col, poly)
            if veins:
                for vn in veins:
                    pts = [(proj[i][0], proj[i][1]) for i in vn]
                    pygame.draw.lines(self.scratch, (C_EDGE[0], C_EDGE[1], C_EDGE[2], 55),
                                      False, pts, 1)
            if outline:
                n = len(outline)
                for i in range(n):
                    a = proj[outline[i]]
                    b = proj[outline[(i + 1) % n]]
                    pygame.draw.line(self.scratch, (C_EDGE[0], C_EDGE[1], C_EDGE[2], 130),
                                     (a[0], a[1]), (b[0], b[1]), 1)
            screen.blit(self.scratch, rect.topleft, rect)

        self.draw_ring(screen, t, ca, sa, cb, sb)

        if BLOOM > 0:
            bw, bh = max(2, W // 4), max(2, H // 4)
            small = pygame.transform.smoothscale(screen, (bw, bh))
            small.fill((int(74 * BLOOM),) * 3, special_flags=pygame.BLEND_RGB_MULT)
            screen.blit(pygame.transform.smoothscale(small, (W, H)), (0, 0),
                        special_flags=pygame.BLEND_ADD)

        cg = int(360 * W / 1200.0)
        g = pygame.transform.smoothscale(self.glow2, (cg, cg))
        c = self.project((0.0, -0.15, BLOOM_Z + 0.05 + bob), ca, sa, cb, sb)
        screen.blit(g, (c[0] - cg / 2, c[1] - cg / 2), special_flags=pygame.BLEND_ADD)

        screen.blit(self.vignette, (0, 0))

        self.hint_t += dt
        fa = clamp(1.0 - (self.hint_t - 7.0) / 2.0, 0.0, 1.0)
        if fa > 0.02:
            hsurf = self.hint.copy()
            hsurf.fill((255, 255, 255, int(235 * fa)), None, pygame.BLEND_RGBA_MULT)
            screen.blit(hsurf, ((W - hsurf.get_width()) / 2, H - 32))

    def draw_stem(self, screen, ca, sa, cb, sb, bob):
        pts = [self.project((p[0], p[1], p[2] + bob), ca, sa, cb, sb) for p in self.stem]
        left, right = [], []
        for i, p in enumerate(pts):
            w = self.stem[i][3]
            ww = max(1.5, w * SCALE / p[2])
            if i == 0:
                dx, dy = pts[1][0] - p[0], pts[1][1] - p[1]
            elif i == len(pts) - 1:
                dx, dy = p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            l = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / l, dx / l
            left.append((p[0] + nx * ww, p[1] + ny * ww))
            right.append((p[0] - nx * ww, p[1] - ny * ww))
        poly = left + right[::-1]
        pygame.draw.polygon(screen, (72, 118, 198), poly)
        pygame.draw.lines(screen, (170, 212, 255), False, left, 1)
        pygame.draw.lines(screen, (86, 134, 210), False, right, 1)

    def draw_ring(self, screen, t, ca, sa, cb, sb):
        layer = pygame.Surface((W, H), pygame.SRCALPHA)
        n = 96
        tiltx = 0.52 + 0.08 * math.sin(t * 0.4)
        rad = 1.10 + 0.02 * math.sin(t * 0.6)
        pts = []
        for i in range(n + 1):
            a = i / float(n) * 2.0 * math.pi + t * 0.45
            x = math.cos(a) * rad
            y = math.sin(a) * rad * math.cos(tiltx)
            z = math.sin(a) * rad * math.sin(tiltx) + BLOOM_Z - 0.02
            p = self.project((x, y, z), ca, sa, cb, sb)
            pts.append((p[0], p[1]))
        for i in range(n):
            pygame.draw.line(layer, (66, 116, 232, 90), pts[i], pts[i + 1], 3)
            pygame.draw.line(layer, (205, 232, 255, 205), pts[i], pts[i + 1], 1)
        screen.blit(layer, (0, 0), special_flags=pygame.BLEND_ADD)

# ============================== 主程序 ==============================
def main():
    pygame.init()
    pygame.display.set_caption("水晶玫瑰 · Crystal Rose")
    flags = pygame.RESIZABLE
    screen = pygame.display.set_mode((BASE_W, BASE_H), flags)
    clock = pygame.time.Clock()
    scene = Scene(BASE_W, BASE_H)

    running = True
    full = False
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.VIDEORESIZE:
                if not full:
                    screen = pygame.display.set_mode((e.w, e.h), flags)
                    scene = Scene(e.w, e.h)
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif e.key == pygame.K_SPACE:
                    scene.reset()
                elif e.key == pygame.K_f:
                    full = not full
                    size = (0, 0) if full else (BASE_W, BASE_H)
                    screen = pygame.display.set_mode(size, pygame.FULLSCREEN if full else flags)
                    scene = Scene(*screen.get_size())
            elif e.type == pygame.MOUSEBUTTONDOWN:
                scene.drag = True
            elif e.type == pygame.MOUSEBUTTONUP:
                scene.drag = False
            elif e.type == pygame.MOUSEMOTION and scene.drag:
                scene.yaw += e.rel[0] * 0.01
                scene.pitch = clamp(scene.pitch - e.rel[1] * 0.004, -0.5, 0.7)
                scene.spin = e.rel[0] * 0.3
        scene.draw(dt, screen)
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()