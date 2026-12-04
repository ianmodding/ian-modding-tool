# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, metros, numero, repetir, textura

NOME = "Galpão em arco"
ICONE = 'SPHERECURVE'


class FZ_ArcoMedidas(PropertyGroup):
    largura: metros("Largura", 20.0, 2.0, 60.0, "Vão de um lado ao outro")
    flecha: metros("Subida do arco", 3.0, 0.1, 20.0, "Quanto o meio sobe. O limite é metade da largura")
    altura_trelica: metros("Altura da treliça", 0.5, 0.05, 3.0)
    divisoes: numero("Divisões por lado", 16, 1, 40)
    espessura: metros("Espessura das barras", 0.07, 0.005, 0.5)

    quantidade: numero("Tesouras", 6, 1, 30)
    distancia: metros("Distância entre elas", 5.0, 0.1, 20.0)

    tercas: numero("Terças", 9, 2, 40)
    largura_t: metros("Largura da terça", 0.06, 0.01, 0.5)
    altura_t: metros("Altura da terça", 0.12, 0.01, 0.5)
    chapa: metros("Grossura da chapa", 0.008, 0.001, 0.05)

    beiral: metros("Beiral na frente e no fundo", 0.3, 0.0, 2.0)
    beiral_lateral: metros("Beiral nas laterais", 0.5, 0.0, 2.0)
    esp_telha: metros("Espessura da telha", 0.005, 0.0005, 0.05)
    tam_textura: textura(1.0)


GRUPOS = (
    ("largura", "flecha", "altura_trelica", "divisoes", "espessura"),
    ("quantidade", "distancia"),
    ("tercas", "largura_t", "altura_t", "chapa"),
    ("beiral", "beiral_lateral", "esp_telha", "tam_textura"),
)


def montar(context, med):
    meia = med.largura / 2
    flecha = min(med.flecha, meia)
    DIVISOES = med.divisoes * 2
    R = (meia ** 2 + flecha ** 2) / (2 * flecha)
    CZ = flecha - R
    ANG = math.asin(min(1, meia / R))
    pecas = Pecas()

    def ponto(r, a, y=0.0):
        return Vector((r * math.sin(a), y, CZ + r * math.cos(a)))

    # ---------- TESOURA ----------
    verts, faces = pecas.setdefault("Tesoura", ([], []))

    def barra(a, b):
        d = (b - a).normalized()
        lado = Vector((0, 1, 0)) * med.espessura / 2
        cima = d.cross(Vector((0, 1, 0))) * med.espessura / 2
        n = len(verts)
        for p in (a, b):
            verts.extend([p + lado + cima, p - lado + cima,
                          p - lado - cima, p + lado - cima])
        for f in [(0,1,2,3), (7,6,5,4), (0,4,5,1),
                  (1,5,6,2), (2,6,7,3), (3,7,4,0)]:
            faces.append([n + i for i in f])

    angulos = [-ANG + 2 * ANG * i / DIVISOES for i in range(DIVISOES + 1)]
    baixo = [ponto(R, a) for a in angulos]
    topo = [ponto(R + med.altura_trelica, a) for a in angulos]
    meio = DIVISOES // 2

    for i in range(DIVISOES):
        barra(baixo[i], baixo[i+1])
        barra(topo[i], topo[i+1])
        perto, longe = (i + 1, i) if i < meio else (i, i + 1)
        if abs(perto - meio) % 2 == 0:
            barra(baixo[perto], topo[longe])
        else:
            barra(topo[perto], baixo[longe])

    for b, t in zip(baixo, topo):
        barra(b, t)

    # ---------- TERÇAS ----------
    y_ini = -med.beiral
    y_fim = (med.quantidade - 1) * med.distancia + med.beiral
    r_terca = R + med.altura_trelica + med.espessura / 2

    l, h, c = med.largura_t / 2, med.altura_t, med.chapa
    perfil = [(-l, 0), (l, 0), (l, h), (-l, h),
              (-l, h - c), (l - c, h - c), (l - c, c), (-l, c)]

    verts, faces = pecas.setdefault("Tercas", ([], []))
    tercas = min(med.tercas, DIVISOES + 1)
    for k in range(tercas):
        a = angulos[round(k * DIVISOES / (tercas - 1))]
        s = 1 if a <= 0 else -1
        tangente = Vector((math.cos(a), 0, -math.sin(a))) * s
        normal = Vector((math.sin(a), 0, math.cos(a)))
        n, q = len(verts), len(perfil)
        for y in (y_ini, y_fim):
            for u, w in perfil:
                verts.append(ponto(r_terca, a, y) + tangente * u + normal * w)
        for j in range(q):
            m = (j + 1) % q
            faces.append((n + j, n + m, n + q + m, n + q + j))
        faces.append(tuple(n + j for j in range(q)))
        faces.append(tuple(n + q + j for j in reversed(range(q))))

    # ---------- TELHADO ----------
    r_telha = r_terca + med.altura_t + 0.003
    ang_telha = ANG + med.beiral_lateral / r_telha
    SEG = 48

    verts, faces = pecas.setdefault("Telhado", ([], []))
    uvs = pecas.uvs.setdefault("Telhado", [])
    passo = 2 * ang_telha * r_telha / SEG
    for i in range(SEG + 1):
        a = -ang_telha + 2 * ang_telha * i / SEG
        verts.append(ponto(r_telha, a, y_ini))
        verts.append(ponto(r_telha, a, y_fim))
    for i in range(SEG):
        n = i * 2
        faces.append((n, n + 2, n + 3, n + 1))
        u, v1, v2 = y_fim - y_ini, i * passo, (i + 1) * passo
        uvs.append([(0, v1), (0, v2), (u, v2), (u, v1)])

    tesoura, tercas, telhado = pecas.criar("Galpao_Arco", "Arco_", med.tam_textura)

    for poli in telhado.data.polygons:
        poli.use_smooth = True
    mod = telhado.modifiers.new("Espessura", 'SOLIDIFY')
    mod.thickness = med.esp_telha
    mod.offset = 1

    return repetir([tesoura], med.quantidade, (0, med.distancia, 0)) + [tercas, telhado]
