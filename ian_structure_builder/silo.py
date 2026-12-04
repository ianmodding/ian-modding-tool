# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, graus, loc, metros, numero, opcao, repetir, textura

NOME = "Silo grande"
ICONE = 'MESH_CYLINDER'


class SB_SiloMedidas(PropertyGroup):
    raio: metros("Raio", 5.0, 2.5, 15.0)
    altura: metros("Altura da parede", 10.0, 4.0, 30.0)
    altura_telhado: metros("Altura do telhado", 2.8, 0.1, 8.0)

    quantidade: numero("Quantidade", 2, 1, 10)
    espaco: metros("Vão entre os silos", 2.0, 0.0, 10.0)

    montantes: numero("Montantes", 18, 3, 60, "Barras em pé na parede")
    nervuras: numero("Nervuras do telhado", 36, 3, 90)
    respiros: numero("Respiros", 10, 0, 20)

    gaiola: opcao("Gaiola na escada", True)
    ang_escada: graus("Posição da escada", -90)
    ventilador: opcao("Ventilador", True)
    ang_ventilador: graus("Posição do ventilador", 90)

    tam_textura: textura(2.0)


GRUPOS = (
    ("raio", "altura", "altura_telhado"),
    ("quantidade", "espaco"),
    ("montantes", "nervuras", "respiros"),
    ("gaiola", "ang_escada", "ventilador", "ang_ventilador"),
    ("tam_textura",),
)


def montar(context, med):
    R, H = med.raio, med.altura
    RT = R + 0.15             # raio da beirada do telhado
    RC = 0.55                 # raio do topo do telhado
    pecas = Pecas(lados=48)
    solido, barra, circulo, anel = pecas.solido, pecas.barra, pecas.circulo, pecas.anel

    # ---------- BASE ----------
    solido("Base", circulo(R + 0.45, -0.35), circulo(R + 0.45, 0.2))
    anel("Ferragem", R + 0.04, 0.24, 0.1)

    # ---------- med.montantes E ANÉIS ----------
    ae = med.ang_escada
    for i in range(med.montantes):
        a = ae + 2 * math.pi * (i + 0.5) / med.montantes
        solido("Ferragem",
               [loc(a, r, t, 0.2) for r, t in
                ((R - 0.03, -0.06), (R + 0.09, -0.06),
                 (R + 0.09, 0.06), (R - 0.03, 0.06))],
               [loc(a, r, t, H) for r, t in
                ((R - 0.03, -0.06), (R + 0.09, -0.06),
                 (R + 0.09, 0.06), (R - 0.03, 0.06))])

    for z in (H - 0.6, H - 2.1):
        anel("Ferragem", R + 0.12, z, 0.07)
    anel("Ferragem", R + 0.04, H, 0.1)

    # ---------- TELHADO: nervuras, tampa e respiros ----------
    inclinado = Vector((RC - RT, med.altura_telhado))
    comp = inclinado.length
    nr = med.altura_telhado / comp          # normal: parte para fora
    nz = (RT - RC) / comp               # normal: parte para cima

    def no_telhado(a, f, t, sobe):
        r = RT + (RC - RT) * f + nr * sobe
        z = H + med.altura_telhado * f + nz * sobe
        return loc(a, r, t, z)

    for i in range(med.nervuras):
        a = 2 * math.pi * i / med.nervuras
        barra("Ferragem", no_telhado(a, 0, 0, 0.025),
              no_telhado(a, 1, 0, 0.025), 0.05)

    zt = H + med.altura_telhado
    solido("Tampa", circulo(0.65, zt - 0.05, 24), circulo(0.65, zt + 0.05, 24))
    solido("Tampa", circulo(0.62, zt + 0.05, 24), circulo(0.04, zt + 0.25, 24))

    for i in range(med.respiros):
        a = ae + 2 * math.pi * (i + 0.5) / med.respiros
        arco = [(0.32 * math.cos(math.pi * k / 10),
                 0.38 * math.sin(math.pi * k / 10)) for k in range(11)]
        contorno = arco + [(-0.32, -0.04), (0.32, -0.04)]
        solido("Respiros", [no_telhado(a, 0.07, t, s) for t, s in contorno],
                           [no_telhado(a, 0.19, t, s) for t, s in contorno])
        boca = [(t * 0.8, s * 0.8 + 0.01) for t, s in arco]
        solido("Escuro", [no_telhado(a, 0.067, t, s) for t, s in boca],
                         [no_telhado(a, 0.070, t, s) for t, s in boca])

    # ---------- ESCADA ----------
    piso = H - 0.9
    topo = piso + 1.15
    er = R + 0.22

    for t in (-0.25, 0.25):
        barra("Escada", loc(ae, er, t, 0.2), loc(ae, er, t, topo), 0.05)

    z = 0.5
    while z <= piso:
        barra("Escada", loc(ae, er, -0.25, z), loc(ae, er, 0.25, z), 0.03)
        z += 0.28

    z = 1.2
    while z < piso:
        for t in (-0.25, 0.25):
            barra("Escada", loc(ae, R, t, z), loc(ae, er, t, z), 0.04)
        z += 1.8

    if med.gaiola:
        def aro(i, z):
            g = -math.pi / 2 + math.pi * i / 10
            return loc(ae, er + 0.65 * math.cos(g), 0.38 * math.sin(g), z)

        aros = []
        z = 2.4
        while z < piso - 0.4:
            aros.append(z)
            z += 0.9
        aros.append(piso - 0.05)
        for z in aros:
            for i in range(10):
                barra("Escada", aro(i, z), aro(i + 1, z), 0.035)
            barra("Escada", loc(ae, er, -0.25, z), aro(0, z), 0.03)
            barra("Escada", loc(ae, er, 0.25, z), aro(10, z), 0.03)
        for i in (1, 3, 5, 7, 9):
            barra("Escada", aro(i, aros[0]), aro(i, aros[-1]), 0.025)

    # ---------- PLATAFORMA ----------
    T1, T2, PR = 0.30, 2.30, R + 1.0
    ts = [T1 + (T2 - T1) * i / 6 for i in range(7)]
    contorno = [(math.sqrt((R + 0.02) ** 2 - t * t), t) for t in ts]
    contorno += [(PR, T2), (PR, T1)]
    solido("Plataforma", [loc(ae, r, t, piso - 0.07) for r, t in contorno],
                         [loc(ae, r, t, piso) for r, t in contorno])

    r2 = math.sqrt((R + 0.02) ** 2 - T2 * T2)
    trechos = [((PR, T1), (PR, T2), 3),
               ((PR, T2), (r2, T2), 2),
               ((PR, T1), (er + 0.1, T1), 1)]
    for (ar, at), (br, bt), n in trechos:
        for alt in (0.6, 1.15):
            barra("Plataforma", loc(ae, ar, at, piso + alt),
                  loc(ae, br, bt, piso + alt), 0.045)
        for i in range(n + 1):
            r = ar + (br - ar) * i / n
            t = at + (bt - at) * i / n
            barra("Plataforma", loc(ae, r, t, piso),
                  loc(ae, r, t, piso + 1.15), 0.045)

    for t in (T1 + 0.1, (T1 + T2) / 2, T2 - 0.1):
        parede = math.sqrt(R * R - t * t)
        barra("Plataforma", loc(ae, PR - 0.05, t, piso - 0.07),
              loc(ae, parede, t, piso - 1.0), 0.07)

    # ---------- med.ventilador ----------
    if med.ventilador:
        av = med.ang_ventilador

        def bloco(nome, r1, r2, t1, t2, z1, z2):
            pts = [(r1, t1), (r2, t1), (r2, t2), (r1, t2)]
            solido(nome, [loc(av, r, t, z1) for r, t in pts],
                         [loc(av, r, t, z2) for r, t in pts])

        def disco(nome, cr, cz, raio, t1, t2):
            pts = [(cr + raio * math.cos(2 * math.pi * i / 20),
                    cz + raio * math.sin(2 * math.pi * i / 20))
                   for i in range(20)]
            solido(nome, [loc(av, r, t1, z) for r, z in pts],
                         [loc(av, r, t2, z) for r, z in pts])

        cr, cz = R + 1.35, 1.05
        bloco("Base", R + 0.3, R + 2.75, -0.75, 0.75, -0.35, 0.12)

        disco("Ventilador", cr, cz, 0.72, -0.35, 0.35)        # caracol
        for s in (-1, 1):
            disco("Ventilador", cr, cz, 0.42, s * 0.34, s * 0.42)
            disco("Escuro", cr, cz, 0.30, s * 0.41, s * 0.43)

        bloco("Ventilador", R - 0.05, cr, -0.32, 0.32, 0.4, 0.95)   # duto
        bloco("Ferragem", R - 0.02, R + 0.14, -0.45, 0.45, 0.3, 1.1)

        for t in (-0.3, 0.3):                                   # pés
            for r in (cr - 0.4, cr + 0.4):
                barra("Ferragem", loc(av, r, t, 0.12),
                      loc(av, r, t, 0.55), 0.09)

        disco("Motor", R + 2.4, 0.45, 0.24, -0.25, 0.3)
        disco("Motor", R + 2.4, 0.45, 0.17, 0.3, 0.45)
        bloco("Ferragem", R + 2.15, R + 2.65, -0.3, 0.3, 0.12, 0.24)

    pecas.faixa("Parede", R, 0.2, R, H, R, 72)
    pecas.faixa("Telhado", RT, H, RC, zt, R, 72)

    objetos = pecas.criar("Silos", "Silo_", med.tam_textura, (0, 0, zt + 0.1))
    return repetir(objetos, med.quantidade, (2 * R + med.espaco, 0, 0))
