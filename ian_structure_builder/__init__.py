# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

bl_info = {
    "name": "Ian Modding – Structure Builder",
    "author": "Ian Modding",
    "version": (1, 4, 0),
    "blender": (3, 0, 0),
    "location": "Visualização 3D > Barra lateral (N) > Ian Modding – Structure Builder",
    "description": "Cria armazém, silos, elevador, secador, peneiras e canos com medidas ajustáveis",
    "doc_url": "https://scriptingblender.vercel.app/structure-builder/",
    "tracker_url": "https://github.com/ianmodding/ian-modding-tool/issues",
    "category": "Add Mesh",
}

# cópia da versão: o Blender apaga o bl_info quando o add-on é uma extensão
VERSAO = bl_info["version"]
SITE_URL = "https://scriptingblender.vercel.app/"
ABA = "Ian Modding – Structure Builder"

import os

import bpy
import bpy.utils.previews
from bpy.props import PointerProperty, StringProperty
from bpy.types import Operator, Panel

from . import (armazem, canos, elevador, elevador_plataforma, peneira,
               peneira_ciclone, secador, secador_ventilador, silo, silo_pes,
               silo_racao, silo_torre)

try:
    from . import atualizacao
except ImportError:     # não vai na extensão, onde o Blender já avisa
    atualizacao = None

# A ordem daqui é a ordem dos blocos no painel.
ESTRUTURAS = {
    "silo": silo,
    "silo_pes": silo_pes,
    "silo_torre": silo_torre,
    "silo_racao": silo_racao,
    "elevador": elevador,
    "elevador_plataforma": elevador_plataforma,
    "secador": secador,
    "secador_ventilador": secador_ventilador,
    "peneira_ciclone": peneira_ciclone,
    "peneira": peneira,
    "armazem": armazem,
    "canos": canos,
}

icones = None           # guarda o icon.png enquanto o add-on está ativo


def medidas(context, chave):
    return getattr(context.scene, "structure_" + chave)


class SB_OT_criar(Operator):
    bl_idname = "structure.criar"
    bl_label = "Criar"
    bl_description = "Cria a estrutura com as medidas do painel"
    bl_options = {'REGISTER', 'UNDO'}

    estrutura: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        if context.object and context.object.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')

        modulo = ESTRUTURAS[self.estrutura]
        try:
            objetos = modulo.montar(context, medidas(context, self.estrutura))
        except ValueError as erro:
            self.report({'ERROR'}, str(erro))
            return {'CANCELLED'}

        for o in context.selected_objects:
            o.select_set(False)
        for o in objetos:
            if modulo is not canos:     # os canos já nascem entre os objetos
                o.location += context.scene.cursor.location
            o.select_set(True)
        context.view_layer.objects.active = objetos[0]
        self.report({'INFO'}, "%s: pronto" % modulo.NOME)
        return {'FINISHED'}


def novo_painel(chave, modulo):
    def draw_header(self, context):
        self.layout.label(text="", icon=modulo.ICONE)

    def draw(self, context):
        med = medidas(context, chave)
        if hasattr(modulo, "AJUDA"):
            col = self.layout.column(align=True)
            for texto in modulo.AJUDA:
                col.label(text=texto)
        for grupo in modulo.GRUPOS:
            col = self.layout.column(align=True)
            for campo in grupo:
                col.prop(med, campo)
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("structure.criar", text="Criar " + modulo.NOME.lower(),
                       icon='ADD').estrutura = chave

    nome = "SB_PT_" + chave
    return type(nome, (Panel,), {
        "bl_idname": nome,
        "bl_label": modulo.NOME,
        "bl_space_type": 'VIEW_3D',
        "bl_region_type": 'UI',
        "bl_category": ABA,
        "bl_options": set() if chave == "silo" else {'DEFAULT_CLOSED'},
        "draw_header": draw_header,
        "draw": draw,
    })


class SB_PT_sobre(Panel):
    bl_label = "Site e apoio"
    bl_idname = "SB_PT_sobre"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = ABA
    bl_options = {'DEFAULT_CLOSED'}

    def draw_header(self, context):
        self.layout.label(text="", icon_value=icones["logo"].icon_id)

    def draw(self, context):
        col = self.layout.column(align=True)
        col.template_icon(icon_value=icones["logo"].icon_id, scale=4.0)
        col.label(text="Structure Builder v%d.%d.%d" % VERSAO)
        col.operator("wm.url_open", text="Site e downloads",
                     icon='URL').url = SITE_URL + "structure-builder/"
        col.operator("wm.url_open", text="Apoiar o projeto",
                     icon='FUND').url = SITE_URL + "#apoiar"


grupos = {chave: next(c for n, c in vars(m).items() if n.startswith("SB_"))
          for chave, m in ESTRUTURAS.items()}
classes = [*grupos.values(), SB_OT_criar,
           *(novo_painel(chave, m) for chave, m in ESTRUTURAS.items()),
           SB_PT_sobre]


def register():
    global icones
    icones = bpy.utils.previews.new()
    icones.load("logo", os.path.join(os.path.dirname(__file__), "icon.png"), 'IMAGE')
    if atualizacao:
        atualizacao.register()
    for c in classes:
        bpy.utils.register_class(c)
    for chave, grupo in grupos.items():
        setattr(bpy.types.Scene, "structure_" + chave, PointerProperty(type=grupo))


def unregister():
    for chave in grupos:
        delattr(bpy.types.Scene, "structure_" + chave)
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    if atualizacao:
        atualizacao.unregister()
    bpy.utils.previews.remove(icones)


if __name__ == "__main__":
    register()
