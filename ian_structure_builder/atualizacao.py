# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

"""Aviso de versão nova e atualização pelos Releases do GitHub.

Só conta os Releases com tag "structure-builder-v1.5.0", por exemplo,
porque o mesmo repositório também publica o Ian Modding Tool.
"""

import json
import os
import re
import tempfile
import threading
import urllib.request

import bpy
from bpy.types import Operator, Panel

from . import ABA, VERSAO

RELEASES_URL = "https://github.com/ianmodding/ian-modding-tool/releases"
API_URL = "https://api.github.com/repos/ianmodding/ian-modding-tool/releases?per_page=50"
PREFIXO = "structure-builder-v"
ARQUIVO = "Addon.Ian.Structure.Builder.zip"

nova = None             # {"versao": (1, 5, 0), "zip": url, "pagina": url} quando há atualização
instalada = False       # já baixou e instalou, falta reiniciar
busca = None


def ler_versao(tag):
    """Transforma "structure-builder-v1.5.0" em (1, 5, 0)."""
    numeros = [int(n) for n in re.findall(r"\d+", tag[len(PREFIXO):])[:3]]
    return tuple(numeros + [0] * (3 - len(numeros)))


def buscar_versao():
    """Procura o Release mais novo do Structure Builder. Roda fora da thread do Blender."""
    global nova
    try:
        pedido = urllib.request.Request(API_URL, headers={"User-Agent": "structure-builder"})
        with urllib.request.urlopen(pedido, timeout=10) as resposta:
            releases = json.load(resposta)
    except Exception:
        return              # sem internet ou GitHub fora do ar: fica sem aviso

    melhor = None
    for r in releases:
        tag = r.get("tag_name", "")
        if r.get("draft") or r.get("prerelease") or not tag.startswith(PREFIXO):
            continue
        zips = [a["browser_download_url"] for a in r.get("assets", []) if a.get("name") == ARQUIVO]
        if not zips:
            continue
        versao = ler_versao(tag)
        if melhor is None or versao > melhor["versao"]:
            melhor = {"versao": versao, "zip": zips[0], "pagina": r.get("html_url", RELEASES_URL)}

    if melhor and melhor["versao"] > VERSAO:
        nova = melhor


def redesenhar():
    for janela in bpy.context.window_manager.windows:
        for area in janela.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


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
    if nova:
        redesenhar()
    return None


class SB_OT_atualizar(Operator):
    bl_idname = "structure.atualizar"
    bl_label = "Atualizar agora"
    bl_description = "Baixa a versão nova do GitHub e instala no lugar desta"

    def execute(self, context):
        global instalada
        destino = os.path.join(tempfile.gettempdir(), ARQUIVO)
        try:
            pedido = urllib.request.Request(nova["zip"], headers={"User-Agent": "structure-builder"})
            with urllib.request.urlopen(pedido, timeout=30) as resposta, open(destino, "wb") as f:
                f.write(resposta.read())
            bpy.ops.preferences.addon_install(filepath=destino, overwrite=True)
        except Exception as erro:
            self.report({'ERROR'}, "Não deu para atualizar: %s. Baixe pela página do Release" % erro)
            return {'CANCELLED'}
        finally:
            if os.path.exists(destino):
                os.remove(destino)
        instalada = True
        redesenhar()
        self.report({'INFO'}, "Versão %d.%d.%d instalada. Reinicie o Blender" % nova["versao"])
        return {'FINISHED'}


class SB_PT_atualizacao(Panel):
    bl_label = "Atualização disponível"
    bl_idname = "SB_PT_atualizacao"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = ABA

    @classmethod
    def poll(cls, context):
        return nova is not None

    def draw_header(self, context):
        self.layout.label(text="", icon='INFO')

    def draw(self, context):
        col = self.layout.column(align=True)
        if instalada:
            col.label(text="Versão %d.%d.%d instalada." % nova["versao"])
            col.label(text="Reinicie o Blender para usar.")
            return
        col.label(text="Saiu a versão %d.%d.%d" % nova["versao"])
        col.label(text="Você está usando a %d.%d.%d" % VERSAO)
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("structure.atualizar", icon='IMPORT')
        self.layout.operator("wm.url_open", text="Ver o que mudou", icon='URL').url = nova["pagina"]


def register():
    bpy.utils.register_class(SB_OT_atualizar)
    bpy.utils.register_class(SB_PT_atualizacao)
    bpy.app.timers.register(verificar_atualizacao, first_interval=3.0)


def unregister():
    if bpy.app.timers.is_registered(verificar_atualizacao):
        bpy.app.timers.unregister(verificar_atualizacao)
    bpy.utils.unregister_class(SB_PT_atualizacao)
    bpy.utils.unregister_class(SB_OT_atualizar)
