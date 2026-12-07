# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, metros, opcao, textura

NOME = "Armazém em arco"
ICONE = 'HOME'


class SB_ArmazemArcoMedidas(PropertyGroup):
    largura: metros("Largura", 20.0, 6.0, 60.0)
    comprimento: metros("Comprimento", 40.0, 6.0, 200.0)
    vao: metros("Distância entre pilares", 5.0, 2.0, 12.0)
    altura: metros("Altura da parede", 6.0, 2.5, 20.0)
    subida: metros("Subida do arco", 4.0, 0.5, 30.0, "Quanto o meio do telhado sobe. O limite é metade da largura")
    beiral: metros("Beiral", 0.5, 0.0, 3.0)

    claraboias: opcao("Claraboias", True, "Faixas no telhado, uma de cada lado em cada vão")
    portoes: opcao("Portões", True, "Na frente e no fundo")

    alpendre: opcao("Alpendre na frente", True)
    alpendre_lateral: opcao("Alpendre do lado", False)
    prof_alpendre: metros("Largura do alpendre", 4.0, 1.0, 12.0)

    tam_textura: textura(1.0)


GRUPOS = (
    ("largura", "comprimento", "vao", "altura", "subida", "beiral"),
    ("claraboias", "portoes"),
    ("alpendre", "alpendre_lateral", "prof_alpendre"),
    ("tam_textura",),
)


def montar(context, med):
    pecas = Pecas()
    caixa, barra, solido, perfil_y = pecas.caixa, pecas.barra, pecas.solido, pecas.perfil_y

    W, C = med.largura / 2, med.comprimento / 2
    Z0 = 0.2
    ZP = Z0 + med.altura
    f = min(max(med.subida, 0.3), W * 0.98)
    Ra = (W * W + f * f) / (2 * f)          # raio do arco
    zc = ZP + f - Ra                         # altura do centro do arco

    def z_arco(x, r=Ra):
        return zc + math.sqrt(max(r * r - x * x, 0.0))

    n = max(1, round(med.comprimento / med.vao))
    passo = med.comprimento / n

    # ---------- BASE ----------
    caixa("Base", -W - 0.25, W + 0.25, -C - 0.25, C + 0.25, 0, Z0)

    # ---------- PAREDES ----------
    e = 0.1
    for s in (-1, 1):
        x1, x2 = sorted((s * W, s * (W - e)))
        caixa("Paredes", x1, x2, -C, C, Z0, ZP)

    oitao = [(-W, Z0), (W, Z0)]
    oitao += [(W - 2 * W * i / 24, z_arco(W - 2 * W * i / 24)) for i in range(25)]
    for y1, y2 in ((-C, -C + e), (C - e, C)):
        perfil_y("Paredes", oitao, y1, y2)

    # pilares por fora, até embaixo do telhado
    zpilar = min(ZP, z_arco(min(W + 0.25, Ra * 0.995)) - 0.1)
    for k in range(n + 1):
        y = -C + k * passo
        y1, y2 = max(y - 0.15, -C - 0.15), min(y + 0.15, C + 0.15)
        for s in (-1, 1):
            x1, x2 = sorted((s * W, s * (W + 0.25)))
            caixa("Pilares", x1, x2, y1, y2, Z0, zpilar)
    for y in (-C, C):
        lado = 1 if y > 0 else -1
        for x in ((-W * 0.5, W * 0.5) if med.portoes else (-W * 0.5, 0.0, W * 0.5)):
            y1, y2 = sorted((y, y + lado * 0.2))
            caixa("Pilares", x - 0.15, x + 0.15, y1, y2, Z0, z_arco(x) - 0.2)

    # ---------- TELHADO ----------
    xe = min(W + med.beiral, Ra * 0.995)
    ye = C + med.beiral
    q = 40
    xs = [-xe + 2 * xe * i / q for i in range(q + 1)]
    esp = 0.06
    fora = [(x, z_arco(x) + 0.03) for x in xs]
    dentro = []
    for x, z in fora:
        nx, nz = x / Ra, (z - zc) / Ra
        dentro.append((x - nx * esp, z - nz * esp))
    comp = [0.0]
    for (xa, za), (xb, zb) in zip(fora, fora[1:]):
        comp.append(comp[-1] + math.hypot(xb - xa, zb - za))

    verts, faces, uvs = [], [], []

    def v(x, y, z):
        verts.append(Vector((x, y, z)))
        return len(verts) - 1

    A = [v(x, -ye, z) for x, z in fora]
    B = [v(x, ye, z) for x, z in fora]
    Ai = [v(x, -ye, z) for x, z in dentro]
    Bi = [v(x, ye, z) for x, z in dentro]
    for i in range(q):
        u1, u2 = comp[i], comp[i + 1]
        faces.append((A[i], A[i + 1], B[i + 1], B[i]))
        uvs.append([(u1, 0), (u2, 0), (u2, 2 * ye), (u1, 2 * ye)])
        faces.append((Ai[i], Bi[i], Bi[i + 1], Ai[i + 1]))
        uvs.append([(u1, 0), (u1, 2 * ye), (u2, 2 * ye), (u2, 0)])
        faces.append((A[i], Ai[i], Ai[i + 1], A[i + 1]))
        uvs.append([(u1, 0), (u1, esp), (u2, esp), (u2, 0)])
        faces.append((B[i], B[i + 1], Bi[i + 1], Bi[i]))
        uvs.append([(u1, 0), (u2, 0), (u2, esp), (u1, esp)])
    faces.append((A[0], B[0], Bi[0], Ai[0]))
    uvs.append([(0, 0), (2 * ye, 0), (2 * ye, esp), (0, esp)])
    faces.append((A[q], Ai[q], Bi[q], B[q]))
    uvs.append([(0, 0), (0, esp), (2 * ye, esp), (2 * ye, 0)])
    pecas["Telhado"] = (verts, faces)
    pecas.uvs["Telhado"] = uvs

    # ---------- CLARABOIAS ----------
    if med.claraboias:
        meio = 1.2                       # meia largura da faixa no arco
        for k in range(n):
            yc = -C + (k + 0.5) * passo
            for s in (-1, 1):
                xm = s * W * 0.4
                pts = [xm - meio + 2 * meio * i / 4 for i in range(5)]
                for xa, xb in zip(pts, pts[1:]):
                    base = [(xa, yc - 0.3, z_arco(xa) + 0.035), (xb, yc - 0.3, z_arco(xb) + 0.035),
                            (xb, yc + 0.3, z_arco(xb) + 0.035), (xa, yc + 0.3, z_arco(xa) + 0.035)]
                    topo = [(x, y, z + 0.02) for x, y, z in base]
                    solido("Claraboias", base, topo)

    # ---------- PORTÕES ----------
    if med.portoes:
        pw = min(3.0, W * 0.35)
        ph = min(4.5, med.altura * 0.7 - 0.6)
        for y1, y2 in ((-C - 0.06, -C), (C, C + 0.06)):
            caixa("Portoes", -pw, pw, y1, y2, Z0, Z0 + ph)
            yb1, yb2 = (y1 - 0.04, y1) if y1 < 0 else (y2, y2 + 0.04)
            for x1, x2 in ((-pw - 0.12, -pw), (pw, pw + 0.12), (-0.04, 0.04)):
                caixa("Molduras", x1, x2, yb1, yb2, Z0, Z0 + ph)
            caixa("Molduras", -pw - 0.12, pw + 0.12, yb1, yb2, Z0 + ph, Z0 + ph + 0.12)

    # ---------- ALPENDRES ----------
    def alpendre(p1, p2, normal, largura_parede):
        """p1 e p2 marcam a linha na parede; normal aponta para fora."""
        p1, p2, nrm = Vector(p1), Vector(p2), Vector(normal)
        prof = med.prof_alpendre
        zi = Z0 + min(med.altura * 0.7, 5.0)
        zf = zi - prof * math.tan(math.radians(12))
        a1, a2 = p1 + Vector((0, 0, zi)), p2 + Vector((0, 0, zi))
        b1, b2 = a1 + nrm * prof - Vector((0, 0, zi - zf)), a2 + nrm * prof - Vector((0, 0, zi - zf))
        sobe = Vector((0, 0, 0.05))
        solido("Alpendre", [a1, a2, b2, b1], [a1 + sobe, a2 + sobe, b2 + sobe, b1 + sobe])

        barra("Estrutura", b1 - Vector((0, 0, 0.1)), b2 - Vector((0, 0, 0.1)), 0.15)
        postes = max(1, round(largura_parede / 5.0))
        for k in range(postes + 1):
            t = k / postes
            topo = b1.lerp(b2, t) - Vector((0, 0, 0.1))
            base = Vector((topo.x, topo.y, Z0))
            barra("Estrutura", base, topo, 0.15)
            parede = a1.lerp(a2, t)
            barra("Estrutura", parede - Vector((0, 0, 0.1)), topo, 0.1)
            barra("Estrutura", parede + Vector((0, 0, 1.3)), parede.lerp(topo, 0.6) + Vector((0, 0, 0.05)), 0.04)

    if med.alpendre:
        lx = W - 0.5
        alpendre((-lx, -C - 0.05, 0), (lx, -C - 0.05, 0), (0, -1, 0), 2 * lx)
    if med.alpendre_lateral:
        ly = C - 0.5
        alpendre((-W - 0.25, ly, 0), (-W - 0.25, -ly, 0), (-1, 0, 0), 2 * ly)

    return pecas.criar("Armazem_Arco", "ArmazemArco_", med.tam_textura)
