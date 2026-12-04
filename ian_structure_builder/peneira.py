# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, curva, metros, numero, opcao, ret, textura

NOME = "Peneira grande"
ICONE = 'MOD_ARRAY'


class SB_PeneiraMedidas(PropertyGroup):
    altura_pes: metros("Altura dos pés", 2.4, 1.2, 8.0, "Altura do primeiro piso")
    janelas: numero("Janelas por porta", 3, 1, 6)

    tubulacao: opcao("Tubulação e ventilador", True)
    escada: opcao("Escadas", False)

    tam_textura: textura(1.0)


GRUPOS = (
    ("altura_pes", "janelas"),
    ("tubulacao", "escada"),
    ("tam_textura",),
)


def montar(context, med):
    Z1 = med.altura_pes       # primeiro piso
    Z2 = Z1 + 2.7             # segundo piso
    CX, CY = 2.7, 1.0         # metade do corpo de baixo
    pecas = Pecas()
    solido, caixa, barra = pecas.solido, pecas.caixa, pecas.barra
    cano, perfil_y = pecas.cano, pecas.perfil_y

    # ---------- PÉS ----------
    for x in (-2.2, 2.2):
        for y in (-0.95, 0.95):
            caixa("Estrutura", x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0, Z1 - 0.06)
            caixa("Estrutura", x - 0.27, x + 0.27, y - 0.27, y + 0.27, 0, 0.03)
            solido("Estrutura", ret(x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0.03),
                                ret(x - 0.1, x + 0.1, y - 0.1, y + 0.1, 0.42))
            dentro = -0.85 if x > 0 else 0.85
            for dx, dy in ((dentro, 0), (0, 0.85), (0, -0.85)):
                barra("Estrutura", (x, y, Z1 - min(1.1, Z1 / 2)), (x + dx, y + dy, Z1 - 0.1), 0.09)

    # ---------- PISOS E GUARDA-CORPO ----------
    vao = (0.95, 1.5) if med.escada else None     # abertura no lado esquerdo

    def piso(x1, x2, y1, y2, z):
        caixa("Plataforma", x1, x2, y1, y2, z - 0.06, z)
        for a, b, c, d in ((x1, x2, y1, y1 + 0.04), (x1, x2, y2 - 0.04, y2),
                           (x1, x1 + 0.04, y1, y2), (x2 - 0.04, x2, y1, y2)):
            caixa("Plataforma", a, b, c, d, z - 0.3, z + 0.12)
        lados = [((x1, y1), (x2, y1), 6), ((x2, y1), (x2, y2), 3), ((x2, y2), (x1, y2), 6)]
        if vao:
            lados += [((x1, y1), (x1, vao[0]), 2), ((x1, vao[1]), (x1, y2), 1)]
        else:
            lados.append(((x1, y2), (x1, y1), 3))
        for (ax, ay), (bx, by), n in lados:
            for alt in (0.6, 1.15):
                barra("Corrimao", (ax, ay, z + alt), (bx, by, z + alt), 0.045)
            for i in range(n + 1):
                x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                barra("Corrimao", (x, y, z - 0.25), (x, y, z + 1.17), 0.05)

    piso(-3.8, 3.9, -2.0, 2.0, Z1)
    piso(-3.4, 4.2, -1.75, 1.95, Z2)

    if med.escada:
        for x, z1, z2 in ((-3.86, 0, Z1 + 1.15), (-3.46, Z1, Z2 + 1.15)):
            for y in vao:
                barra("Escada", (x, y, z1), (x, y, z2), 0.05)
            n = round((z2 - z1) / 0.3)
            for i in range(1, n):
                z = z1 + (z2 - z1) * i / n
                barra("Escada", (x, vao[0], z), (x, vao[1], z), 0.03)

    # ---------- CORPO DE BAIXO ----------
    caixa("Corpo", -CX + 0.04, CX - 0.04, -0.6, 0.6, Z1, Z1 + 1.2)
    caixa("Corpo", -CX, CX, -CY, CY, Z1 + 1.1, Z2 - 0.06)
    for x in (-CX, CX - 0.16):
        caixa("Corpo", x, x + 0.16, -CY - 0.01, CY + 0.01, Z1, Z2 - 0.06)
        for y in (-CY - 0.05, CY - 0.1):
            caixa("Estrutura", x - 0.02, x + 0.18, y, y + 0.15, Z1, Z1 + 0.16)

    for s in (-1, 1):
        def placa(nome, x1, x2, z1, z2, sai, y=CY):
            a, b = sorted((s * (y - 0.02), s * (y + sai)))
            caixa(nome, x1, x2, a, b, z1, z2)

        # funis inclinados embaixo das portas
        for i in range(3):
            x1 = -2.5 + i * 5.0 / 3
            x2 = x1 + 5.0 / 3 - 0.05
            solido("Corpo", [(x1, s * 0.65, Z1 + 0.5), (x1, s * 0.95, Z1 + 1.12),
                             (x1, s * 0.55, Z1 + 1.12), (x1, s * 0.55, Z1 + 0.5)],
                            [(x2, s * 0.65, Z1 + 0.5), (x2, s * 0.95, Z1 + 1.12),
                             (x2, s * 0.55, Z1 + 1.12), (x2, s * 0.55, Z1 + 0.5)])
            barra("Corpo", (x1, s * 0.96, Z1 + 1.1), (x1 + 0.5, s * 0.68, Z1 + 0.53), 0.04)
        for z in (Z1 + 0.22, Z1 + 0.5):
            barra("Estrutura", (-2.55, s * 0.96, z), (2.55, s * 0.96, z), 0.04)
        placa("Corpo", -2.55, 2.55, Z1, Z1 + 0.16, 0, 0.94)
        placa("Corpo", -2.55, 2.55, Z1 + 1.24, Z1 + 1.29, 0.04)

        # portas com janelas
        for x1 in (-2.5, 0.02):
            x2 = x1 + 2.48
            placa("Portas", x1, x2, Z1 + 1.4, Z1 + 2.1, 0.04)
            for i in range(med.janelas):
                m = x1 + (x2 - x1) * (i + 0.5) / med.janelas
                w = min(0.23, 0.8 / med.janelas)
                placa("Molduras", m - w - 0.03, m + w + 0.03, Z1 + 1.63, Z1 + 2.0, 0.055)
                placa("Janelas", m - w, m + w, Z1 + 1.66, Z1 + 1.97, 0.065)
                placa("Escuro", m - 0.07, m + 0.07, Z1 + 1.48, Z1 + 1.52, 0.08)
            for x in (x1 + 0.1, x2 - 0.17):
                placa("Corpo", x, x + 0.07, Z1 + 2.06, Z1 + 2.17, 0.06)

    # ponta direita: porta e funil do corpo de cima
    caixa("Portas", CX - 0.02, CX + 0.05, -0.42, 0.42, Z1 + 0.1, Z1 + 1.55)
    caixa("Escuro", CX + 0.05, CX + 0.07, -0.3, -0.26, Z1 + 0.75, Z1 + 0.95)
    solido("Corpo", ret(CX - 0.1, CX + 0.1, -0.35, 0.35, Z1 + 1.45),
                    ret(CX - 0.1, 4.1, -0.95, 0.95, Z2 - 0.3))

    # ---------- CORPO DE CIMA ----------
    ZC = Z2 + 1.75
    caixa("Corpo", -0.2, 3.3, -0.9, 0.9, Z2, ZC)
    caixa("Corpo", -1.4, -0.2, -0.82, 0.82, Z2, ZC - 0.3)
    for i in range(9):                      # ripas
        z = Z2 + 0.12 + i * 0.145
        caixa("Corpo", -1.43, -0.22, -0.86, 0.86, z, z + 0.07)
    for s in (-1, 1):
        a, b = sorted((s * 0.89, s * 0.925))
        for x1, x2 in ((-0.17, 1.02), (1.06, 2.28), (2.32, 3.22)):      # chapas
            caixa("Corpo", x1, x2, a, b, Z2 + 0.06, ZC - 0.04)
        a, b = sorted((s * 0.92, s * 0.96))
        for x in (0.05, 0.75, 2.85):        # puxadores
            caixa("Escuro", x, x + 0.06, a, b, Z2 + 0.75, Z2 + 1.02)
        for x, z in ((0.0, Z2 + 1.42), (0.0, Z2 + 0.3), (2.4, Z2 + 0.55)):      # alavancas
            barra("Escuro", (x, s * 0.97, z), (x + 0.2, s * 1.0, z + 0.13), 0.06)
            barra("Tubos", (x + 0.16, s * 1.0, z + 0.13), (x + 0.42, s * 1.0, z + 0.2), 0.035)

    # cabine da ponta direita
    caixa("Corpo", 3.25, 4.22, -0.95, 0.95, Z2 - 0.3, Z2 + 0.95)
    caixa("Tubos", 3.22, 4.25, -0.98, 0.98, Z2 + 0.95, Z2 + 1.03)
    caixa("Janelas", 3.3, 4.02, -0.52, 0.52, Z2 + 1.03, Z2 + 1.8)
    caixa("Escuro", 4.02, 4.05, 0.34, 0.4, Z2 + 1.25, Z2 + 1.6)
    for y in (-0.5, 0.45):
        caixa("Escuro", 4.22, 4.25, y, y + 0.05, Z2 + 0.45, Z2 + 0.68)
    solido("Corpo", ret(3.2, 4.08, -0.55, 0.55, Z2 + 1.8),
                    ret(3.3, 3.95, -0.36, 0.36, Z2 + 2.3))
    solido("Escuro", [(4.06, -0.14, Z2 + 1.95), (4.06, 0.14, Z2 + 1.95),
                      (4.01, 0.14, Z2 + 2.15), (4.01, -0.14, Z2 + 2.15)],
                     [(3.9, -0.14, Z2 + 1.95), (3.9, 0.14, Z2 + 1.95),
                      (3.9, 0.14, Z2 + 2.15), (3.9, -0.14, Z2 + 2.15)])

    # entrada do grão
    solido("Tubos", ret(3.4, 3.84, -0.22, 0.22, Z2 + 2.3),
                    ret(3.46, 3.78, -0.16, 0.16, Z2 + 3.3))
    a, b = Vector((3.62, 0.15, Z2 + 3.75)), Vector((3.62, -0.72, Z2 + 2.85))
    cano("Tubos", [a, b], 0.22, 20)
    for p, q in ((a, b), (b, a)):
        cano("Corpo", [p, p.lerp(q, 0.05)], 0.25, 20)
    cano("Escuro", [b, b + (b - a) * 0.004], 0.19, 20)

    # dutos de cima, que descem em curva até a cabine
    fora = [(p.x, p.z) for p in curva((3.5, 0, ZC + 0.32), (4.1, 0, ZC + 0.3), (4.1, 0, ZC - 0.2))]
    fora.append((4.1, Z2 + 1.0))
    dentro = [(p.x, p.z) for p in curva((3.4, 0, ZC), (3.68, 0, ZC), (3.68, 0, ZC - 0.25))]
    dentro.append((3.68, Z2 + 1.0))
    for y1, y2, ini in ((-0.95, -0.55, -2.5 if med.tubulacao else -0.2), (0.55, 0.95, -0.8)):
        z = ZC + (ini + 2.5) / 6 * 0.24
        f, d = [(ini, z + 0.08)] + fora, [(ini, z - 0.12)] + dentro
        for i in range(len(f) - 1):
            perfil_y("Tubos", [f[i], f[i + 1], d[i + 1], d[i]], y1, y2)
        for i in range(8):                  # flanges
            x = -2.2 + i * 0.75
            if x < ini:
                continue
            z = ZC + (x + 2.5) / 6 * 0.24
            caixa("Tubos", x, x + 0.04, y1 - 0.03, y2 + 0.03, z - 0.13, z + 0.12)

    # duto pequeno que liga os dois corpos
    perfil = [(-0.85, Z2 + 0.1), (-0.85, Z2 + 0.32), (-1.95, Z2 + 0.32), (-2.1, Z2 + 0.18),
              (-2.1, Z2 - 0.25), (-1.8, Z2 - 0.25), (-1.8, Z2 + 0.1)]
    solido("Tubos", [(-0.75, y, z) for y, z in perfil], [(-0.4, y, z) for y, z in perfil])
    solido("Tubos", ret(-0.72, -0.43, -1.15, -1.0, Z2 - 0.5),
                    ret(-0.75, -0.4, -2.1, -1.8, Z2 - 0.25))

    # ---------- TUBULAÇÃO E VENTILADOR ----------
    if med.tubulacao:
        tx, ty = -2.75, -1.1
        cano("Tubos", [(tx, ty, Z2 + 2.05), (tx, ty, Z2 + 1.2), (tx, ty, Z2 + 0.5)],
             [0.26, 0.26, 0.17], 24)
        caixa("Tubos", tx - 0.25, tx + 0.25, ty - 0.25, ty + 0.25, Z2 + 0.14, Z2 + 0.54)
        caixa("Corpo", tx - 0.22, tx + 0.22, ty - 0.22, ty + 0.22, Z2 - 0.65, Z2 + 0.14)
        cano("Escuro", [(tx + 0.25, ty, Z2 + 0.34), (tx + 0.75, ty, Z2 + 0.34)], 0.11)
        caixa("Tubos", tx, -2.45, ty, -0.6, ZC - 0.12, ZC + 0.08)

        # arco
        za, xf = Z2 + 2.95, -0.1
        arco = [(tx, ty, Z2 + 2.0)]
        arco += curva((tx, ty, za - 0.45), (tx, ty, za), (tx + 0.45, ty, za))
        arco += curva((xf - 0.45, ty, za), (xf, ty, za), (xf, ty, za - 0.45))
        arco += curva((xf, ty, Z2 + 1.15), (xf, ty, Z2 + 0.8), (xf + 0.1, -0.85, Z2 + 0.75))
        cano("Tubos", arco, 0.14)
        for x, z, r in ((tx, za - 0.5, 0.18), (xf, za - 0.5, 0.18), (tx, Z2 + 2.05, 0.29)):
            cano("Tubos", [(x, ty, z - 0.02), (x, ty, z + 0.02)], r, 20)
        for x in (-1.9, -0.95):
            cano("Tubos", [(x - 0.02, ty, za), (x + 0.02, ty, za)], 0.18)

        # ventilador
        cano("Tubos", [(-0.8, 0, ZC - 0.3), (-0.8, 0, ZC - 0.05), (-0.8, 0, ZC + 0.25)],
             [0.4, 0.75, 0.75], 28)
        cano("Motor", [(-0.8, 0, ZC + 0.25), (-0.8, 0, ZC + 0.75)], 0.2, 20)
        cano("Motor", [(-0.8, 0, ZC + 0.75), (-0.8, 0, ZC + 0.82)], 0.15, 20)
        for i in range(5):
            z = ZC + 0.34 + i * 0.08
            cano("Motor", [(-0.8, 0, z), (-0.8, 0, z + 0.03)], 0.22, 20)

    # ---------- SAÍDAS EMBAIXO ----------
    zr = Z1 - 0.48
    cano("Tubos", [(-2.75, 0.4, zr), (-2.75, -3.1, zr)], 0.17, 20)
    for y in (-3.1, -2.4):
        cano("Tubos", [(-2.75, y - 0.02, zr), (-2.75, y + 0.02, zr)], 0.2, 20)
    caixa("Tubos", -2.89, -2.61, -2.95, -2.6, zr - 0.24, zr)
    for x in (-1.2, 0, 1.2):
        solido("Corpo", ret(x - 0.12, x + 0.12, -0.12, 0.12, Z1 - 0.75),
                        ret(x - 0.35, x + 0.35, -0.5, 0.5, Z1 - 0.06))

    return pecas.criar("Peneira", "Peneira_", med.tam_textura,
                       (3.62, 0.15, Z2 + 3.7))
