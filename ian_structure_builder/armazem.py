# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, metros, numero, opcao, ret, textura

NOME = "Armazém"
ICONE = 'HOME'


class SB_ArmazemMedidas(PropertyGroup):
    largura: metros("Largura", 24.0, 10.0, 60.0)
    vaos: numero("Vãos", 12, 2, 40, "Quantos espaços entre pilares no comprimento")
    vao: metros("Distância entre pilares", 5.0, 3.5, 10.0)
    parede: metros("Altura da parede", 4.0, 2.5, 10.0)
    telhado: metros("Altura do telhado", 8.5, 1.0, 25.0, "Do topo da parede até a cumeeira")
    beiral: metros("Beiral", 0.9, 0.1, 3.0)
    onda: metros("Onda da telha", 0.5, 0.1, 2.0, "Distância entre as ondas do telhado")

    esteira: opcao("Esteira", True, "Esteira que leva o grão do elevador para dentro do armazém")
    fora: metros("Comprimento da esteira", 14.0, 4.0, 60.0, "Parte que fica para fora, até o elevador")

    ventiladores: opcao("Ventiladores", True)
    portoes: opcao("Portões do lado", True)
    lanternim: opcao("Lanternim", True, "Saída de ar em cima do telhado")

    tam_textura: textura(1.0)


GRUPOS = (
    ("largura", "vaos", "vao", "parede", "telhado", "beiral", "onda"),
    ("esteira", "fora"),
    ("ventiladores", "portoes", "lanternim"),
    ("tam_textura",),
)


def montar(context, med):
    M = med.largura / 2             # metade da largura
    C = med.vaos * med.vao / 2      # metade do comprimento
    H = med.parede
    ZC = H + med.telhado            # cumeeira
    k = med.telhado / M             # quanto o telhado sobe por metro
    esp = math.hypot(1, k)          # passa a medida da inclinação para a vertical
    pecas = Pecas()
    solido, caixa, barra, cano = pecas.solido, pecas.caixa, pecas.barra, pecas.cano

    def perfil_x(nome, pontos, x1, x2):
        """Desenho visto de lado (y, z), esticado de x1 até x2."""
        solido(nome, [(x1, y, z) for y, z in pontos], [(x2, y, z) for y, z in pontos])

    # pintura da parede: barrado embaixo, listra e o resto
    barrado = H * 0.3
    niveis = (("Barrado", 0, barrado), ("Listra", barrado, barrado + 0.15),
              ("Parede", barrado + 0.15, H))

    caixa("Piso", -C, C, -M, M, -0.3, 0.02)

    # ---------- PAREDES DO LADO ----------
    for s in (-1, 1):
        def contraforte(x1, x2, base, topo):
            for nome, z1, z2 in niveis:
                d1, d2 = (base + (topo - base) * z / H for z in (z1, z2))
                fim = z2 - d2 * k if z2 == H else z2      # não fura o telhado
                perfil_x(nome, [(s * M, z1), (s * (M + d1), z1),
                                (s * (M + d2), fim), (s * M, z2)], x1, x2)

        for i in range(med.vaos + 1):
            x = -C + i * med.vao
            contraforte(x - 0.3, x + 0.3, 0.12, 0.12)
            contraforte(x - 0.13, x + 0.13, 1.1, 0.3)
            y1, y2 = sorted((s * M, s * (M - 0.35)))
            caixa("Pilares", x - 0.2, x + 0.2, y1, y2, 0, H)

        for i in range(med.vaos):
            x1 = -C + i * med.vao
            x2 = x1 + med.vao
            m = (x1 + x2) / 2

            if med.portoes and i % 6 == 2:
                y1, y2 = sorted((s * (M - 0.08), s * (M - 0.14)))
                caixa("Portoes", x1 + 0.2, x2 - 0.2, y1, y2, 0, H)
                n = round(H / 0.22)
                for j in range(n):
                    z = H * j / n
                    perfil_x("Portoes", [(s * (M - 0.08), z + 0.02), (s * (M - 0.04), z + 0.07),
                                         (s * (M - 0.04), z + 0.15), (s * (M - 0.08), z + 0.2)],
                             x1 + 0.3, x2 - 0.3)
                continue

            y1, y2 = sorted((s * M, s * (M - 0.18)))
            for nome, z1, z2 in niveis:
                caixa(nome, x1 + 0.2, x2 - 0.2, y1, y2, z1, z2)
            z = H * 0.52
            perfil_x("Parede", [(s * M, z - 0.12), (s * (M + 0.1), z - 0.1),
                                (s * (M + 0.1), z + 0.08), (s * M, z + 0.14)],
                     x1 + 0.3, x2 - 0.3)

            if med.ventiladores and i % 2:
                yv, zv = s * (M + 1.45), 0.85
                y1, y2 = sorted((s * (M + 0.95), s * (M + 1.95)))
                caixa("Ventiladores", m - 0.6, m + 0.85, y1, y2, 0, 0.14)
                cano("Ventiladores", [(m - 0.25, yv, zv), (m + 0.2, yv, zv)], 0.52, 20)
                for x in (m - 0.25, m + 0.2):
                    cano("Ventiladores", [(x - 0.02, yv, zv), (x + 0.02, yv, zv)], 0.56, 20)
                cano("Ventiladores", [(m - 0.34, yv, zv), (m - 0.25, yv, zv)], 0.32, 20)
                cano("Escuro", [(m - 0.35, yv, zv), (m - 0.33, yv, zv)], 0.26, 20)
                y1, y2 = sorted((s * (M - 0.02), yv))
                caixa("Ventiladores", m - 0.23, m + 0.18, y1, y2, 0.36, 0.78)
                for x in (m - 0.2, m + 0.15):       # pés
                    for d in (-0.35, 0.35):
                        barra("Ventiladores", (x, yv + d, 0.14), (x, yv + d * 0.6, zv - 0.2), 0.07)
                cano("Motores", [(m + 0.3, yv, 0.5), (m + 0.75, yv, 0.5)], 0.17, 14)
                caixa("Motores", m + 0.35, m + 0.7, yv - 0.16, yv + 0.16, 0.14, 0.36)
                caixa("Ventiladores", m + 0.22, m + 0.3, yv - 0.14, yv + 0.14, 0.4, 0.95)

    # ---------- PONTAS ----------
    pv, ph = 2.4, min(H, 4.5)       # porta da frente: metade da largura e altura
    for s in (-1, 1):
        x1, x2 = sorted((s * C, s * (C - 0.18)))
        for nome, z1, z2 in niveis:
            if s < 0:
                caixa(nome, x1, x2, -M, -pv, z1, z2)
                caixa(nome, x1, x2, pv, M, z1, z2)
            else:
                caixa(nome, x1, x2, -M, M, z1, z2)
        if s < 0 and H > ph:
            caixa("Parede", x1, x2, -pv, pv, ph, H)
        perfil_x("Oitoes", [(-M, H), (M, H), (0, ZC)], x1, x2)

        n = max(2, round(M / 2.5)) * 2
        for i in range(1, n):
            y = -M + 2 * M * i / n
            if s < 0 and abs(y) < pv + 0.3:
                continue
            a, b = sorted((s * C, s * (C + 0.12)))
            caixa("Pilares", a, b, y - 0.15, y + 0.15, 0, H)

    for y in (-pv, pv):             # batentes e proteção da porta
        d = 0.25 if y > 0 else -0.25
        a, b = sorted((y, y + d))
        caixa("Pilares", -C - 0.12, -C, a, b, 0, ph)
        a, b = sorted((y + d * 0.2, y + d * 1.6))
        caixa("Protecao", -C - 0.5, -C - 0.14, a, b, 0, 1.4)
    if H > ph:
        caixa("Pilares", -C - 0.12, -C, -pv - 0.25, pv + 0.25, ph, min(H, ph + 0.25))

    # ---------- TELHADO ----------
    beiral = min(med.beiral, H * 0.4 / k)
    xi, xf = -C - 0.4, C + 0.4
    n = max(1, round((xf - xi) / med.onda))
    passo = (xf - xi) / n
    ondas = []
    for i in range(n):
        x = xi + i * passo
        ondas += [(x, 0), (x + passo * 0.5, 0), (x + passo * 0.62, 0.05), (x + passo * 0.88, 0.05)]
    ondas.append((xf, 0))

    verts, faces, uvs = [], [], []
    q = len(ondas)
    rampa = math.hypot(M + beiral, (M + beiral) * k)
    for s in (-1, 1):
        fora = Vector((0, s * k, 1)).normalized()
        base = len(verts)
        uv = []
        for desce in (0, 0.03):                       # em cima e embaixo da telha
            for y, z, v in ((s * (M + beiral), H - beiral * k, 0), (0, ZC, rampa)):
                for x, alto in ondas:
                    verts.append(Vector((x, y, z)) + fora * (alto + 0.04 - desce))
                    uv.append((x, v + desce))

        def face(*ids):
            ids = ids if s < 0 else ids[::-1]
            faces.append(tuple(base + i for i in ids))
            uvs.append([uv[i] for i in ids])

        for i in range(q - 1):
            j = i + 1
            face(i, j, q + j, q + i)
            face(3 * q + i, 3 * q + j, 2 * q + j, 2 * q + i)
            face(2 * q + i, 2 * q + j, j, i)
            face(q + i, q + j, 3 * q + j, 3 * q + i)
        u = q - 1
        face(2 * q, 0, q, 3 * q)
        face(3 * q + u, q + u, u, 2 * q + u)
    pecas["Telhado"] = (verts, faces)
    pecas.uvs["Telhado"] = uvs

    # cumeeira
    for s in (-1, 1):
        perfil_x("Cumeeira", [(0, ZC + 0.1 * esp), (s * 0.45, ZC + 0.1 * esp - 0.45 * k),
                              (s * 0.45, ZC + 0.13 * esp - 0.45 * k), (0, ZC + 0.13 * esp)], xi, xf)
    if med.lanternim:
        x1, x2 = -C + med.vao * 0.7, C - med.vao * 0.7
        caixa("Escuro", x1 + 0.05, x2 - 0.05, -0.45, 0.45, ZC - 0.45 * k, ZC + 0.4)
        perfil_x("Cumeeira", [(-0.75, ZC + 0.34), (0.75, ZC + 0.34), (0.75, ZC + 0.4),
                              (0, ZC + 0.6), (-0.75, ZC + 0.4)], x1, x2)

    # ---------- ESTRUTURA DO TELHADO ----------
    for i in range(med.vaos + 1):
        x = min(max(-C + i * med.vao, -C + 0.32), C - 0.32)
        for s in (-1, 1):
            perfil_x("Vigas", [(s * (M - 0.02), H - 0.14 * esp), (0, ZC - 0.14 * esp),
                               (0, ZC - 0.42 * esp), (s * (M - 0.02), H - 0.42 * esp)],
                     x - 0.1, x + 0.1)
    n = max(2, round(M * esp / 1.8))
    for s in (-1, 1):
        for i in range(n):
            y = M * (i + 0.5) / n
            z = ZC - y * k
            perfil_x("Vigas", [(s * (y - 0.04), z + 0.04 * k - 0.14 * esp),
                               (s * (y + 0.04), z - 0.04 * k - 0.14 * esp),
                               (s * (y + 0.04), z - 0.04 * k), (s * (y - 0.04), z + 0.04 * k)],
                     -C + 0.18, C - 0.18)

    # ---------- ESTEIRA ----------
    if med.esteira:
        L = 0.7                                       # metade da largura
        zt = ZC - L * k - 0.42 * esp - 0.45           # em cima da treliça
        zb = zt - 1.15
        ini, fim = -C - med.fora, C - med.vao * 0.7

        for y in (-L, L):
            for z in (zb, zt):
                barra("Trelica", (ini, y, z), (fim, y, z), 0.1)
        n = max(2, round((fim - ini) / 2))
        for i in range(n + 1):
            x = ini + (fim - ini) * i / n
            xp = ini + (fim - ini) * (i + 1) / n
            for y in (-L, L):
                barra("Trelica", (x, y, zb), (x, y, zt), 0.07)
                if i < n:
                    a, b = (zb, zt) if i % 2 else (zt, zb)
                    barra("Trelica", (x, y, a), (xp, y, b), 0.06)
            barra("Trelica", (x, -L, zb), (x, L, zb), 0.07)
            cano("Roletes", [(x, -0.5, zb + 0.72), (x, 0.5, zb + 0.72)], 0.06, 8)
            barra("Trelica", (x, -L, zb + 0.66), (x, L, zb + 0.66), 0.05)

        # correia, com a volta nas duas pontas
        caixa("Correia", ini + 0.3, fim - 0.3, -0.45, 0.45, zb + 0.78, zb + 0.81)
        caixa("Correia", ini + 0.3, fim - 0.3, -0.45, 0.45, zb + 0.27, zb + 0.3)
        for x in (ini + 0.3, fim - 0.3):
            cano("Correia", [(x, -0.45, zb + 0.54), (x, 0.45, zb + 0.54)], 0.27, 16)
            cano("Roletes", [(x, -L - 0.08, zb + 0.54), (x, L + 0.08, zb + 0.54)], 0.07, 10)
        cano("Motores", [(ini + 0.3, L + 0.08, zb + 0.54), (ini + 0.3, L + 0.6, zb + 0.54)], 0.2, 14)

        # cobertura do lado de fora
        arco = [Vector((0, -(L + 0.08) * math.cos(math.pi * i / 8),
                        zt + 0.05 + 0.36 * math.sin(math.pi * i / 8))) for i in range(9)]
        for a, b in zip(arco, arco[1:]):
            perfil_x("Cobertura", [(a.y, a.z), (b.y, b.z), (b.y * 0.96, b.z - 0.03),
                                   (a.y * 0.96, a.z - 0.03)], ini + 1.5, -C)

        # bica onde o elevador despeja
        solido("Bica", ret(ini + 0.55, ini + 1.25, -0.35, 0.35, zb + 0.9),
                       ret(ini + 0.3, ini + 1.5, -0.6, 0.6, zt + 0.35))
        caixa("Bica", ini + 0.26, ini + 1.54, -0.64, 0.64, zt + 0.35, zt + 0.41)
        caixa("Escuro", ini + 0.36, ini + 1.44, -0.54, 0.54, zt + 0.41, zt + 0.415)

        # passarela do lado
        px, pl = -C - 0.6, -L - 0.75
        caixa("Passarela", ini, px, pl, -L - 0.05, zb - 0.05, zb)
        n = max(2, round((px - ini) / 2))
        for alt in (0.55, 1.1):
            barra("Corrimao", (ini, pl, zb + alt), (px, pl, zb + alt), 0.045)
            for x in (ini, px):
                barra("Corrimao", (x, pl, zb + alt), (x, -L, zb + alt), 0.045)
        for i in range(n + 1):
            x = ini + (px - ini) * i / n
            barra("Corrimao", (x, pl, zb - 0.05), (x, pl, zb + 1.12), 0.05)
            barra("Passarela", (x, pl, zb - 0.07), (x, -L, zb - 0.45), 0.05)
            barra("Passarela", (x, -L, zb - 0.45), (x, -L, zb), 0.05)

        # torres
        torres = max(1, round(med.fora / 12))
        for t in range(torres):
            cx = ini + 1.4 + med.fora * t / torres
            caixa("Piso", cx - 1.1, cx + 1.1, -1.3, 1.3, -0.3, 0.05)
            cantos = [(cx - 0.7, -L), (cx + 0.7, -L), (cx + 0.7, L), (cx - 0.7, L)]
            n = max(1, round(zb / 2.4))
            for i in range(4):
                (ax, ay), (bx, by) = cantos[i], cantos[(i + 1) % 4]
                barra("Torres", (ax, ay, 0), (ax, ay, zb), 0.13)
                for j in range(n):
                    z1, z2 = zb * j / n, zb * (j + 1) / n
                    barra("Torres", (ax, ay, z2 - 0.05), (bx, by, z2 - 0.05), 0.07)
                    if j % 2:
                        z1, z2 = z2, z1
                    barra("Torres", (ax, ay, z1), (bx, by, z2), 0.06)

        # apoios da esteira por dentro
        for i in range(1, med.vaos):
            x = -C + i * med.vao
            if x < fim:
                for y in (-L, L):
                    barra("Trelica", (x, y, zt), (x, y, ZC - L * k - 0.4 * esp), 0.06)

    return pecas.criar("Armazem", "Armazem_", med.tam_textura)
