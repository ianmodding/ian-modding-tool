# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

"""Aviso de versão nova, para quem instala pelos Releases do GitHub."""

import json
import re
import threading
import urllib.request

import bpy
from bpy.types import Panel

from . import VERSAO

RELEASES_URL = "https://github.com/ianmodding/ian-modding-tool/releases"
API_URL = "https://api.github.com/repos/ianmodding/ian-modding-tool/releases/latest"

versao_nova = None      # fica com (1, 8, 0), por exemplo, quando há atualização
busca = None


def ler_versao(tag):
    """Transforma "v1.8.0" em (1, 8, 0)."""
    numeros = [int(n) for n in re.findall(r"\d+", tag)[:3]]
    return tuple(numeros + [0] * (3 - len(numeros)))


def buscar_versao():
    """Lê a última versão publicada no GitHub. Roda fora da thread do Blender."""
    global versao_nova
    try:
        with urllib.request.urlopen(API_URL, timeout=10) as resposta:
            publicada = ler_versao(json.load(resposta)["tag_name"])
    except Exception:
        return              # sem internet ou GitHub fora do ar: fica sem aviso
    if publicada > VERSAO:
        versao_nova = publicada


def verificar_atualizacao():
    """Timer: começa a busca e redesenha o painel quando ela termina."""
    global busca
    if busca is None:
        # respeita a opção "Allow Online Access" do Blender 4.2 em diante
        if not getattr(bpy.app, "online_access", True):
            return None
        busca = threading.Thread(target=buscar_versao, daemon=True)
        busca.start()
    if busca.is_alive():
        return 1.0
    if versao_nova:
        for janela in bpy.context.window_manager.windows:
            for area in janela.screen.areas:
                if area.type == 'VIEW_3D':
                    area.tag_redraw()
    return None


class IM_PT_atualizacao(Panel):
    bl_label = "Atualização disponível"
    bl_idname = "IM_PT_atualizacao"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding Tool"

    @classmethod
    def poll(cls, context):
        return versao_nova is not None

    def draw_header(self, context):
        self.layout.label(text="", icon='INFO')

    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="Saiu a versão %d.%d.%d" % versao_nova)
        col.label(text="Você está usando a %d.%d.%d" % VERSAO)
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("wm.url_open", text="Baixar atualização",
                       icon='IMPORT').url = RELEASES_URL


def register():
    bpy.utils.register_class(IM_PT_atualizacao)
    bpy.app.timers.register(verificar_atualizacao, first_interval=3.0)


def unregister():
    if bpy.app.timers.is_registered(verificar_atualizacao):
        bpy.app.timers.unregister(verificar_atualizacao)
    bpy.utils.unregister_class(IM_PT_atualizacao)
