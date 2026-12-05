# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup

from .comum import Pecas, curva, loc, metros, numero, opcao, repetir, textura

NOME = "Silo de ração"
ICONE = 'MESH_CYLINDER'


class SB_SiloRacaoMedidas(PropertyGroup):
    raio: metros("Raio", 1.4, 0.5, 4.0)
    altura_pes: metros("Altura dos pés", 2.2, 1.0, 6.0, "Altura onde começa o corpo do silo")
    altura_corpo: metros("Altura do corpo", 5.0, 1.0, 15.0)
    altura_funil: metros("Altura do funil", 1.3, 0.3, 4.0)
    altura_telhado: metros("Altura do telhado", 0.8, 0.1, 3.0)

    quantidade: numero("Quantidade", 1, 1, 10)
    espaco: metros("Vão entre os silos", 1.5, 0.0, 10.0)

    pes: numero("Pés", 4, 3, 12)
    ondulado: opcao("Chapa ondulada", True, "Desligado, a parede fica lisa e a malha fica mais leve")
    canos: opcao("Canos", True, "Canos que descem do telhado")

    tam_textura: textura(1.0)


GRUPOS = (
    ("raio", "altura_pes", "altura_corpo", "altura_funil", "altura_telhado"),
    ("quantidade", "espaco"),
    ("pes", "ondulado", "canos"),
    ("tam_textura",),
)


def montar(context, med):
    R = med.raio
    ZB = med.altura_pes
    ZT = ZB + med.altura_corpo
    ZA = ZT + med.altura_telhado
    ZF = ZB - med.altura_funil
    RB = R + 0.45                 # base de concreto
    pecas = Pecas()
    solido, circulo, cano = pecas.solido, pecas.circulo, pecas.cano
    lados = 40

    # ---------- BASE ----------
    solido("Base", circulo(RB, 0), circulo(RB, 0.35))

    # ---------- PAREDE ----------
    if med.ondulado:
        n = max(2, round(med.altura_corpo / 0.04))
    else:
        n = 1
    verts, faces, uvs = [], [], []
    for k in range(n + 1):
        z = ZB + med.altura_corpo * k / n
        r = R + (0.025 * (0.5 - 0.5 * math.cos(2 * math.pi * k / 3)) if med.ondulado else 0)
        verts.extend(loc(2 * math.pi * i / lados, r, 0, z) for i in range(lados))
    passo = 2 * math.pi * R / lados
    for k in range(n):
        v1 = med.altura_corpo * k / n
        v2 = med.altura_corpo * (k + 1) / n
        for i in range(lados):
            j = (i + 1) % lados
            a, b = k * lados, (k + 1) * lados
            faces.append((a + i, a + j, b + j, b + i))
            uvs.append([(i * passo, v1), ((i + 1) * passo, v1),
                        ((i + 1) * passo, v2), (i * passo, v2)])
    pecas["Parede"] = (verts, faces)
    pecas.uvs["Parede"] = uvs

    # aros em cima e embaixo
    solido("Aros", circulo(R + 0.05, ZB - 0.06), circulo(R + 0.05, ZB + 0.06))
    solido("Aros", circulo(R + 0.05, ZT - 0.05), circulo(R + 0.05, ZT + 0.03))

    # ---------- TELHADO E FUNIL ----------
    pecas.faixa("Telhado", R + 0.08, ZT + 0.03, 0.2, ZA, R)
    pecas.faixa("Funil", R, ZB, 0.15, ZF, R)
    solido("Tampa", circulo(0.2, ZA - 0.02, 16), circulo(0.2, ZA + 0.06, 16))
    solido("Tampa", circulo(0.12, ZA + 0.06, 16), circulo(0.12, ZA + 0.14, 16))
    solido("Saida", circulo(0.15, ZF - 0.25, 16), circulo(0.15, ZF + 0.02, 16))

    # ---------- PÉS ----------
    angulos = [math.pi / 4 + 2 * math.pi * i / med.pes for i in range(med.pes)]
    for a in angulos:
        cano("Pes", [loc(a, R + 0.05, 0, 0.35), loc(a, R + 0.05, 0, ZB + 0.4)], 0.06, 10)
        placa = ((-0.15, -0.15), (0.15, -0.15), (0.15, 0.15), (-0.15, 0.15))
        solido("Pes", [loc(a, R + d, t, 0.35) for d, t in placa],
                      [loc(a, R + d, t, 0.38) for d, t in placa])
        meio = (ZB + ZF) / 2
        rf = 0.15 + (R - 0.15) * (meio - ZF) / (ZB - ZF)
        pecas.barra("Pes", loc(a, R + 0.02, 0, 0.6), loc(a, rf, 0, meio), 0.05)

    # ---------- CANOS ----------
    if med.canos:
        def altura_telhado(r):
            return ZT + med.altura_telhado * (R + 0.08 - r) / (R + 0.08 - 0.2)

        for a, fim in ((0.0, 0.5), (math.radians(200), ZB + med.altura_corpo * 0.35)):
            r0 = 0.2 + (R - 0.2) * 0.45
            z0 = altura_telhado(r0)
            fora = R + 0.25
            pontos = [loc(a, r0, 0, z0 - 0.05)]
            pontos += curva(loc(a, r0, 0, z0 + 0.25), loc(a, fora, 0, z0 + 0.45),
                            loc(a, fora, 0, z0 - 0.15))
            pontos.append(loc(a, fora, 0, fim))
            cano("Canos", pontos, 0.07, 12)
            for z in (ZB + 0.5, ZT - 0.5):
                if z > fim:
                    pecas.barra("Canos", loc(a, R + 0.02, 0, z), loc(a, fora, 0, z), 0.04)

    objetos = pecas.criar("Silo_Racao", "SiloRacao_", med.tam_textura)
    return repetir(objetos, med.quantidade, (2 * RB + med.espaco, 0, 0))
