# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup

from .comum import Pecas, graus, loc, metros, numero, opcao, repetir, textura

NOME = "Silo grande"
ICONE = 'MESH_CAPSULE'


class SB_SiloGrandeMedidas(PropertyGroup):
    raio: metros("Raio", 4.5, 1.5, 15.0)
    altura: metros("Altura da parede", 9.0, 2.0, 30.0)
    inclinacao: graus("Inclinação do telhado", 28)

    quantidade: numero("Quantidade", 2, 1, 10)
    espaco: metros("Vão entre os silos", 1.5, 0.0, 20.0)

    chapa: metros("Altura das chapas", 1.0, 0.3, 3.0, "Distância entre as emendas da parede")
    montantes: numero("Montantes", 12, 0, 80, "Reforços em pé por fora da parede")
    ondulado: opcao("Chapa ondulada", False, "Faz a ondulação na malha. O modelo fica bem mais pesado")
    nervuras: numero("Nervuras do telhado", 32, 0, 120)
    respiros: numero("Respiros", 4, 0, 16)

    escada: opcao("Escada", True)
    gaiola: opcao("Gaiola na escada", True)
    escada_telhado: opcao("Escada no telhado", True)
    ang_escada: graus("Posição da escada", -90)
    porta: opcao("Porta de inspeção", True)

    tam_textura: textura(2.0)


GRUPOS = (
    ("raio", "altura", "inclinacao"),
    ("quantidade", "espaco"),
    ("chapa", "montantes", "ondulado", "nervuras", "respiros"),
    ("escada", "gaiola", "escada_telhado", "ang_escada", "porta"),
    ("tam_textura",),
)


def montar(context, med):
    R = med.raio
    Z0 = 0.3                          # topo da base de concreto
    ZT = Z0 + med.altura              # topo da parede
    RE = R + 0.2                      # beiral do telhado
    RC = 0.55                         # colar do topo
    inclinacao = math.tan(min(max(med.inclinacao, math.radians(5)), math.radians(60)))
    ZA = ZT + (RE - RC) * inclinacao  # topo do telhado
    ae = med.ang_escada
    L = max(32, min(96, round(2 * math.pi * R / 0.6)))     # lados dos círculos

    pecas = Pecas(L)
    solido, barra, circulo = pecas.solido, pecas.barra, pecas.circulo

    def z_telhado(r):
        return ZT + (RE - r) * inclinacao

    def faixa_radial(nome, a, r1, r2, t1, t2, z1, z2):
        pts = [(r1, t1), (r2, t1), (r2, t2), (r1, t2)]
        solido(nome, [loc(a, r, t, z1) for r, t in pts],
                     [loc(a, r, t, z2) for r, t in pts])

    # ---------- BASE ----------
    RB = R + 0.35
    solido("Base", circulo(RB, 0), circulo(RB, Z0))

    # ---------- PAREDE ----------
    if med.ondulado:
        n = max(3, round(med.altura / 0.05))
    else:
        n = 1
    verts, faces, uvs = [], [], []
    for k in range(n + 1):
        z = Z0 + med.altura * k / n
        r = R + (0.03 * (0.5 - 0.5 * math.cos(2 * math.pi * k / 3)) if med.ondulado else 0)
        verts.extend(loc(2 * math.pi * i / L, r, 0, z) for i in range(L))
    passo = 2 * math.pi * R / L
    for k in range(n):
        v1, v2 = med.altura * k / n, med.altura * (k + 1) / n
        a, b = k * L, (k + 1) * L
        for i in range(L):
            j = (i + 1) % L
            faces.append((a + i, a + j, b + j, b + i))
            uvs.append([(i * passo, v1), ((i + 1) * passo, v1),
                        ((i + 1) * passo, v2), (i * passo, v2)])
    pecas["Parede"] = (verts, faces)
    pecas.uvs["Parede"] = uvs

    # emendas das chapas
    solido("Emendas", circulo(R + 0.05, Z0), circulo(R + 0.05, Z0 + 0.15))
    solido("Emendas", circulo(R + 0.05, ZT - 0.12), circulo(R + 0.05, ZT))
    z = Z0 + med.chapa
    while z < ZT - 0.3:
        solido("Emendas", circulo(R + 0.035, z - 0.02), circulo(R + 0.035, z + 0.02))
        z += med.chapa

    # montantes
    for i in range(med.montantes):
        a = ae + 2 * math.pi * (i + 0.5) / med.montantes
        faixa_radial("Montantes", a, R, R + 0.05, -0.04, 0.04, Z0 + 0.15, ZT - 0.12)

    # ---------- TELHADO ----------
    pecas.faixa("Telhado", RE, ZT, RC, ZA, R, L)
    solido("Beiral", circulo(RE + 0.02, ZT - 0.1), circulo(RE + 0.02, ZT + 0.01))
    solido("Topo", circulo(RC, ZA - 0.05, 16), circulo(RC, ZA + 0.35, 16))
    solido("Topo", circulo(RC + 0.12, ZA + 0.35, 16), circulo(RC + 0.12, ZA + 0.43, 16))

    for i in range(med.nervuras):
        a = 2 * math.pi * i / med.nervuras
        barra("Nervuras", loc(a, RE - 0.05, 0, z_telhado(RE - 0.05) + 0.03),
              loc(a, RC, 0, ZA + 0.03), 0.04)

    for i in range(med.respiros):
        a = ae + 2 * math.pi * (i + 0.5) / med.respiros
        r1 = RC + (RE - RC) * 0.55
        r2 = r1 - 0.4
        base = [loc(a, r, t, z_telhado(r) - 0.03)
                for r, t in ((r1, -0.18), (r1, 0.18), (r2, 0.18), (r2, -0.18))]
        topo = [loc(a, r, t, z_telhado(r2) + 0.12)
                for r, t in ((r1, -0.18), (r1, 0.18), (r2, 0.18), (r2, -0.18))]
        solido("Respiros", base, topo)

    # ---------- PORTA DE INSPEÇÃO ----------
    if med.porta:
        a = ae + math.pi / 2
        faixa_radial("Porta", a, R - 0.02, R + 0.08, -0.4, 0.4, Z0 + 0.3, Z0 + 1.4)
        for z in (Z0 + 0.55, Z0 + 1.15):
            faixa_radial("Porta", a, R + 0.08, R + 0.13, 0.15, 0.3, z - 0.06, z + 0.06)

    # ---------- ESCADA DA PAREDE ----------
    RL = R + 0.3                      # linha da escada
    if med.escada:
        fim = ZT + 1.0
        for t in (-0.22, 0.22):
            barra("Escada", loc(ae, RL, t, Z0), loc(ae, RL, t, fim), 0.05)
        z = Z0 + 0.3
        while z < ZT:
            barra("Escada", loc(ae, RL, -0.22, z), loc(ae, RL, 0.22, z), 0.03)
            z += 0.3
        z = Z0 + 1.5
        while z < ZT:
            for t in (-0.22, 0.22):
                barra("Escada", loc(ae, R + 0.07, t, z), loc(ae, RL, t, z), 0.04)
            z += 2.0

        if med.gaiola:
            def aro(i, z):
                th = math.pi * i / 8
                return loc(ae, RL + 0.65 * math.sin(th), -0.38 * math.cos(th), z)

            alturas = []
            z = Z0 + 2.4
            while z < fim - 0.3:
                alturas.append(z)
                z += 1.0
            alturas.append(fim)
            for z in alturas:
                for i in range(8):
                    barra("Escada", aro(i, z), aro(i + 1, z), 0.035)
                barra("Escada", loc(ae, RL, -0.22, z), aro(0, z), 0.03)
                barra("Escada", loc(ae, RL, 0.22, z), aro(8, z), 0.03)
            for i in (1, 3, 4, 5, 7):
                barra("Escada", aro(i, alturas[0]), aro(i, fim), 0.025)

        # patamar no beiral
        faixa_radial("Patamar", ae, R - 0.05, RL + 0.45, -0.6, 0.6, ZT - 0.06, ZT)
        for t in (-0.6, 0.6):
            barra("Corrimao", loc(ae, RL + 0.45, t, ZT), loc(ae, RL + 0.45, t, ZT + 1.0), 0.05)
            barra("Corrimao", loc(ae, R, t, ZT + 1.0), loc(ae, RL + 0.45, t, ZT + 1.0), 0.05)
        barra("Corrimao", loc(ae, RL + 0.45, -0.6, ZT + 1.0),
              loc(ae, RL + 0.45, -0.3, ZT + 1.0), 0.05)
        barra("Corrimao", loc(ae, RL + 0.45, 0.3, ZT + 1.0),
              loc(ae, RL + 0.45, 0.6, ZT + 1.0), 0.05)

    # ---------- ESCADA DO TELHADO ----------
    if med.escada_telhado:
        r1, r2 = RE - 0.1, RC + 0.25
        acima = 0.12
        for t in (-0.3, 0.3):
            barra("Escada", loc(ae, r1, t, z_telhado(r1) + acima),
                  loc(ae, r2, t, z_telhado(r2) + acima), 0.05)
        comprimento = (r1 - r2) * math.sqrt(1 + inclinacao ** 2)
        degraus = max(1, int(comprimento / 0.35))
        for k in range(degraus + 1):
            r = r1 - (r1 - r2) * k / degraus
            barra("Escada", loc(ae, r, -0.3, z_telhado(r) + acima),
                  loc(ae, r, 0.3, z_telhado(r) + acima), 0.04)
        postes = max(1, round(comprimento / 1.5))
        for t in (-0.35, 0.35):
            for k in range(postes + 1):
                r = r1 - (r1 - r2) * k / postes
                barra("Corrimao", loc(ae, r, t, z_telhado(r)),
                      loc(ae, r, t, z_telhado(r) + 1.0), 0.04)
            barra("Corrimao", loc(ae, r1, t, z_telhado(r1) + 1.0),
                  loc(ae, r2, t, z_telhado(r2) + 1.0), 0.04)

    objetos = pecas.criar("Silo_Grande", "SiloGrande_", med.tam_textura)
    return repetir(objetos, med.quantidade, (2 * RB + med.espaco, 0, 0))
