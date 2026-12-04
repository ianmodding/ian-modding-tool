# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

import math

from bpy.types import PropertyGroup
from mathutils import Vector

from .comum import Pecas, metros, numero, textura

NOME = "Canos"
ICONE = 'CURVE_PATH'
AJUDA = ("Selecione os silos e o elevador,", "ou Empties, com a saída por último")

# Estruturas do add-on. Sem ponto de cano guardado, precisam de um Empty.
PREFIXOS = ("Silo_", "Pulmao_", "SiloTorre_", "Elevador_", "Secador_",
            "PeneiraC_", "Peneira_", "Armazem_")


class SB_CanosMedidas(PropertyGroup):
    raio_cano: metros("Raio do cano", 0.18, 0.01, 1.0)
    lados: numero("Lados do cano", 12, 3, 32)
    emenda: metros("Distância dos flanges", 3.0, 0.2, 10.0)
    bocal_saida: metros("Bocal na saída", 1.0, 0.0, 3.0, "Cano em pé na saída. Use 0 para não criar")
    bocal_entrada: metros("Bocal na chegada", 0.5, 0.0, 3.0, "Cano em pé na chegada. Use 0 para não criar")

    armacoes: numero("Armações por cano", 1, 0, 5, "Use 0 para criar sem armação e sem cabos")
    minimo_armacao: metros("Cano mínimo", 5.0, 0.0, 20.0, "Canos menores que isso não recebem armação")
    tam_armacao: metros("Tamanho da armação", 0.7, 0.1, 2.0, "Do cano até os cantos do quadrado")
    barra_armacao: metros("Grossura da armação", 0.06, 0.005, 0.2)
    raio_cabo: metros("Raio do cabo", 0.012, 0.002, 0.1)

    tam_textura: textura(1.0)


GRUPOS = (
    ("raio_cano", "lados", "emenda", "bocal_saida", "bocal_entrada"),
    ("armacoes", "minimo_armacao", "tam_armacao", "barra_armacao", "raio_cabo"),
    ("tam_textura",),
)


def pontos(obj, chave):
    """Pontos de cano guardados na estrutura, já na posição dela na cena."""
    v = obj.get(chave, ())
    return [obj.matrix_world @ Vector(v[i:i + 3]) for i in range(0, len(v), 3)]


def lugar(obj):
    if obj.type == 'MESH' and obj.name.startswith(PREFIXOS):
        raise ValueError("Marque o ponto com um Empty em " + obj.name)
    return obj.matrix_world.translation.copy()


def ligacoes(context, bocal):
    """Saídas e destinos, pelo que está selecionado."""
    selecionados = context.selected_objects
    origem = context.active_object
    if origem not in selecionados or "cano_chegada" in origem:
        # com um elevador na seleção, a ordem dos cliques não importa
        origem = next((o for o in selecionados if "cano_saidas" in o), None)
    if origem is None:
        raise ValueError("Selecione os silos e o elevador")

    saidas = [p + Vector((0, 0, 0.1 - bocal)) for p in pontos(origem, "cano_saidas")]
    destinos = []
    for o in selecionados:
        if o == origem or "cano_saidas" in o:
            continue
        for p in pontos(o, "cano_chegada") or [lugar(o)]:
            if all((p - d).length > 0.01 for d in destinos):    # peças do mesmo silo
                destinos.append(p)
    if not destinos:
        raise ValueError("Selecione também para onde os canos vão")
    return saidas or [lugar(origem)], destinos


def montar(context, med):
    saidas, destinos = ligacoes(context, med.bocal_saida)

    pecas = Pecas()

    def cilindro(nome, a, b, raio, lados=med.lados):
        a, b = Vector(a), Vector(b)
        if (b - a).length < 0.001:
            return
        d = (b - a).normalized()
        ref = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
        u = d.cross(ref).normalized()
        v = d.cross(u)

        verts, faces = pecas.setdefault(nome, ([], []))
        uvs = pecas.uvs.setdefault(nome, [])
        n = len(verts)
        for p in (a, b):
            for i in range(lados):
                g = 2 * math.pi * i / lados
                verts.append(p + (u * math.cos(g) + v * math.sin(g)) * raio)

        volta = 2 * math.pi * raio
        comp = (b - a).length
        for i in range(lados):
            j = (i + 1) % lados
            faces.append((n + i, n + j, n + lados + j, n + lados + i))
            u1, u2 = volta * i / lados, volta * (i + 1) / lados
            uvs.append([(u1, 0), (u2, 0), (u2, comp), (u1, comp)])

        # tampas
        circ = [(raio * math.cos(2 * math.pi * i / lados),
                 raio * math.sin(2 * math.pi * i / lados))
                for i in range(lados)]
        faces.append(tuple(n + i for i in reversed(range(lados))))
        uvs.append(list(reversed(circ)))
        faces.append(tuple(n + lados + i for i in range(lados)))
        uvs.append(circ)

    def flange(p, d, raio=med.raio_cano * 1.28, grossura=0.07):
        cilindro("Flanges", p - d * grossura / 2, p + d * grossura / 2, raio)

    # cada destino usa a saída mais perto
    ligados = [(min(saidas, key=lambda s: (s - d).length), d) for d in destinos]

    # bocal em pé na saída
    if med.bocal_saida > 0:
        for saida in saidas:
            if any(s is saida for s, _ in ligados):
                cima = saida + Vector((0, 0, med.bocal_saida))
                cilindro("Canos", saida - Vector((0, 0, 0.25)), cima, med.raio_cano * 1.1)
                flange(saida - Vector((0, 0, 0.2)), Vector((0, 0, 1)))

    for saida, fim_real in ligados:
        fim = fim_real + Vector((0, 0, med.bocal_entrada))
        comp = (fim - saida).length
        if comp < 0.1:
            continue
        d = (fim - saida).normalized()

        # cano principal
        cilindro("Canos", saida, fim, med.raio_cano)

        # bocal em pé na chegada
        if med.bocal_entrada > 0:
            cilindro("Canos", fim + Vector((0, 0, 0.12)), fim_real,
                     med.raio_cano * 1.08)
            flange(fim_real + Vector((0, 0, 0.06)), Vector((0, 0, 1)))

        # flanges
        flange(saida + d * 0.3, d)
        flange(fim - d * 0.3, d)
        s = med.emenda
        while s < comp - 0.8:
            flange(saida + d * s, d)
            s += med.emenda

        # armações e cabos
        if med.armacoes < 1 or comp < med.minimo_armacao:
            continue

        lado = d.cross(Vector((0, 0, 1)))
        if lado.length < 0.01:
            lado = Vector((1, 0, 0))
        lado.normalize()
        alto = lado.cross(d).normalized()

        h = med.tam_armacao
        direcoes = [alto, lado, -alto, -lado]
        ini_cabo = saida + d * 0.6
        fim_cabo = fim - d * 0.6
        caminhos = [[ini_cabo + q * med.raio_cano] for q in direcoes]

        for k in range(med.armacoes):
            centro = saida + d * comp * (k + 1) / (med.armacoes + 1)
            cantos = [centro + q * h for q in direcoes]
            flange(centro, d, med.raio_cano * 1.35, 0.14)
            for i in range(4):
                cilindro("Armacoes", cantos[i], cantos[(i + 1) % 4],
                         med.barra_armacao / 2, 4)
                cilindro("Armacoes", centro, cantos[i], med.barra_armacao / 2, 4)
                caminhos[i].append(cantos[i])

        for i, q in enumerate(direcoes):
            caminhos[i].append(fim_cabo + q * med.raio_cano)
            for a, b in zip(caminhos[i], caminhos[i][1:]):
                cilindro("Cabos", a, b, med.raio_cabo, 4)

    if not pecas:
        raise ValueError("A saída e os destinos estão no mesmo lugar")
    return pecas.criar("Tubulacao", "Tubo_", med.tam_textura)
