# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, loc, metros, numero, opcao, repetir, textura

NOME = "Silo na torre"
ICONE = 'MOD_LATTICE'


class SB_SiloTorreMedidas(PropertyGroup):
    raio: metros("Raio", 2.0, 1.0, 6.0)
    altura_corpo: metros("Altura do corpo", 3.2, 0.5, 15.0, "Parte redonda do silo")
    altura_telhado: metros("Altura do telhado", 1.2, 0.1, 4.0)
    altura_funil: metros("Altura do funil", 1.2, 0.1, 2.4)

    altura_meio: metros("Altura da passarela", 4.0, 2.5, 12.0, "Altura das vigas do meio e da passarela")
    altura_cima: metros("Da passarela ao silo", 1.8, 0.5, 6.0, "Das vigas do meio até as vigas de cima")
    folga: metros("Folga da torre", 0.2, 0.0, 2.0, "Quanto a torre passa do silo em cada lado")
    coluna: metros("Grossura das colunas", 0.18, 0.02, 0.5)
    viga: metros("Grossura das vigas", 0.14, 0.02, 0.5)

    quantidade: numero("Quantidade", 1, 1, 10)
    espaco: metros("Vão entre as torres", 2.5, 0.0, 10.0)

    montantes: numero("Montantes", 12, 3, 40, "Barras em pé na parede")
    nervuras: numero("Nervuras do telhado", 24, 3, 60)
    respiros: numero("Respiros", 4, 0, 10)

    passarela: opcao("Passarela e escada", True)
    gaiola: opcao("Gaiola na escada", True)

    tam_textura: textura(1.5)


GRUPOS = (
    ("raio", "altura_corpo", "altura_telhado", "altura_funil"),
    ("altura_meio", "altura_cima", "folga", "coluna", "viga"),
    ("quantidade", "espaco"),
    ("montantes", "nervuras", "respiros"),
    ("passarela", "gaiola"),
    ("tam_textura",),
)


def montar(context, med):
    R, S = med.raio, med.raio + med.folga
    ZM = med.altura_meio
    ZQ = ZM + med.altura_cima
    ZB = ZQ + 0.3             # começo do corpo
    ZT = ZB + med.altura_corpo
    ZA = ZT + med.altura_telhado
    ZF = ZB - med.altura_funil
    RT, RC = R + 0.1, 0.22
    pecas = Pecas()
    solido, caixa, barra = pecas.solido, pecas.caixa, pecas.barra
    circulo, anel = pecas.circulo, pecas.anel

    # ---------- SAPATAS, COLUNAS E FAIXAS ----------
    cantos = [(-S, -S), (S, -S), (S, S), (-S, S)]
    c = med.coluna / 2

    for x, y in cantos:
        caixa("Base", x - 0.3, x + 0.3, y - 0.3, y + 0.3, -0.2, 0.3)
        caixa("Torre", x - 0.19, x + 0.19, y - 0.19, y + 0.19, 0.3, 0.34)
        caixa("Torre", x - c, x + c, y - c, y + c, 0.3, ZQ)

        f = c + 0.006
        for i in range(7):
            nome = "Amarelo" if i % 2 == 0 else "Preto"
            z = 0.6 + i * 0.22
            caixa(nome, x - f, x + f, y - f, y + f, z, z + 0.22)

    # ---------- VIGAS E MÃOS-FRANCESAS ----------
    for i in range(4):
        a = Vector((*cantos[i], 0))
        b = Vector((*cantos[(i + 1) % 4], 0))

        for z in (ZM, ZQ):
            barra("Torre", a + Vector((0, 0, z)), b + Vector((0, 0, z)), med.viga)

        for p, q in ((a, b), (b, a)):
            barra("Torre", p + Vector((0, 0, ZM)),
                  p.lerp(q, 0.38) + Vector((0, 0, ZQ)), 0.1)

    # ---------- APOIOS DO SILO ----------
    anel("Torre", R + 0.02, ZQ + 0.1, 0.2)

    for x, y in cantos:
        direcao = Vector((x, y, 0)).normalized()
        barra("Torre", (x, y, ZQ),
              direcao * R + Vector((0, 0, ZQ + 0.05)), 0.16)

    for i in range(4):
        a = i * math.pi / 2
        barra("Torre", loc(a, R - 0.05, 0, ZQ + 0.03),
              loc(a, S, 0, ZQ + 0.03), 0.14)

    # ---------- SAÍDA DO FUNIL ----------
    caixa("Saida", -0.27, 0.27, -0.27, 0.27, ZF - 0.08, ZF + 0.03)
    caixa("Saida", -0.2, 0.2, -0.2, 0.2, ZF - 0.28, ZF - 0.08)
    caixa("Saida", -0.34, 0.34, -0.3, 0.3, ZF - 0.34, ZF - 0.28)
    solido("Saida", circulo(0.12, ZF - 0.8, 12), circulo(0.12, ZF - 0.34, 12))

    # ---------- med.montantes E ANÉIS DO SILO ----------
    for i in range(med.montantes):
        a = 2 * math.pi * (i + 0.5) / med.montantes
        pts = [(R - 0.03, -0.045), (R + 0.07, -0.045),
               (R + 0.07, 0.045), (R - 0.03, 0.045)]
        solido("Ferragem", [loc(a, r, t, ZB) for r, t in pts],
                           [loc(a, r, t, ZT) for r, t in pts])

    anel("Ferragem", R + 0.03, ZB + 0.05, 0.12)
    anel("Ferragem", R + 0.03, ZT, 0.07)

    # ---------- TELHADO ----------
    comp = math.hypot(RT - RC, med.altura_telhado)
    nr = med.altura_telhado / comp
    nz = (RT - RC) / comp

    def no_telhado(a, f, t, sobe):
        r = RT + (RC - RT) * f + nr * sobe
        z = ZT + med.altura_telhado * f + nz * sobe
        return loc(a, r, t, z)

    for i in range(med.nervuras):
        a = 2 * math.pi * i / med.nervuras
        barra("Ferragem", no_telhado(a, 0, 0, 0.015),
              no_telhado(a, 1, 0, 0.015), 0.035)

    solido("Tampa", circulo(0.27, ZA - 0.04, 16), circulo(0.27, ZA + 0.03, 16))
    solido("Tampa", circulo(0.25, ZA + 0.03, 16), circulo(0.02, ZA + 0.14, 16))

    for i in range(med.respiros):
        a = math.pi / 6 + 2 * math.pi * i / med.respiros
        arco = [(0.28 * math.cos(math.pi * k / 10),
                 0.34 * math.sin(math.pi * k / 10)) for k in range(11)]
        contorno = arco + [(-0.28, -0.04), (0.28, -0.04)]
        solido("Respiros", [no_telhado(a, 0.1, t, s) for t, s in contorno],
                           [no_telhado(a, 0.32, t, s) for t, s in contorno])
        boca = [(t * 0.8, s * 0.8 + 0.01) for t, s in arco]
        solido("Escuro", [no_telhado(a, 0.095, t, s) for t, s in boca],
                         [no_telhado(a, 0.100, t, s) for t, s in boca])

    # ---------- med.passarela E ESCADA ----------
    if med.passarela:
        x1, x2 = -S - 1.0, S - 0.15
        y1, y2 = -S - 1.0, -S - 0.08    # fora e dentro
        piso = ZM
        lx = S - 0.55                   # posição da escada

        caixa("Passarela", x1, x2, y1, y2, piso - 0.05, piso)
        for y in (y1 + 0.04, y2 - 0.04):
            barra("Passarela", (x1, y, piso - 0.1), (x2, y, piso - 0.1), 0.1)

        for i in range(7):
            x = x1 + 0.05 + (x2 - x1 - 0.1) * i / 6
            barra("Passarela", (x, y1, piso - 0.1), (x, -S, piso - 0.1), 0.07)

        # apoios por baixo
        barra("Torre", (-S, -S, ZM - 0.9), (S, -S, ZM - 0.9), 0.1)
        for x in (-S + 0.1, -0.7, 0.7, S - 0.1):
            barra("Passarela", (x, y1 + 0.1, piso - 0.12),
                  (x, -S, ZM - 0.9), 0.06)
        barra("Passarela", (x1 + 0.08, y1 + 0.1, piso - 0.12),
              (-S, -S, ZM - 0.9), 0.06)

        # guarda-corpo
        sobra = -S - 0.1
        trechos = [
            ((x1, y1), (lx - 0.3, y1), 5),
            ((lx + 0.3, y1), (x2, y1), 1),
            ((x1, y1), (x1, y2), 2),
            ((x2, y1), (x2, y2), 2),
            ((x1, y2), (sobra, y2), 1),
        ]
        for (ax, ay), (bx, by), n in trechos:
            for alt in (0.55, 1.05):
                barra("Passarela", (ax, ay, piso + alt),
                      (bx, by, piso + alt), 0.045)
            for i in range(n + 1):
                x = ax + (bx - ax) * i / n
                y = ay + (by - ay) * i / n
                barra("Passarela", (x, y, piso), (x, y, piso + 1.05), 0.045)

        ly = y1 - 0.12
        fim = piso + 1.05

        for x in (lx - 0.23, lx + 0.23):
            barra("Escada", (x, ly, 0), (x, ly, fim), 0.045)
            barra("Escada", (x, ly, piso - 0.08), (x, y1, piso - 0.08), 0.04)

        z = 0.3
        while z <= piso:
            barra("Escada", (lx - 0.23, ly, z), (lx + 0.23, ly, z), 0.025)
            z += 0.28

        if med.gaiola:
            def aro(i, z):
                g = math.pi + math.pi * i / 10
                return Vector((lx + 0.36 * math.cos(g),
                               ly + 0.62 * math.sin(g), z))

            aros = []
            z = 2.2
            while z < fim - 0.4:
                aros.append(z)
                z += 0.9
            aros.append(fim)
            for z in aros:
                for i in range(10):
                    barra("Escada", aro(i, z), aro(i + 1, z), 0.035)
                barra("Escada", (lx - 0.23, ly, z), aro(0, z), 0.03)
                barra("Escada", (lx + 0.23, ly, z), aro(10, z), 0.03)
            for i in (1, 3, 5, 7, 9):
                barra("Escada", aro(i, aros[0]), aro(i, fim), 0.022)

    pecas.faixa("Parede", R, ZB, R, ZT, R)
    pecas.faixa("Funil", 0.24, ZF, R - 0.02, ZB, R)
    pecas.faixa("Telhado", RT, ZT, RC, ZA, R)

    objetos = pecas.criar("Silo_Torre", "SiloTorre_", med.tam_textura, (0, 0, ZA))
    return repetir(objetos, med.quantidade, (2 * S + 1.0 + med.espaco, 0, 0))
