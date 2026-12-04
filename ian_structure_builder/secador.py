# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, metros, opcao, textura

NOME = "Secador"
ICONE = 'OUTLINER_OB_FORCE_FIELD'


class SB_SecadorMedidas(PropertyGroup):
    fornalha: opcao("Fornalha e chaminé", True)
    altura_chamine: metros("Altura da chaminé", 12.5, 4.0, 25.0)
    gaiola: opcao("Gaiola na escada", True)

    tam_textura: textura(1.5)


GRUPOS = (
    ("fornalha", "altura_chamine", "gaiola"),
    ("tam_textura",),
)


def montar(context, med):
    H = 14.0          # altura do corpo (as outras peças usam como base)
    pecas = Pecas()
    solido, caixa, barra = pecas.solido, pecas.caixa, pecas.barra

    def ret(x1, x2, y1, y2, z):
        return [(x1, y1, z), (x2, y1, z), (x2, y2, z), (x1, y2, z)]

    def circulo_x(x, y, z, r, lados=20):
        return [(x, y + r * math.cos(2 * math.pi * i / lados),
                 z + r * math.sin(2 * math.pi * i / lados))
                for i in range(lados)]

    def circulo_z(x, y, z, r, lados=14):
        return [(x + r * math.cos(2 * math.pi * i / lados),
                 y + r * math.sin(2 * math.pi * i / lados), z)
                for i in range(lados)]

    # ---------- CORPO DA FRENTE (com degraus nas laterais) ----------
    FX1, FX2 = -2.4, -0.6
    degraus = [(0, 2.35), (5.2, 2.35), (6.0, 2.1), (8.5, 2.1),
               (9.5, 1.85), (11.9, 1.85), (12.9, 1.6), (H, 1.6)]

    contorno = [(y, z) for z, y in degraus] + [(-y, z) for z, y in reversed(degraus)]
    solido("Torre", [(FX1, y, z) for y, z in contorno],
                    [(FX2, y, z) for y, z in contorno])

    def meia_largura(z):
        for (z1, w1), (z2, w2) in zip(degraus, degraus[1:]):
            if z1 <= z <= z2:
                return w1 + (w2 - w1) * (z - z1) / (z2 - z1)
        return degraus[-1][1]

    # ---------- CORPO DE TRÁS ----------
    TX1, TX2, TY = 0.6, 2.2, 1.6
    perfil_tras = [(TX1, 0), (TX2, 0), (TX2, 13.0), (1.75, H), (TX1, H)]
    solido("Torre", [(x, -TY, z) for x, z in perfil_tras],
                    [(x, TY, z) for x, z in perfil_tras])

    # ---------- FAIXAS DAS CHAPAS ----------
    alturas = sorted({round(0.9 * i, 2) for i in range(1, 16)} |
                     {z for z, w in degraus[1:]})
    for z in alturas:
        w = meia_largura(z)
        for s in (-1, 1):
            barra("Frisos", (FX1, s * w, z), (FX2, s * w, z), 0.06)
        barra("Frisos", (FX1, -w, z), (FX1, w, z), 0.06)

    for z in [0.9 * i for i in range(1, 15)] + [13.0]:
        xb = TX2 if z <= 13.0 else TX2 - 0.45 * (z - 13.0)
        for s in (-1, 1):
            barra("Frisos", (TX1, s * TY, z), (xb, s * TY, z), 0.06)
        barra("Frisos", (xb, -TY, z), (xb, TY, z), 0.06)

    for s in (-1, 1):
        for x in (FX1, FX2):
            for (z1, w1), (z2, w2) in zip(degraus, degraus[1:]):
                barra("Frisos", (x, s * w1, z1), (x, s * w2, z2), 0.07)
        barra("Frisos", (TX1, s * TY, 0), (TX1, s * TY, H), 0.07)
        barra("Frisos", (TX2, s * TY, 0), (TX2, s * TY, 13.0), 0.07)
        barra("Frisos", (TX2, s * TY, 13.0), (1.75, s * TY, H), 0.07)

    # ---------- MEIO LISO ----------
    caixa("Venezianas", FX2, TX1, -1.45, 1.45, 2.2, H)

    # ---------- FUNIL EMBAIXO ----------
    funil = [(FX2, 2.2), (TX1, 2.2), (0.15, 0.77), (-0.15, 0.77)]
    solido("Detalhes", [(x, -1.3, z) for x, z in funil],
                       [(x, 1.3, z) for x, z in funil])

    # saída do funil
    caixa("Plataforma", -0.17, 0.17, -1.33, 1.33, 0.48, 0.77)
    caixa("Plataforma", -0.11, 0.11, -1.31, 1.31, 0.2, 0.48)

    # ---------- TELHADO ----------
    solido("Telhado", ret(FX1, 1.75, -1.6, 1.6, H),
                      ret(-1.65, 1.45, -1.4, 1.4, H + 0.35))
    caixa("Telhado", -1.65, 1.45, -1.4, 1.4, H + 0.35, H + 0.85)
    solido("Telhado", ret(-1.65, 1.45, -1.4, 1.4, H + 0.85),
                      ret(-0.35, 0.15, -0.3, 0.3, H + 2.25))
    solido("Telhado", ret(-0.35, 0.15, -0.3, 0.3, H + 2.25),
                      ret(-0.22, 0.02, -0.15, 0.15, H + 2.45))

    for z in (H + 0.35, H + 0.85):
        for y in (-1.4, 1.4):
            barra("Frisos", (-1.65, y, z), (1.45, y, z), 0.07)
        for x in (-1.65, 1.45):
            barra("Frisos", (x, -1.4, z), (x, 1.4, z), 0.07)
    for y in (-0.7, 0, 0.7):
        barra("Frisos", (1.47, y, H + 0.35), (1.47, y, H + 0.85), 0.06)

    # tampa de inspeção no telhado
    def na_rampa(y, f, sobe):
        x = 1.45 + (0.15 - 1.45) * f
        z = H + 0.85 + 1.4 * f
        return (x + 0.73 * sobe, y, z + 0.68 * sobe)

    pts = [(-0.4, 0.25), (0.4, 0.25), (0.35, 0.55), (-0.35, 0.55)]
    solido("Telhado", [na_rampa(y, f, -0.02) for y, f in pts],
                      [na_rampa(y, f, 0.06) for y, f in pts])

    # ---------- PLATAFORMA ----------
    piso = H - 0.05
    PX1, PX2, PY = 0.3, 3.0, 2.3

    caixa("Plataforma", 1.76, PX2, -PY, PY, piso - 0.06, piso)
    for y1, y2 in ((-PY, -1.61), (1.61, PY)):
        caixa("Plataforma", PX1, 1.76, y1, y2, piso - 0.06, piso)

    lx = 1.1      # posição da escada
    trechos = [
        ((PX1, -PY), (lx - 0.32, -PY), 1),
        ((lx + 0.32, -PY), (PX2, -PY), 2),
        ((PX2, -PY), (PX2, PY), 4),
        ((PX2, PY), (PX1, PY), 3),
        ((PX1, PY), (PX1, 1.65), 1),
        ((PX1, -1.65), (PX1, -PY), 1),
    ]
    for (ax, ay), (bx, by), n in trechos:
        for alt in (0.65, 1.3):
            barra("Plataforma", (ax, ay, piso + alt), (bx, by, piso + alt))
        barra("Plataforma", (ax, ay, piso - 0.06), (bx, by, piso - 0.06), 0.1)
        for i in range(n + 1):
            x = ax + (bx - ax) * i / n
            y = ay + (by - ay) * i / n
            barra("Plataforma", (x, y, piso), (x, y, piso + 1.3))

    # apoios inclinados
    for y in (-1.5, 0, 1.5):
        barra("Plataforma", (PX2 - 0.1, y, piso - 0.08),
              (TX2, y, piso - 1.2), 0.07)
    for s in (-1, 1):
        for x in (0.75, 1.9):
            barra("Plataforma", (x, s * (PY - 0.1), piso - 0.08),
                  (x, s * TY, piso - 0.9), 0.07)

    # ---------- ESCADA ----------
    ly = -PY - 0.14
    fim = piso + 1.3

    for x in (lx - 0.25, lx + 0.25):
        barra("Escada", (x, ly, 0), (x, ly, fim), 0.05)

    z = 0.3
    while z <= piso:
        barra("Escada", (lx - 0.25, ly, z), (lx + 0.25, ly, z), 0.03)
        z += 0.28

    z = 2.5
    while z < piso - 0.5:
        for x in (lx - 0.25, lx + 0.25):
            barra("Escada", (x, ly, z), (x, -TY, z), 0.04)
        z += 1.8

    if med.gaiola:
        def aro(i, z):
            a = math.pi + math.pi * i / 10
            return (lx + 0.4 * math.cos(a), ly + 0.7 * math.sin(a), z)

        aros = [3.0 + 1.8 * i for i in range(7) if 3.0 + 1.8 * i < fim - 0.5]
        aros.append(fim)
        for z in aros:
            for i in range(10):
                barra("Escada", aro(i, z), aro(i + 1, z), 0.04)
            barra("Escada", (lx - 0.25, ly, z), aro(0, z), 0.035)
            barra("Escada", (lx + 0.25, ly, z), aro(10, z), 0.035)
        for i in (1, 3, 5, 7, 9):
            barra("Escada", aro(i, aros[0]), aro(i, fim), 0.025)

    # ---------- VENTILADORES ----------
    def tubo(nome, x1, x2, y, z, fora, dentro):
        verts, faces = pecas.setdefault(nome, ([], []))
        n, q = len(verts), 20
        for x, r in ((x1, fora), (x2, fora), (x2, dentro), (x1, dentro)):
            verts.extend(Vector(p) for p in circulo_x(x, y, z, r, q))
        for k in range(4):
            for i in range(q):
                j = (i + 1) % q
                a, b = n + k * q, n + ((k + 1) % 4) * q
                faces.append((a + i, a + j, b + j, b + i))

    zv = 11.9
    for y in (-0.73, 0.73):
        tubo("Ventiladores", TX2, TX2 + 0.25, y, zv, 0.68, 0.55)
        tubo("Ventiladores", TX2 + 0.2, TX2 + 0.85, y, zv, 0.6, 0.54)
        solido("Detalhes", circulo_x(TX2 + 0.01, y, zv, 0.55),
                           circulo_x(TX2 + 0.05, y, zv, 0.55))
        solido("Ventiladores", circulo_x(TX2 + 0.05, y, zv, 0.16),
                               circulo_x(TX2 + 0.72, y, zv, 0.16))
        for i in range(16):
            a = 2 * math.pi * i / 16
            b = a + 0.3
            barra("Ventiladores",
                  (TX2 + 0.65, y + 0.15 * math.cos(a), zv + 0.15 * math.sin(a)),
                  (TX2 + 0.65, y + 0.55 * math.cos(b), zv + 0.55 * math.sin(b)),
                  0.05)
        for dy, dz in ((0.56, 0), (0, 0.56)):
            barra("Ventiladores", (TX2 + 0.87, y - dy, zv - dz),
                  (TX2 + 0.87, y + dy, zv + dz), 0.035)

    # ---------- BASE E PORTINHAS ----------
    caixa("Base", TX1 - 0.05, TX2 + 0.2, -TY - 0.18, TY + 0.18, -0.1, 1.2)

    for s in (-1, 1):
        y1, y2 = sorted((s * 2.35, s * 2.43))
        caixa("Detalhes", -1.95, -1.1, y1, y2, 0.7, 1.4)
        y1, y2 = sorted((s * TY, s * (TY + 0.07)))
        caixa("Detalhes", 1.0, 1.8, y1, y2, 1.45, 2.0)

    # ---------- med.fornalha E CHAMINÉ ----------
    if med.fornalha:
        NX1, NX2, NY, NH = -5.6, FX1, 2.0, 3.3
        caixa("Tijolo", NX1, NX2, -NY, NY, 0, NH)
        caixa("Telhado", NX1 - 0.05, NX2, -NY - 0.05, NY + 0.05, NH, NH + 0.08)

        for i in range(5):
            x = NX1 + (NX2 - NX1) * i / 4
            for y in (-NY - 0.03, NY + 0.03):
                barra("Frisos", (x, y, 0), (x, y, NH + 0.1), 0.1)
            barra("Frisos", (x, -NY, NH + 0.11), (x, NY, NH + 0.11), 0.08)

        for z in (0.05, 1.35, NH + 0.1):
            barra("Frisos", (NX1 - 0.03, -NY, z), (NX1 - 0.03, NY, z), 0.1)
        for y in (-NY, 0, NY):
            barra("Frisos", (NX1 - 0.03, y, 0), (NX1 - 0.03, y, NH + 0.1), 0.1)
        for y in (-NY, NY):
            for z in (0.05, NH + 0.1):
                barra("Frisos", (NX1, y, z), (NX2, y, z), 0.1)

        # portinhas da frente
        for y in (-1.35, -0.45, 0.45, 1.35):
            caixa("Detalhes", NX1 - 0.07, NX1, y - 0.25, y + 0.25, 0.3, 0.75)
        for y in (-0.9, 0.35, 1.0):
            caixa("Detalhes", NX1 - 0.07, NX1, y - 0.28, y + 0.28, 1.5, 2.05)

        # janelas laterais
        for s in (-1, 1):
            y1, y2 = sorted((s * NY, s * (NY + 0.05)))
            for x in (-3.9, -3.1):
                caixa("Detalhes", x - 0.28, x + 0.28, y1, y2, 2.35, 2.9)

        cx = -4.0
        solido("Chamine", circulo_z(cx, 0, NH, 0.19),
                          circulo_z(cx, 0, med.altura_chamine, 0.17))
        solido("Chamine", circulo_z(cx, 0, NH + 0.05, 0.27),
                          circulo_z(cx, 0, NH + 0.25, 0.22))
        for dy in (-0.13, 0.13):
            barra("Chamine", (cx, dy, med.altura_chamine - 0.05),
                  (cx, dy, med.altura_chamine + 0.22), 0.03)
        solido("Chamine", circulo_z(cx, 0, med.altura_chamine + 0.2, 0.36),
                          circulo_z(cx, 0, med.altura_chamine + 0.42, 0.04))

    return pecas.criar("Secador", "Secador_", med.tam_textura, (0, 0, 16.3))
