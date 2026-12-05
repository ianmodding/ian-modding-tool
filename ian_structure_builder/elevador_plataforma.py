# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup

from .comum import Pecas, metros, opcao, textura

NOME = "Elevador com plataforma"
ICONE = 'SORT_ASC'


class SB_ElevadorPlataformaMedidas(PropertyGroup):
    altura: metros("Altura da plataforma", 12.0, 3.0, 40.0, "Do chão até o piso da plataforma")
    duto: metros("Largura do duto", 0.36, 0.1, 1.0)
    separacao: metros("Distância entre dutos", 0.8, 0.3, 2.0, "Do meio de um duto até o meio do outro")
    secao: metros("Distância das emendas", 2.0, 0.5, 5.0)

    plataforma: metros("Tamanho da plataforma", 3.0, 1.5, 6.0)
    moegas: opcao("Moegas no pé", True, "Caixas de entrada com bocas redondas no pé do elevador")
    motor: opcao("Motor", True)

    tam_textura: textura(1.0)


GRUPOS = (
    ("altura", "duto", "separacao", "secao"),
    ("plataforma", "moegas", "motor"),
    ("tam_textura",),
)


def montar(context, med):
    pecas = Pecas()
    caixa, barra, solido, perfil_y = pecas.caixa, pecas.barra, pecas.solido, pecas.perfil_y

    def circulo_y(x, z, r, y, lados=16):
        return [(x + r * math.cos(2 * math.pi * i / lados), y,
                 z + r * math.sin(2 * math.pi * i / lados)) for i in range(lados)]

    def cilindro_y(nome, x, z, r, y1, y2, lados=16):
        solido(nome, circulo_y(x, z, r, y1, lados), circulo_y(x, z, r, y2, lados))

    def aro_z(nome, x, y, z1, z2, r1, r2, lados=16):
        """Aro redondo deitado, com furo no meio."""
        for i in range(lados):
            a1 = 2 * math.pi * i / lados
            a2 = 2 * math.pi * (i + 1) / lados
            pts = [(x + r * math.cos(a), y + r * math.sin(a))
                   for r, a in ((r1, a1), (r2, a1), (r2, a2), (r1, a2))]
            solido(nome, [(px, py, z1) for px, py in pts],
                         [(px, py, z2) for px, py in pts])

    P = med.altura
    m = med.duto / 2
    s = med.separacao / 2
    xs = (-s, s)

    # ---------- PÉ ----------
    bx = s + m + 0.15
    by = m + 0.25
    ZP = 1.3                          # topo do pé
    caixa("Pe", -bx, bx, -by, by, 0.06, ZP)
    for x in (-bx + 0.1, bx - 0.1):
        for y in (-by - 0.08, by + 0.08):
            caixa("Pe", x - 0.09, x + 0.09, y - 0.08, y + 0.08, 0, 0.06)
    for y1, y2 in ((by, by + 0.03), (-by - 0.03, -by)):
        caixa("Pe", -0.12, 0.12, y1, y2, 0.25, ZP - 0.15)
    for y1, y2 in ((by, by + 0.1), (-by - 0.1, -by)):
        cilindro_y("Pe", 0, 0.45, 0.1, y1, y2)

    if med.moegas:
        ly = by + 0.3
        for lado in (-1, 1):
            x1, x2 = sorted((lado * bx, lado * (bx + 0.75)))
            fora = lado * (bx + 0.75)
            perfil = [(lado * bx, 0.4), (fora, 0.85), (fora, ZP), (lado * bx, ZP)]
            if lado < 0:
                perfil.reverse()
            perfil_y("Moegas", perfil, -ly, ly)
            for y in (-ly / 2, ly / 2):
                aro_z("Bocas", lado * (bx + 0.37), y, ZP, ZP + 0.12, 0.13, 0.18)

    # ---------- DUTOS ----------
    HB = P + 0.9                      # onde começa o cabeçote
    for x in xs:
        caixa("Dutos", x - m, x + m, -m, m, ZP, HB)

    z = ZP + med.secao
    while z < HB - 0.3:
        for x in xs:
            caixa("Ferragem", x - m - 0.04, x + m + 0.04, -m - 0.04, m + 0.04,
                  z - 0.025, z + 0.025)
        z += med.secao

    # ---------- CABEÇOTE ----------
    hx = s + m + 0.1
    hy = m + 0.14
    reto = HB + 1.0
    arco = [(hx * math.cos(math.pi * i / 6), reto + 0.55 * hx * math.sin(math.pi * i / 6))
            for i in range(7)]
    perfil_y("Cabecote", [(-hx, HB), (hx, HB)] + arco, -hy, hy)

    for y1, y2 in ((hy, hy + 0.02), (-hy - 0.02, -hy)):
        caixa("Cabecote", -hx - 0.02, hx + 0.02, y1, y2, reto - 0.03, reto + 0.03)
    caixa("Cabecote", -hx + 0.15, -hx + 0.6, -hy - 0.02, -hy, HB + 0.5, HB + 0.78)
    cilindro_y("Cabecote", -s, HB + 0.3, 0.17, -hy - 0.16, -hy)

    # bica de saída
    barra("Bica", (hx - 0.15, 0, HB + 0.35), (hx + 0.45, 0, P + 0.35), 0.3)

    if med.motor:
        caixa("Motor", -0.22, 0.22, hy, hy + 0.55, HB + 0.7, HB + 1.2)
        cilindro_y("Motor", 0, HB + 0.95, 0.22, hy + 0.55, hy + 1.0)
        cilindro_y("Motor", 0, HB + 0.95, 0.16, hy + 1.0, hy + 1.1)

    # ---------- PLATAFORMA ----------
    L = med.plataforma / 2
    yc = 0.25 if med.motor else 0
    x1, x2, y1, y2 = -L, L, yc - L, yc + L

    caixa("Grade", x1, x2, y1, y2, P - 0.04, P)
    for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)),
                 ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        ax, ay = a
        bx2, by2 = b
        caixa("Plataforma", min(ax, bx2) - 0.02, max(ax, bx2) + 0.02,
              min(ay, by2) - 0.02, max(ay, by2) + 0.02, P - 0.25, P + 0.1)

    for x in xs:
        barra("Plataforma", (x, y1, P - 0.15), (x, y2, P - 0.15), 0.12)
        for y in (y1 + 0.1, y2 - 0.1):
            lado = 1 if y > 0 else -1
            barra("Plataforma", (x, y, P - 0.25), (x, lado * m, P - 1.6), 0.08)

    # guarda-corpo
    cantos = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    for i in range(4):
        ax, ay = cantos[i]
        bx2, by2 = cantos[(i + 1) % 4]
        for alt in (0.55, 1.1):
            barra("Corrimao", (ax, ay, P + alt), (bx2, by2, P + alt), 0.05)
        partes = max(1, round(math.hypot(bx2 - ax, by2 - ay) / 1.5))
        for k in range(partes):
            t = k / partes
            x, y = ax + (bx2 - ax) * t, ay + (by2 - ay) * t
            barra("Corrimao", (x, y, P), (x, y, P + 1.13), 0.06)

    return pecas.criar("Elevador_Plataforma", "ElevadorP_", med.tam_textura)
