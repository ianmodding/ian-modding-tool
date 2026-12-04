# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

bl_info = {
    "name": "Ian Fazenda",
    "author": "Ian Modding",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "Visualização 3D > Barra lateral (N) > Ian Fazenda",
    "description": "Cria silos, elevador, secador, canos e galpão em arco com medidas ajustáveis",
    "doc_url": "https://scriptingblender.vercel.app/fazenda/",
    "tracker_url": "https://github.com/ianmodding/ian-modding-tool/issues",
    "category": "Add Mesh",
}

import bpy
from bpy.props import PointerProperty, StringProperty
from bpy.types import Operator, Panel

from . import arco, canos, elevador, secador, silo, silo_pes, silo_torre

# A ordem daqui é a ordem dos blocos no painel.
ESTRUTURAS = {
    "silo": silo,
    "silo_pes": silo_pes,
    "silo_torre": silo_torre,
    "elevador": elevador,
    "secador": secador,
    "canos": canos,
    "arco": arco,
}


def medidas(context, chave):
    return getattr(context.scene, "fazenda_" + chave)


class FZ_OT_criar(Operator):
    bl_idname = "fazenda.criar"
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
        linha.operator("fazenda.criar", text="Criar " + modulo.NOME.lower(),
                       icon='ADD').estrutura = chave

    nome = "FZ_PT_" + chave
    return type(nome, (Panel,), {
        "bl_idname": nome,
        "bl_label": modulo.NOME,
        "bl_space_type": 'VIEW_3D',
        "bl_region_type": 'UI',
        "bl_category": "Ian Fazenda",
        "bl_options": set() if chave == "silo" else {'DEFAULT_CLOSED'},
        "draw_header": draw_header,
        "draw": draw,
    })


grupos = {chave: next(c for n, c in vars(m).items() if n.startswith("FZ_"))
          for chave, m in ESTRUTURAS.items()}
classes = [*grupos.values(), FZ_OT_criar,
           *(novo_painel(chave, m) for chave, m in ESTRUTURAS.items())]


def register():
    for c in classes:
        bpy.utils.register_class(c)
    for chave, grupo in grupos.items():
        setattr(bpy.types.Scene, "fazenda_" + chave, PointerProperty(type=grupo))


def unregister():
    for chave in grupos:
        delattr(bpy.types.Scene, "fazenda_" + chave)
    for c in reversed(classes):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    register()
