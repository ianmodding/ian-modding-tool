# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup

from .comum import Pecas, metros, numero, opcao, ret, textura

NOME = "Secador com ventiladores"
ICONE = 'MOD_FLUIDSIM'


class SB_SecadorVentiladorMedidas(PropertyGroup):
    largura: metros("Largura", 3.0, 1.5, 8.0, "Largura da frente, onde ficam os ventiladores")
    profundidade: metros("Profundidade", 2.6, 1.5, 8.0)
    altura_pes: metros("Altura dos pés", 2.6, 1.5, 6.0, "Altura onde começa o corpo")
    altura: metros("Altura do corpo", 6.0, 2.0, 20.0)
    altura_grade: metros("Altura da parte de cima", 1.6, 0.0, 5.0, "Parte em grade, embaixo do chapéu")

    ventiladores: numero("Ventiladores", 2, 0, 6)
    caixa: opcao("Caixa do lado", True)
    altura_caixa: metros("Altura da caixa", 5.0, 1.0, 20.0)

    tam_textura: textura(1.5)


GRUPOS = (
    ("largura", "profundidade", "altura_pes", "altura", "altura_grade"),
    ("ventiladores", "caixa", "altura_caixa"),
    ("tam_textura",),
)


def montar(context, med):
    pecas = Pecas()
    caixa, barra, solido, perfil_y = pecas.caixa, pecas.barra, pecas.solido, pecas.perfil_y

    def circulo_y(x, z, r, y, lados=24):
        return [(x + r * math.cos(2 * math.pi * i / lados), y,
                 z + r * math.sin(2 * math.pi * i / lados)) for i in range(lados)]

    def cilindro_y(nome, x, z, r, y1, y2, lados=24):
        solido(nome, circulo_y(x, z, r, y1, lados), circulo_y(x, z, r, y2, lados))

    def aro_y(nome, x, z, r1, r2, y1, y2, lados=24):
        """Aro em pé, virado para a frente, com furo no meio."""
        for i in range(lados):
            a1 = 2 * math.pi * i / lados
            a2 = 2 * math.pi * (i + 1) / lados
            pts = [(x + r * math.cos(a), z + r * math.sin(a))
                   for r, a in ((r1, a1), (r1, a2), (r2, a2), (r2, a1))]
            solido(nome, [(px, y1, pz) for px, pz in pts],
                         [(px, y2, pz) for px, pz in pts])

    W, D = med.largura / 2, med.profundidade / 2
    ZB = med.altura_pes
    ZT = ZB + med.altura
    ZG = ZT + med.altura_grade

    # ---------- BLOCOS E PÉS ----------
    pes = [(x, y) for x in (-W + 0.15, W - 0.15) for y in (-D + 0.15, D - 0.15)]
    for x, y in pes:
        caixa("Base", x - 0.4, x + 0.4, y - 0.4, y + 0.4, 0, 0.35)
        caixa("Base", x - 0.28, x + 0.28, y - 0.28, y + 0.28, 0.35, 0.75)
        caixa("Pes", x - 0.11, x + 0.11, y - 0.11, y + 0.11, 0.75, ZB)

    # funil e travas
    ZF = max(0.9, ZB - 1.4)
    solido("Funil", ret(-0.2, 0.2, -0.2, 0.2, ZF), ret(-W, W, -D, D, ZB))
    caixa("Funil", -0.12, 0.12, -0.12, 0.12, ZF - 0.3, ZF)
    for x, y in pes:
        barra("Pes", (x, y, 1.0), (x * 0.25, y * 0.25, ZF + 0.3), 0.08)

    # ---------- CORPO ----------
    caixa("Corpo", -W, W, -D, D, ZB, ZT)
    n = max(1, round(med.altura / 0.55))
    for i in range(n + 1):
        z = ZB + med.altura * i / n
        caixa("Faixas", -W - 0.04, W + 0.04, -D - 0.04, D + 0.04, z - 0.03, z + 0.03)
    for x in (-W, W):
        for y in (-D, D):
            caixa("Faixas", x - 0.06, x + 0.06, y - 0.06, y + 0.06, ZB, ZT)

    # ---------- PARTE DE CIMA, EM GRADE ----------
    gw, gd = W - 0.1, D - 0.1
    if med.altura_grade > 0:
        caixa("Grade", -gw, gw, -gd, gd, ZT, ZG)
        for i in range(4):
            z = ZT + med.altura_grade * i / 3
            caixa("Faixas", -gw - 0.04, gw + 0.04, -gd - 0.04, gd + 0.04, z - 0.03, z + 0.03)
        for lado, comp in ((gw, gd), (gd, gw)):
            k = max(2, round(2 * comp / 0.55))
            for j in range(k + 1):
                t = -comp + 2 * comp * j / k
                if lado == gw:
                    for x in (-gw - 0.04, gw):
                        caixa("Faixas", x, x + 0.04, t - 0.03, t + 0.03, ZT, ZG)
                else:
                    for y in (-gd - 0.04, gd):
                        caixa("Faixas", t - 0.03, t + 0.03, y, y + 0.04, ZT, ZG)

    # ---------- CHAPÉU ----------
    hd = gd + 0.05
    perfil = [(-hd, ZG), (hd, ZG), (hd, ZG + 1.1), (-hd + 0.9, ZG + 1.1), (-hd, ZG + 0.3)]
    pecas.solido("Chapeu", [(-gw - 0.05, y, z) for y, z in perfil],
                           [(gw + 0.05, y, z) for y, z in perfil])
    aro_z = [(0.45 + 0.3 * math.cos(2 * math.pi * i / 20), 0.35 + 0.3 * math.sin(2 * math.pi * i / 20))
             for i in range(20)]
    solido("Tampas", [(x, y, ZG + 1.1) for x, y in aro_z], [(x, y, ZG + 1.14) for x, y in aro_z])
    tampa = [(-0.2 + 0.12 * math.cos(2 * math.pi * i / 12), -0.1 + 0.12 * math.sin(2 * math.pi * i / 12))
             for i in range(12)]
    solido("Tampas", [(x, y, ZG + 1.1) for x, y in tampa], [(x, y, ZG + 1.2) for x, y in tampa])

    # ---------- VENTILADORES ----------
    fy = -D - 0.04
    fx = W * 0.3
    passo = min(1.9, med.altura / max(med.ventiladores, 1))
    R = min(0.7, W * 0.45, passo / 2 - 0.12)
    for i in range(med.ventiladores):
        z = ZT - passo * (i + 0.5)
        caixa("Ventiladores", fx - R - 0.12, fx + R + 0.12, fy - 0.04, fy, z - R - 0.12, z + R + 0.12)
        aro_y("Ventiladores", fx, z, R - 0.1, R, fy - 0.4, fy - 0.04)
        cilindro_y("Escuro", fx, z, R - 0.1, fy - 0.08, fy - 0.04)
        cilindro_y("Motores", fx, z, R * 0.22, fy - 0.55, fy - 0.08, 16)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            barra("Ventiladores", (fx + R * 0.2 * math.cos(a), fy - 0.3, z + R * 0.2 * math.sin(a)),
                  (fx + (R - 0.08) * math.cos(a), fy - 0.3, z + (R - 0.08) * math.sin(a)), 0.05)

        # venezianas do lado
        vx = fx - R - 0.55
        if vx - 0.25 > -W:
            caixa("Venezianas", vx - 0.25, vx + 0.25, fy - 0.08, fy, z + R - 0.65, z + R)
            for k in range(5):
                vz = z + R - 0.1 - k * 0.11
                barra("Venezianas", (vx - 0.22, fy - 0.1, vz), (vx + 0.22, fy - 0.1, vz), 0.05)

    # ---------- CAIXA DO LADO ----------
    if med.caixa:
        cx1, cx2 = W, W + 1.3
        cy = D - 0.3
        topo = med.altura_caixa
        perfil_y("Caixa", [(cx1, 0.1), (cx2, 0.1), (cx2, topo), (cx1, topo + 0.8)], -cy, cy)
        caixa("Caixa", cx1, cx2 + 0.15, -cy - 0.15, cy + 0.15, 0, 0.1)
        z = 0.9
        while z < topo - 0.2:
            caixa("Faixas", cx1, cx2 + 0.04, -cy - 0.04, cy + 0.04, z - 0.03, z + 0.03)
            z += 0.8

    return pecas.criar("Secador_Ventiladores", "SecadorV_", med.tam_textura)
