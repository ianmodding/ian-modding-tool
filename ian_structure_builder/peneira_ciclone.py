# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, curva, metros, opcao, ret, textura

NOME = "Peneira com ciclone"
ICONE = 'FILTER'


class SB_PeneiraCicloneMedidas(PropertyGroup):
    altura_pes: metros("Altura dos pés", 1.9, 1.6, 8.0, "Altura do primeiro piso")
    escada: opcao("Escadas", True)
    base: opcao("Base de concreto", True)

    ciclone: opcao("Ciclone", True)
    distancia: metros("Distância do ciclone", 5.4, 4.8, 12.0,
                      "Do meio da peneira até o meio do ciclone")

    tam_textura: textura(1.0)


GRUPOS = (
    ("altura_pes", "escada", "base"),
    ("ciclone", "distancia"),
    ("tam_textura",),
)


def montar(context, med):
    Z1 = med.altura_pes       # primeiro piso
    Z2 = Z1 + 2.2             # segundo piso
    PX, PY = 2.1, 1.95        # metade dos pisos
    LX, LY = 1.3, 1.2         # posição dos pés
    pecas = Pecas()
    solido, caixa, barra = pecas.solido, pecas.caixa, pecas.barra
    cano, perfil_y = pecas.cano, pecas.perfil_y

    if med.base:
        caixa("Base", -2.7, 2.7, -2.6, 2.6, -0.3, 0)

    # ---------- PÉS E VIGAS ----------
    for x in (-LX, LX):
        for y in (-LY, LY):
            sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
            caixa("Estrutura", x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0, Z2)
            caixa("Estrutura", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0, 0.03)
            # mãos-francesas
            barra("Estrutura", (x, y, Z1 - 0.95), (sx * PX, y, Z1 - 0.3), 0.07)
            barra("Estrutura", (x, y, Z1 - 0.95), (x, sy * PY, Z1 - 0.3), 0.07)
            barra("Estrutura", (x, y, Z2 - 0.95), (sx * PX, y, Z2 - 0.3), 0.07)
    for z in (Z1 - 0.6, Z1 - 0.07, Z2 - 0.07):
        for s in (-1, 1):
            barra("Estrutura", (-LX, s * LY, z), (LX, s * LY, z), 0.11)
            barra("Estrutura", (s * LX, -LY, z), (s * LX, LY, z), 0.11)

    # ---------- PISOS ----------
    def grade(x1, x2, y1, y2, z):
        nx, ny = round((x2 - x1) / 0.14), round((y2 - y1) / 0.14)
        for i in range(nx + 1):
            x = x1 + (x2 - x1) * i / nx
            barra("Grade", (x, y1, z - 0.02), (x, y2, z - 0.02), 0.022)
        for i in range(ny + 1):
            y = y1 + (y2 - y1) * i / ny
            barra("Grade", (x1, y, z - 0.02), (x2, y, z - 0.02), 0.022)

    for z in (Z1, Z2):
        for s in (-1, 1):
            x1, x2 = sorted((s * 1.2, s * PX))
            grade(x1, x2, -PY, PY, z)
            x1, x2 = sorted((s * PX, s * (PX - 0.03)))
            caixa("Estrutura", x1, x2, -PY, PY, z - 0.34, z + 0.04)
        grade(-1.2, 1.2, 1.1, PY, z)
        caixa("Estrutura", -PX, PX, PY - 0.03, PY, z - 0.34, z + 0.04)

    # na frente, o primeiro piso é aberto no meio por causa da calha
    grade(-1.2, 1.2, -PY, -1.1, Z2)
    caixa("Estrutura", -PX, PX, -PY, -PY + 0.03, Z2 - 0.34, Z2 + 0.04)
    for x1, x2 in ((-PX, -1.2), (1.2, PX)):
        caixa("Estrutura", x1, x2, -PY, -PY + 0.03, Z1 - 0.34, Z1 + 0.04)

    # ---------- GUARDA-CORPO ----------
    ey1, ey2 = 1.1, 1.7       # abertura da escada, do lado esquerdo
    for z in (Z1, Z2):
        lados = [((-PX, -PY), (PX, -PY)), ((PX, -PY), (PX, PY)), ((PX, PY), (-PX, PY))]
        if z == Z1 and med.escada:
            lados += [((-PX, -PY), (-PX, ey1)), ((-PX, ey2), (-PX, PY))]
        else:
            lados.append(((-PX, -PY), (-PX, PY)))
        for (ax, ay), (bx, by) in lados:
            for alt in (0.3, 0.6, 0.9):
                barra("Corrimao", (ax, ay, z + alt), (bx, by, z + alt), 0.03)
            barra("Corrimao", (ax, ay, z + 1.2), (bx, by, z + 1.2), 0.07)

    postes = [(x, s * PY) for s in (-1, 1) for x in (-PX, -0.95, 1.2, PX)]
    postes += [(PX, -0.6), (PX, 0.7), (-PX, -0.75), (-PX, 0.2), (-PX, ey1), (-PX, ey2)]
    for x, y in postes:
        caixa("Postes", x - 0.035, x + 0.035, y - 0.035, y + 0.035, Z1 - 0.45, Z2 + 1.18)

    # ---------- CAIXA DA PENEIRA ----------
    perfil_y("Corpo", [(-1.75, Z2 + 0.1), (-0.95, Z2 + 0.1), (-0.7, Z2 + 0.36),
                       (1.3, Z2 + 0.8), (1.3, Z2 + 1.2), (-1.75, Z2 + 0.55)], -0.95, 0.95)

    def rampa(f, y, sobe=0.0):
        """Ponto em cima da peneira: f vai de 0 (ponta de baixo) até 1."""
        return Vector((-1.75 + 3.05 * f, y, Z2 + 0.55 + 0.65 * f + sobe))

    # borda em volta das tampas
    for s in (-1, 1):
        solido("Corpo", [rampa(0, s * 0.95), rampa(1, s * 0.95),
                         rampa(1, s * 0.95, 0.13), rampa(0, s * 0.95, 0.13)],
                        [rampa(0, s * 0.92), rampa(1, s * 0.92),
                         rampa(1, s * 0.92, 0.13), rampa(0, s * 0.92, 0.13)])
    for f1, f2 in ((0, 0.01), (0.99, 1)):
        solido("Corpo", [rampa(f1, -0.95), rampa(f1, 0.95), rampa(f1, 0.95, 0.13), rampa(f1, -0.95, 0.13)],
                        [rampa(f2, -0.95), rampa(f2, 0.95), rampa(f2, 0.95, 0.13), rampa(f2, -0.95, 0.13)])

    for i in range(3):
        for y1, y2 in ((-0.86, -0.01), (0.01, 0.86)):
            f1, f2 = 0.05 + 0.27 * i, 0.31 + 0.27 * i
            solido("Tampas", [rampa(f1, y1), rampa(f2, y1), rampa(f2, y2), rampa(f1, y2)],
                             [rampa(f1, y1, 0.06), rampa(f2, y1, 0.06),
                              rampa(f2, y2, 0.06), rampa(f1, y2, 0.06)])
            m = (y1 + y2) / 2
            barra("Escuro", rampa(f1 + 0.03, m - 0.08, 0.08),
                  rampa(f1 + 0.03, m + 0.08, 0.08), 0.03)

    # entrada em cima, com duas pernas
    for s in (-1, 1):
        barra("Corpo", (1.02, s * 0.6, Z2 + 1.1), (1.02, s * 0.1, Z2 + 1.75), 0.26)
    caixa("Corpo", 0.86, 1.18, -0.24, 0.24, Z2 + 1.65, Z2 + 2.05)
    cano("Corpo", [(1.02, 0, Z2 + 2.05), (1.02, 0, Z2 + 2.2)], 0.15)
    cano("Corpo", [(1.02, 0, Z2 + 2.17), (1.02, 0, Z2 + 2.21)], 0.2)

    # ---------- CORPO E FUNIS ----------
    perfil_y("Corpo", [(-0.7, Z2 - 0.12), (0.95, Z2 - 0.12), (1.3, Z2 + 0.45),
                       (1.3, Z2 + 0.8), (-0.7, Z2 + 0.36)], -0.9, 0.9)
    solido("Corpo", ret(-0.3, 0.5, -0.6, 0.6, Z2 - 0.95),
                    ret(-0.7, 0.95, -0.9, 0.9, Z2 - 0.12))
    caixa("Corpo", -0.73, 0.98, -0.93, 0.93, Z2 - 0.145, Z2 - 0.095)
    caixa("Corpo", -0.36, 0.56, -0.66, 0.66, Z2 - 0.975, Z2 - 0.925)
    perfil_y("Corpo", [(-0.4, Z1 + 0.3), (0.6, Z1 + 0.3), (1.15, Z1 + 0.4), (1.15, Z1 + 1.0),
                       (0.5, Z2 - 0.93), (-0.3, Z2 - 0.93), (-0.4, Z1 + 1.0)], -0.8, 0.8)
    for x1, x2 in ((-0.4, 0.3), (0.4, 1.15)):
        m = (x1 + x2) / 2
        solido("Corpo", ret(m - 0.12, m + 0.12, -0.75, 0.75, Z1 - 0.1),
                        ret(x1, x2, -0.8, 0.8, Z1 + 0.36))

    # janelas, na frente e atrás
    for s in (-1, 1):
        def placa(nome, x1, x2, z1, z2, y, sai):
            a, b = sorted((s * y, s * (y + sai)))
            caixa(nome, x1, x2, a, b, z1, z2)

        for x1, x2, z1, z2, y in ((0.2, 0.75, Z2 - 0.02, Z2 + 0.46, 0.9),
                                  (0.42, 0.95, Z1 + 0.42, Z1 + 0.98, 0.8)):
            placa("Molduras", x1, x2, z1, z2, y, 0.02)
            placa("Janelas", x1 + 0.04, x2 - 0.04, z1 + 0.04, z2 - 0.04, y, 0.03)
        placa("Molduras", 0.05, 0.2, Z1 + 0.6, Z1 + 0.95, 0.8, 0.02)
        placa("Escuro", 0.08, 0.17, Z1 + 0.63, Z1 + 0.92, 0.8, 0.03)

    # saída da ponta de baixo e calha
    solido("Corpo", ret(-1.2, -0.85, -0.85, -0.45, Z1 + 1.1),
                    ret(-1.7, -0.72, -0.9, 0.9, Z2 + 0.12))
    ini, fim = Vector((-1.0, -0.66, Z1 + 1.2)), Vector((-0.35, -1.75, Z1 - 0.65))
    barra("Corpo", ini, fim, 0.32)
    barra("Escuro", fim, fim + (fim - ini).normalized() * 0.005, 0.27)

    # rosca
    zr = Z1 - 0.22
    cano("Tubos", [(-1.0, -0.4, zr), (1.85, -0.4, zr)], 0.15)
    for x in (-1.0, 1.85):
        cano("Tubos", [(x - 0.03, -0.4, zr), (x + 0.03, -0.4, zr)], 0.18)
    cano("Escuro", [(1.88, -0.4, zr), (1.96, -0.4, zr)], 0.05)

    # painel elétrico
    caixa("Painel", 1.75, 2.3, -2.3, -2.0, Z1 - 0.95, Z1 - 0.3)
    caixa("Escuro", 1.83, 1.97, -2.32, -2.3, Z1 - 0.5, Z1 - 0.38)
    for x in (1.85, 2.02, 2.19):
        cano("Escuro", [(x, -2.3, Z1 - 0.68), (x, -2.33, Z1 - 0.68)], 0.025, 10)
    for x in (1.8, 2.05):
        barra("Postes", (x, -1.98, Z1 - 0.95), (x, -1.98, Z1 - 0.2), 0.04)

    # ---------- ESCADAS ----------
    if med.escada:
        def escada(x, y1, y2, z1, z2):
            for y in (y1, y2):
                barra("Escada", (x, y, z1), (x, y, z2), 0.05)
            n = round((z2 - z1) / 0.3)
            for i in range(1, n):
                z = z1 + (z2 - z1) * i / n
                barra("Escada", (x, y1, z), (x, y2, z), 0.03)

        escada(-PX - 0.06, ey1 + 0.04, ey2 - 0.04, 0, Z1 + 1.15)
        escada(-1.28, 1.36, 1.82, Z1, Z2 + 0.9)

    # ---------- CICLONE ----------
    if med.ciclone:
        cx, R = med.distancia, 0.8
        ZT = Z1 + 4.1             # topo
        zq = ZT - 1.75            # topo do quadro
        zf = ZT - 4.8             # fim do cone
        f = 0.95                  # metade do quadro

        if med.base:
            caixa("Base", cx - 1.35, cx + 1.35, -1.35, 1.35, -0.3, 0)
        cano("Ciclone", [(cx, 0, ZT), (cx, 0, ZT - 2.5), (cx, 0, zf)], [R, R, 0.14], 32)
        for z, r in ((ZT, R + 0.02), (zq, R + 0.06), (ZT - 2.5, R + 0.06),
                     (ZT - 3.8, 0.5), (zf, 0.2)):
            cano("Ciclone", [(cx, 0, z - 0.025), (cx, 0, z + 0.025)], r, 32)

        # quadro
        niveis = (0.35, (0.35 + zq) / 2, zq)
        cantos = [(cx - f, -f), (cx + f, -f), (cx + f, f), (cx - f, f)]
        for i in range(4):
            a, b = Vector((*cantos[i], 0)), Vector((*cantos[(i + 1) % 4], 0))
            d = (b - a).normalized()
            fora = Vector((d.y, -d.x, 0))
            barra("Estrutura", a, a + Vector((0, 0, zq)), 0.08)
            for z in niveis:
                sobe = Vector((0, 0, z))
                barra("Estrutura", a + sobe, b + sobe, 0.06)
                for c, s in ((a, 1), (b, -1)):      # chapas dos cantos
                    pts = [c + sobe + d * s * u + Vector((0, 0, w))
                           for u, w in ((0, 0.18), (0, -0.18), (0.22, -0.05), (0.22, 0.05))]
                    solido("Chapas", [p + fora * 0.045 for p in pts],
                                     [p + fora * 0.06 for p in pts])
            for z1, z2 in zip(niveis, niveis[1:]):
                if i % 2:
                    z1, z2 = z2, z1
                barra("Estrutura", a + Vector((0, 0, z1)), b + Vector((0, 0, z2)), 0.05)

        # saída de ar em cima
        saida = [(cx, 0, ZT), (cx, 0, ZT + 0.3)]
        saida += curva((cx, 0, ZT + 0.35), (cx, 0, ZT + 1.35), (cx + 1.0, 0, ZT + 1.4), 12)
        cano("Ciclone", saida + [(cx + 1.35, 0, ZT + 1.4)], 0.42, 24, 0.7)
        cano("Escuro", [(cx + 1.0, 0, ZT + 1.4), (cx + 1.36, 0, ZT + 1.4)], 0.38, 24, 0.7)
        cano("Chapas", [(cx, 0, ZT + 0.02), (cx, 0, ZT + 0.26)], 0.435, 24)
        cano("Chapas", [(cx + 0.85, 0, ZT + 1.39), (cx + 1.0, 0, ZT + 1.4)], 0.435, 24)

        # entrada de lado e tubo que vem da peneira
        yi, zi, zd = -R + 0.26, ZT - 0.4, Z2 - 0.65
        caixa("Ciclone", cx - 1.0, cx, yi - 0.26, yi + 0.26, zi - 0.3, zi + 0.3)
        a = Vector((2.5, -0.2, Z2 - 0.5))
        b = Vector((cx - 1.5, yi, zi - 0.15))
        d = (b - a).normalized()
        cano("Tubos", [(0.4, -0.2, zd), (2.0, -0.2, zd)]
             + curva((2.1, -0.2, zd), (2.3, -0.2, zd), a + d * 0.1)[1:], 0.24, 20)
        for x in (0.95, 1.5, 2.05):
            cano("Tubos", [(x - 0.02, -0.2, zd), (x + 0.02, -0.2, zd)], 0.28, 20)
        cano("TuboClaro", [a, b], 0.235, 20)
        cano("Tubos", curva(b - d * 0.05, b + d * 0.35, (cx - 0.95, yi, zi)), 0.25, 20)
        cano("Chapas", [b - d * 0.2, b - d * 0.04], 0.26, 20)

    return pecas.criar("Peneira_Ciclone", "PeneiraC_", med.tam_textura,
                       (1.02, 0, Z2 + 2.2))
