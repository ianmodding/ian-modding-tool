# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, metros, opcao, textura

NOME = "Elevador"
ICONE = 'SORT_DESC'


class SB_ElevadorMedidas(PropertyGroup):
    altura: metros("Altura", 15.0, 5.0, 40.0, "Altura até os cabeçotes")
    duto: metros("Largura do duto", 0.40, 0.05, 1.0)
    separacao: metros("Distância entre dutos", 0.75, 0.1, 2.0, "Do duto da frente até o de trás")
    cabeca: metros("Largura do cabeçote", 0.62, 0.1, 1.5)
    secao: metros("Distância das emendas", 1.8, 0.3, 5.0)

    duplo: opcao("Elevador duplo", False)
    distancia: metros("Distância do segundo", 0.90, 0.1, 3.0, "Distância entre os dois elevadores, no elevador duplo")

    gaiola: opcao("Gaiola na escada", True)
    inicio_gaiola: metros("Começo da gaiola", 2.2, 0.0, 4.0)
    tubo: metros("Grossura do guarda-corpo", 0.045, 0.005, 0.2)

    tam_textura: textura(1.0)


GRUPOS = (
    ("altura", "duto", "separacao", "cabeca", "secao"),
    ("duplo", "distancia"),
    ("gaiola", "inicio_gaiola", "tubo"),
    ("tam_textura",),
)


def montar(context, med):
    pecas = Pecas()
    solido, caixa = pecas.solido, pecas.caixa

    def barra(nome, a, b, e=med.tubo):
        pecas.barra(nome, a, b, e)

    def perfil_y(nome, pontos, y1, y2):
        solido(nome, [Vector((x, y1, z)) for x, z in pontos],
                     [Vector((x, y2, z)) for x, z in pontos])

    def cilindro_y(nome, x, z, raio, y1, y2, lados=12):
        pontos = [(x + raio * math.cos(2 * math.pi * i / lados),
                   z + raio * math.sin(2 * math.pi * i / lados))
                  for i in range(lados)]
        perfil_y(nome, pontos, y1, y2)

    H = med.altura
    afasta = med.distancia if med.duplo else 0
    m = med.duto / 2
    borda = med.separacao / 2 + m
    lados_y = (-afasta / 2, afasta / 2) if med.duplo else (0,)
    hx = borda + 0.15
    mc = med.cabeca / 2

    # ---------- BASE ----------
    by = afasta / 2 + m + 0.35
    caixa("Base", -borda - 0.4, borda + 0.5, -by, by, -0.5, 0)

    # ---------- DUTOS ----------
    xs = (-med.separacao / 2, med.separacao / 2)
    for x in xs:
        for y in lados_y:
            caixa("Dutos", x - m, x + m, y - m, y + m, 0, H)

    z = med.secao
    while z < H - 0.3:
        for x in xs:
            for y in lados_y:
                caixa("Ferragem", x - m - 0.035, x + m + 0.035,
                      y - m - 0.035, y + m + 0.035, z - 0.03, z + 0.03)
        for y in lados_y:
            barra("Ferragem", (xs[0], y, z), (xs[1], y, z), 0.05)
        if med.duplo:
            for x in xs:
                barra("Ferragem", (x, lados_y[0], z), (x, lados_y[1], z), 0.05)
        z += med.secao

    # ---------- CABEÇOTES ----------
    topo_reto = H + 1.35
    arco = [(hx * math.cos(math.pi * i / 12),
             topo_reto + hx * 0.75 * math.sin(math.pi * i / 12))
            for i in range(13)]
    contorno = [(-hx, H), (hx, H)] + arco

    for yc in lados_y:
        perfil_y("Cabecotes", contorno, yc - mc, yc + mc)

        # aro por cima e faixas horizontais
        perfil_y("Cabecotes", [(x * 1.05, H + (z - H) * 1.025)
                               for x, z in contorno], yc - 0.04, yc + 0.04)
        for z in (H + 0.6, H + 1.35):
            caixa("Cabecotes", -hx - 0.035, hx + 0.035,
                  yc - mc - 0.035, yc + mc + 0.035, z - 0.035, z + 0.035)

        # nervura e mancal nas duas laterais
        for s in (-1, 1):
            face = yc + s * mc
            y1, y2 = sorted((face, face + s * 0.04))
            caixa("Cabecotes", -0.04, 0.04, y1, y2, H, topo_reto + hx * 0.75)
            y1, y2 = sorted((face, face + s * 0.09))
            cilindro_y("Cabecotes", 0, H + 1.35, 0.14, y1, y2)

        # bojo de trás
        perfil_y("Cabecotes", [(hx - 0.05, H - 0.3), (hx + 0.2, H - 0.3),
                               (hx + 0.42, H), (hx + 0.42, H + 0.5),
                               (hx + 0.2, H + 0.65), (hx - 0.05, H + 0.65)],
                 yc - mc + 0.03, yc + mc - 0.03)

        # chapinha atrás
        caixa("Cabecotes", hx, hx + 0.06, yc - 0.14, yc + 0.14,
              H + 0.78, H + 1.2)

        # tampa inclinada da transmissão
        perfil_y("Transmissao", [(-hx + 0.02, H + 0.75), (-hx - 0.55, H + 0.15),
                                 (-hx - 0.85, H + 0.3), (-hx - 0.8, H + 0.55),
                                 (-hx - 0.15, H + 1.55), (-hx + 0.02, H + 1.6)],
                 yc - 0.13, yc + 0.13)

        # motor e suporte
        mx, mz = -hx - 0.95, H + 0.22
        cilindro_y("Motores", mx, mz, 0.17, yc - 0.28, yc + 0.18)
        cilindro_y("Motores", mx, mz, 0.12, yc + 0.18, yc + 0.30)
        caixa("Motores", mx - 0.1, mx + 0.1, yc - 0.2, yc + 0.05,
              mz + 0.12, mz + 0.24)
        caixa("Ferragem", mx - 0.18, mx + 0.18, yc - 0.24, yc + 0.12,
              H - 0.15, mz - 0.14)

    # ---------- PLATAFORMA ----------
    piso = H - 0.15
    px1, px2 = -borda - 1.55, 0.15
    py = afasta / 2 + mc + 0.4
    lx = px2 - 0.4               # posição da escada

    caixa("Plataforma", px1, px2, -py, py, piso - 0.04, piso)

    # moldura e vigas por baixo
    for y in (-py + 0.04, py - 0.04):
        barra("Plataforma", (px1, y, piso - 0.09), (px2, y, piso - 0.09), 0.1)
    for i in range(7):
        x = px1 + 0.05 + (px2 - px1 - 0.1) * i / 6
        barra("Plataforma", (x, -py, piso - 0.09), (x, py, piso - 0.09), 0.09)

    # apoios inclinados
    for y in (lados_y if med.duplo else (-m, m)):
        barra("Plataforma", (px1 + 0.08, y, piso - 0.12),
              (-borda, y, piso - 1.6), 0.07)
        barra("Plataforma", (px1 + 0.75, y, piso - 0.12),
              (-borda, y, piso - 1.15), 0.06)

    # guarda-corpo (com abertura para a escada)
    trechos = [
        ((px1, -py), (px1, py), 3),
        ((px1, py), (px2, py), 3),
        ((px1, -py), (lx - 0.3, -py), 2),
        ((lx + 0.3, -py), (px2, -py), 1),
    ]
    for (ax, ay), (bx, byy), n in trechos:
        for alt in (0.55, 1.1):
            barra("Plataforma", (ax, ay, piso + alt), (bx, byy, piso + alt))
        for i in range(n + 1):
            x = ax + (bx - ax) * i / n
            y = ay + (byy - ay) * i / n
            barra("Plataforma", (x, y, piso), (x, y, piso + 1.1))
        barra("Plataforma", (ax, ay, piso + 0.06), (bx, byy, piso + 0.06), 0.06)

    # mastro
    barra("Ferragem", (px1, py, piso), (px1, py, H + 4.2), 0.07)
    caixa("Ferragem", px1 - 0.14, px1 + 0.14, py - 0.14, py + 0.14,
          H + 4.2, H + 4.28)

    # ---------- ESCADA ----------
    ly = -py - 0.14
    fim = piso + 1.1

    for x in (lx - 0.22, lx + 0.22):
        barra("Escada", (x, ly, 0), (x, ly, fim), 0.04)

    z = 0.3
    while z < piso + 0.05:
        barra("Escada", (lx - 0.22, ly, z), (lx + 0.22, ly, z), 0.025)
        z += 0.3

    z = 1.0
    while z < piso - 0.3:
        for x in (lx - 0.1, lx + 0.1):
            barra("Escada", (x, ly, z), (x, -afasta / 2 - m, z), 0.035)
        z += med.secao

    if med.gaiola:
        def aro(i, z):
            a = math.pi + math.pi * i / 10
            return Vector((lx + 0.36 * math.cos(a),
                           ly + 0.65 * math.sin(a), z))

        alturas = []
        z = med.inicio_gaiola
        while z < fim - 0.4:
            alturas.append(z)
            z += 1.2
        alturas.append(fim)

        for z in alturas:
            for i in range(10):
                barra("Escada", aro(i, z), aro(i + 1, z), 0.035)
            barra("Escada", (lx - 0.22, ly, z), aro(0, z), 0.03)
            barra("Escada", (lx + 0.22, ly, z), aro(10, z), 0.03)

        for i in (1, 3, 5, 7, 9):
            barra("Escada", aro(i, med.inicio_gaiola), aro(i, fim), 0.02)

    # os canos saem por baixo do bojo de trás
    return pecas.criar("Elevador", "Elevador_", med.tam_textura,
                       saidas=[(hx + 0.17, yc, H) for yc in lados_y])
