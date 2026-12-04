# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

"""Galpão em arco: tesouras curvas, terças e telhado."""

import math

import bmesh
import bpy
from bpy.props import BoolProperty, FloatProperty, IntProperty
from bpy.types import Operator, Panel, PropertyGroup
from mathutils import Vector


def metros(nome, padrao, minimo, maximo, dica=""):
    return FloatProperty(name=nome, description=dica, default=padrao, min=minimo,
                         soft_max=maximo, precision=3, unit='LENGTH')


def numero(nome, padrao, minimo, maximo, dica=""):
    return IntProperty(name=nome, description=dica, default=padrao, min=minimo,
                       soft_max=maximo)


class IM_ArcoProps(PropertyGroup):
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
    tam_textura: metros("Tamanho da textura", 1.0, 0.01, 10.0,
                        "Metros que a textura cobre antes de repetir")
    no_cursor: BoolProperty(
        name="Começar no cursor 3D",
        description="Cria o galpão no cursor 3D. "
                    "Desligado, começa na origem da cena",
        default=True)


GRUPOS = (
    ("largura", "flecha", "altura_trelica", "divisoes", "espessura"),
    ("quantidade", "distancia"),
    ("tercas", "largura_t", "altura_t", "chapa"),
    ("beiral", "beiral_lateral", "esp_telha", "tam_textura"),
)


def construir_arco(med):
    """Devolve tesoura, terças e telhado como (vértices, faces), e o UV do telhado."""
    meia = med.largura / 2
    flecha = min(med.flecha, meia)
    DIVISOES = med.divisoes * 2
    R = (meia ** 2 + flecha ** 2) / (2 * flecha)
    CZ = flecha - R
    ANG = math.asin(min(1, meia / R))

    def ponto(r, a, y=0.0):
        return Vector((r * math.sin(a), y, CZ + r * math.cos(a)))

    # ---------- TESOURA ----------
    verts, faces = tesoura = [], []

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

    verts, faces = tercas = [], []
    total = min(med.tercas, DIVISOES + 1)
    for k in range(total):
        a = angulos[round(k * DIVISOES / (total - 1))]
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

    verts, faces = telhado = [], []
    uvs = []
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

    return tesoura, tercas, telhado, uvs


def criar_malha(nome, verts, faces):
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(malha)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(malha)
    bm.free()
    return malha


def criar_telha(nome, verts, faces, uvs, tam_textura):
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(verts, [], faces)
    camada = malha.uv_layers.new(name="UVMap")
    for poli, coords in zip(malha.polygons, uvs):
        poli.use_smooth = True
        for li, (u, v) in zip(poli.loop_indices, coords):
            camada.data[li].uv = (u / tam_textura, v / tam_textura)
    malha.update()
    return malha


class IM_OT_criar_arco(Operator):
    bl_idname = "im.criar_arco"
    bl_label = "Criar galpão em arco"
    bl_description = "Cria as tesouras curvas, as terças e o telhado com as medidas do painel"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        med = context.scene.im_arco
        if context.object and context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        tesoura, tercas, telhado, uvs = construir_arco(med)
        malha = criar_malha("Tesoura_Arco", *tesoura)
        objetos = [bpy.data.objects.new("Tesoura_Arco", malha)
                   for _ in range(med.quantidade)]
        for i, o in enumerate(objetos):
            o.location.y = i * med.distancia

        objetos.append(bpy.data.objects.new(
            "Tercas_Arco", criar_malha("Tercas_Arco", *tercas)))
        telha = bpy.data.objects.new(
            "Telhado_Arco", criar_telha("Telhado_Arco", *telhado, uvs, med.tam_textura))
        mod = telha.modifiers.new("Espessura", 'SOLIDIFY')
        mod.thickness = med.esp_telha
        mod.offset = 1
        objetos.append(telha)

        colecao = bpy.data.collections.new("Galpao_Arco")
        context.scene.collection.children.link(colecao)
        for o in context.selected_objects:
            o.select_set(False)
        for o in objetos:
            if med.no_cursor:
                o.location += context.scene.cursor.location
            colecao.objects.link(o)
            o.select_set(True)
        context.view_layer.objects.active = objetos[0]
        self.report({'INFO'}, "Galpão em arco criado")
        return {'FINISHED'}


class IM_PT_arco(Panel):
    bl_label = "Galpão em arco"
    bl_idname = "IM_PT_arco"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding Tool"
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        self.layout.label(text="", icon='SPHERECURVE')

    def draw(self, context):
        med = context.scene.im_arco
        for grupo in GRUPOS:
            col = self.layout.column(align=True)
            for campo in grupo:
                col.prop(med, campo)
        self.layout.prop(med, "no_cursor")
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("im.criar_arco", icon='ADD')
