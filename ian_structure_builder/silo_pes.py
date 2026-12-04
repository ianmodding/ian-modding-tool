# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup

from .comum import Pecas, graus, loc, metros, numero, opcao, repetir, textura

NOME = "Silo com pés"
ICONE = 'MESH_CONE'


class SB_SiloPesMedidas(PropertyGroup):
    raio: metros("Raio", 2.0, 1.5, 6.0)
    altura_pes: metros("Altura dos pés", 2.8, 1.5, 8.0, "Altura onde começa o corpo do silo")
    altura_corpo: metros("Altura do corpo", 5.2, 1.5, 15.0)
    altura_telhado: metros("Altura do telhado", 1.1, 0.1, 4.0)

    quantidade: numero("Quantidade", 1, 1, 10)
    espaco: metros("Vão entre os silos", 2.0, 0.0, 10.0)

    pes: numero("Pés", 10, 3, 30)
    nervuras: numero("Nervuras do telhado", 20, 3, 60)
    respiros: numero("Respiros", 4, 0, 10)

    gaiola: opcao("Gaiola na escada", True)
    ang_escada: graus("Posição da escada", -20)

    tam_textura: textura(1.5)


GRUPOS = (
    ("raio", "altura_pes", "altura_corpo", "altura_telhado"),
    ("quantidade", "espaco"),
    ("pes", "nervuras", "respiros"),
    ("gaiola", "ang_escada"),
    ("tam_textura",),
)


def montar(context, med):
    R = med.raio
    ZB = med.altura_pes           # começo do corpo
    ZT = ZB + med.altura_corpo    # beirada do telhado
    ZA = ZT + med.altura_telhado  # topo
    ZF = 0.75                     # fim do funil
    RT = R + 0.1
    RC = 0.22
    ae = med.ang_escada
    pecas = Pecas()
    solido, barra, circulo, anel = pecas.solido, pecas.barra, pecas.circulo, pecas.anel

    def montante(nome, a, z1, z2, r1, r2, largura):
        pts = [(r1, -largura / 2), (r2, -largura / 2),
               (r2, largura / 2), (r1, largura / 2)]
        solido(nome, [loc(a, r, t, z1) for r, t in pts],
                     [loc(a, r, t, z2) for r, t in pts])

    # ---------- BASE ----------
    solido("Base", circulo(R + 0.4, -0.3), circulo(R + 0.4, 0.1))

    # ---------- PÉS E TRAVAMENTOS ----------
    angulos = [ae + 2 * math.pi * (i + 0.5) / med.pes for i in range(med.pes)]

    for a in angulos:
        montante("Pes", a, 0.1, ZB + 0.1, R - 0.04, R + 0.1, 0.14)
        montante("Pes", a, 0.1, 0.15, R - 0.12, R + 0.18, 0.28)

    for i in range(med.pes):
        a1, a2 = angulos[i], angulos[(i + 1) % med.pes]
        barra("Pes", loc(a1, R, 0, 0.3), loc(a2, R, 0, ZB - 0.25), 0.04)
        barra("Pes", loc(a2, R + 0.04, 0, 0.3),
              loc(a1, R + 0.04, 0, ZB - 0.25), 0.04)

    # cinta embaixo do corpo
    montagem = 40
    for i in range(montagem):
        a1 = 2 * math.pi * i / montagem
        a2 = 2 * math.pi * (i + 1) / montagem
        solido("Ferragem",
               [loc(a1, R - 0.03, 0, ZB - 0.15), loc(a1, R + 0.13, 0, ZB - 0.15),
                loc(a1, R + 0.13, 0, ZB + 0.15), loc(a1, R - 0.03, 0, ZB + 0.15)],
               [loc(a2, R - 0.03, 0, ZB - 0.15), loc(a2, R + 0.13, 0, ZB - 0.15),
                loc(a2, R + 0.13, 0, ZB + 0.15), loc(a2, R - 0.03, 0, ZB + 0.15)])

    # ---------- SAÍDA DO FUNIL ----------
    solido("Saida", circulo(0.18, ZF - 0.3, 12), circulo(0.18, ZF + 0.02, 12))
    solido("Saida", circulo(0.25, ZF - 0.08, 12), circulo(0.25, ZF, 12))
    barra("Saida", (0, 0, ZF - 0.2),
          loc(ae + math.pi, 0.55, 0, 0.18), 0.2)

    # ---------- MONTANTES E ANÉIS DO CORPO ----------
    for a in angulos:
        montante("Ferragem", a, ZB, ZT, R - 0.03, R + 0.07, 0.09)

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
        a = ae + math.pi / 4 + 2 * math.pi * i / med.respiros
        arco = [(0.26 * math.cos(math.pi * k / 10),
                 0.32 * math.sin(math.pi * k / 10)) for k in range(11)]
        contorno = arco + [(-0.26, -0.04), (0.26, -0.04)]
        solido("Respiros", [no_telhado(a, 0.08, t, s) for t, s in contorno],
                           [no_telhado(a, 0.30, t, s) for t, s in contorno])
        boca = [(t * 0.8, s * 0.8 + 0.01) for t, s in arco]
        solido("Escuro", [no_telhado(a, 0.075, t, s) for t, s in boca],
                         [no_telhado(a, 0.080, t, s) for t, s in boca])

    # ---------- ESCADA ----------
    piso = ZT - 0.75
    topo = ZT + 0.85
    er = R + 0.38

    for t in (-0.23, 0.23):
        barra("Escada", loc(ae, er, t, 0.1), loc(ae, er, t, topo), 0.045)

    z = 0.35
    while z < topo:
        barra("Escada", loc(ae, er, -0.23, z), loc(ae, er, 0.23, z), 0.025)
        z += 0.28

    z = ZB
    while z < ZT + 0.001:
        for t in (-0.23, 0.23):
            barra("Escada", loc(ae, R, t, z), loc(ae, er, t, z), 0.04)
        z += 1.3

    if med.gaiola:
        def aro(i, z):
            g = -math.pi / 2 + math.pi * i / 10
            return loc(ae, er + 0.62 * math.cos(g), 0.36 * math.sin(g), z)

        aros = []
        z = 2.4
        while z < topo - 0.4:
            aros.append(z)
            z += 1.4
        aros.append(topo)
        for z in aros:
            for i in range(10):
                barra("Escada", aro(i, z), aro(i + 1, z), 0.03)
            barra("Escada", loc(ae, er, -0.23, z), aro(0, z), 0.025)
            barra("Escada", loc(ae, er, 0.23, z), aro(10, z), 0.025)
        for i in (1, 3, 5, 7, 9):
            barra("Escada", aro(i, aros[0]), aro(i, topo), 0.02)

    # ---------- PLATAFORMA ----------
    T1, T2, PR = 0.38, 1.25, R + 0.75
    ts = [T1 + (T2 - T1) * i / 5 for i in range(6)]
    contorno = [(math.sqrt((R + 0.02) ** 2 - t * t), t) for t in ts]
    contorno += [(PR, T2), (PR, T1)]
    solido("Plataforma", [loc(ae, r, t, piso - 0.06) for r, t in contorno],
                         [loc(ae, r, t, piso) for r, t in contorno])

    barra("Plataforma", loc(ae, er, 0.23, piso - 0.04),
          loc(ae, er, T1, piso - 0.04), 0.05)

    r2 = math.sqrt((R + 0.02) ** 2 - T2 * T2)
    trechos = [((PR, T1), (PR, T2)), ((PR, T2), (r2, T2))]
    for (ar, at), (br, bt) in trechos:
        for alt in (0.5, 1.0):
            barra("Plataforma", loc(ae, ar, at, piso + alt),
                  loc(ae, br, bt, piso + alt), 0.04)
        for i in range(3):
            r = ar + (br - ar) * i / 2
            t = at + (bt - at) * i / 2
            barra("Plataforma", loc(ae, r, t, piso),
                  loc(ae, r, t, piso + 1.0), 0.04)

    for t in (T1 + 0.08, T2 - 0.08):
        parede = math.sqrt(R * R - t * t)
        barra("Plataforma", loc(ae, PR - 0.05, t, piso - 0.06),
              loc(ae, parede, t, piso - 0.75), 0.05)

    pecas.faixa("Parede", R, ZB, R, ZT, R)
    pecas.faixa("Funil", 0.18, ZF, R - 0.02, ZB, R)
    pecas.faixa("Telhado", RT, ZT, RC, ZA, R)

    objetos = pecas.criar("Silo_Pulmao", "Pulmao_", med.tam_textura, (0, 0, ZA))
    return repetir(objetos, med.quantidade, (0, 2 * R + med.espaco, 0))
