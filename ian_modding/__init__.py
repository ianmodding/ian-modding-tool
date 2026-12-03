bl_info = {
    "name": "Ian Modding Tool",
    "author": "Ian Modding",
    "version": (1, 6, 0),
    "blender": (3, 0, 0),
    "location": "Visualização 3D > Barra lateral (N) > Ian Modding",
    "description": "Cria tesouras, terças, telhado e pilares com medidas ajustáveis e corrige as faces atravessadas",
    "category": "Add Mesh",
}

import bpy
import bmesh
from bpy.props import (BoolProperty, FloatProperty, IntProperty,
                       PointerProperty, StringProperty)
from bpy.types import Operator, Panel, PropertyGroup, AddonPreferences
from mathutils import Vector

try:
    from . import licenca
except ImportError:  # teste fora do Blender
    import licenca


# ---------------------------------------------------------------------------
# Medidas
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Licença
# ---------------------------------------------------------------------------

def _prefs(context):
    item = context.preferences.addons.get(__package__ or __name__)
    return item.preferences if item else None


def comprador(context):
    """E-mail do comprador se a licença for válida, senão None."""
    prefs = _prefs(context)
    return licenca.verificar(prefs.chave) if prefs else None


def licenciado(context):
    return comprador(context) is not None


MSG_SEM_LICENCA = "Ative a licença no painel Ian Modding > Licença"


class IM_Preferencias(AddonPreferences):
    bl_idname = __package__ or __name__

    chave: StringProperty(
        name="Chave de licença",
        description="Cole aqui a chave que você recebeu por e-mail")

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "chave")
        email = licenca.verificar(self.chave)
        if email:
            col.label(text="Licenciado para: " + email, icon='CHECKMARK')
        else:
            col.label(text="Chave inválida ou vazia", icon='ERROR')


class IM_OT_ativar_licenca(Operator):
    bl_idname = "im.ativar_licenca"
    bl_label = "Ativar"
    bl_description = "Confere a chave de licença colada no campo"

    def execute(self, context):
        if licenciado(context):
            self.report({'INFO'}, "Licença ativada")
            try:
                bpy.ops.wm.save_userpref()
            except Exception:
                pass
            return {'FINISHED'}
        self.report({'ERROR'}, "Chave inválida. Confira se colou ela inteira")
        return {'CANCELLED'}


class IM_PT_licenca(Panel):
    bl_label = "Licença"
    bl_idname = "IM_PT_licenca"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"

    def draw_header(self, context):
        self.layout.label(text="", icon='KEYINGSET')

    def draw(self, context):
        col = self.layout.column(align=True)
        email = comprador(context)
        if email:
            col.label(text="Licenciado para:", icon='CHECKMARK')
            col.label(text=email)
            return
        col.label(text="Cole a chave que você recebeu:")
        col.prop(_prefs(context), "chave", text="")
        linha = col.row()
        linha.scale_y = 1.3
        linha.operator("im.ativar_licenca", icon='CHECKMARK')


class IM_TesouraProps(PropertyGroup):
    largura: FloatProperty(
        name="Largura", description="Largura do galpão, de uma ponta à outra",
        default=23.0, min=1.0, soft_max=60.0, unit='LENGTH')
    subida: FloatProperty(
        name="Subida do telhado",
        description="Quanto o meio da tesoura sobe em relação às pontas",
        default=1.8, min=0.0, soft_max=10.0, unit='LENGTH')

    altura_ponta: FloatProperty(
        name="Altura nas pontas", description="Altura da treliça nas pontas",
        default=0.9, min=0.05, soft_max=5.0, unit='LENGTH')
    altura_meio: FloatProperty(
        name="Altura no meio", description="Altura da treliça no meio",
        default=1.6, min=0.05, soft_max=5.0, unit='LENGTH')
    divisoes: IntProperty(
        name="Divisões por lado",
        description="Quadros da treliça em cada lado, com diagonais em Λ",
        default=6, min=1, soft_max=30)
    espessura: FloatProperty(
        name="Espessura das barras", description="Grossura das barras",
        default=0.15, min=0.005, soft_max=0.5, unit='LENGTH')

    quantidade: IntProperty(
        name="Quantidade", description="Número de tesouras",
        default=1, min=1, soft_max=50)
    distancia: FloatProperty(
        name="Distância entre elas", description="Espaço entre as tesouras",
        default=5.0, min=0.1, soft_max=30.0, unit='LENGTH')
    no_cursor: BoolProperty(
        name="Começar no cursor 3D",
        description="Cria a primeira tesoura no cursor 3D. "
                    "Desligado, começa na origem da cena",
        default=True)


class IM_TercaProps(PropertyGroup):
    por_lado: IntProperty(
        name="Terças por lado",
        description="Terças em cada lado do telhado",
        default=6, min=1, soft_max=20)

    largura: FloatProperty(
        name="Largura", description="Largura da terça",
        default=0.06, min=0.01, soft_max=0.5, unit='LENGTH')
    altura: FloatProperty(
        name="Altura", description="Altura da terça",
        default=0.12, min=0.01, soft_max=0.5, unit='LENGTH')
    chapa: FloatProperty(
        name="Grossura da chapa", description="Grossura da chapa do perfil em U",
        default=0.012, min=0.001, soft_max=0.05, unit='LENGTH')

    beiral: FloatProperty(
        name="Beiral nas pontas",
        description="Quanto a terça passa da primeira e da última tesoura",
        default=0.1, min=0.0, soft_max=2.0, unit='LENGTH')
    recuo_topo: FloatProperty(
        name="Distância até o bico",
        description="Distância da última terça até o bico do telhado",
        default=0.2, min=0.0, soft_max=3.0, unit='LENGTH')
    recuo_ponta: FloatProperty(
        name="Distância até a beirada",
        description="Distância da primeira terça até a beirada do telhado",
        default=0.1, min=0.0, soft_max=3.0, unit='LENGTH')


class IM_TelhadoProps(PropertyGroup):
    altura_t: FloatProperty(
        name="Altura das terças",
        description="Use o mesmo valor da altura das terças",
        default=0.12, min=0.0, soft_max=0.5, unit='LENGTH')
    beiral: FloatProperty(
        name="Beiral na frente e no fundo",
        description="Quanto a telha passa da primeira e da última tesoura. "
                    "Use o mesmo valor do beiral das terças",
        default=0.3, min=0.0, soft_max=2.0, unit='LENGTH')
    beiral_lateral: FloatProperty(
        name="Beiral nas laterais",
        description="Quanto a telha passa nas laterais",
        default=0.2, min=0.0, soft_max=2.0, unit='LENGTH')
    espessura: FloatProperty(
        name="Espessura da telha", description="Grossura da telha",
        default=0.005, min=0.0005, soft_max=0.05, unit='LENGTH')
    cumeeira: FloatProperty(
        name="Largura da cumeeira",
        description="Largura de cada lado da cumeeira",
        default=0.25, min=0.01, soft_max=1.0, unit='LENGTH')
    tam_textura: FloatProperty(
        name="Tamanho da textura",
        description="Metros que a textura cobre antes de repetir",
        default=1.0, min=0.01, soft_max=10.0, unit='LENGTH')


class IM_PilarProps(PropertyGroup):
    altura: FloatProperty(
        name="Altura", description="Altura do pilar",
        default=6.0, min=0.5, soft_max=30.0, unit='LENGTH')
    largura: FloatProperty(
        name="Largura", description="Largura do pilar, entre as duas barras",
        default=0.6, min=0.1, soft_max=3.0, unit='LENGTH')
    divisoes: IntProperty(
        name="Quadros", description="Quantidade de quadros da treliça",
        default=6, min=1, soft_max=40)
    espessura: FloatProperty(
        name="Espessura das barras", description="Grossura das barras",
        default=0.08, min=0.005, soft_max=0.5, unit='LENGTH')

    quantidade: IntProperty(
        name="Quantidade", description="Número de pilares",
        default=4, min=1, soft_max=50)
    distancia: FloatProperty(
        name="Distância entre eles", description="Espaço entre os pilares",
        default=5.0, min=0.1, soft_max=30.0, unit='LENGTH')
    no_cursor: BoolProperty(
        name="Começar no cursor 3D",
        description="Cria o primeiro pilar no cursor 3D. "
                    "Desligado, começa na origem da cena",
        default=True)


# ---------------------------------------------------------------------------
# Geometria
# ---------------------------------------------------------------------------

def adicionar_barra(verts, faces, a, b, espessura):
    """Acrescenta uma barra de seção quadrada indo de a até b."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    lado = Vector((0, 1, 0)) * espessura / 2
    cima = d.cross(Vector((0, 1, 0))) * espessura / 2
    n = len(verts)
    for ponto in (a, b):
        verts.extend([ponto + lado + cima, ponto - lado + cima,
                      ponto - lado - cima, ponto + lado - cima])
    for f in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
              (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        faces.append([n + i for i in f])


def barras_por_tesoura(divisoes):
    # banzo de baixo + banzo de cima + diagonais + montantes
    return 2 * divisoes * 3 + (2 * divisoes + 1)


def barras_por_pilar(divisoes):
    # duas barras em pé + travessas + diagonais
    return 2 + (divisoes + 1) + divisoes


def construir_malha(p):
    """Devolve (vertices, faces) de uma tesoura, no plano XZ."""
    verts, faces = [], []

    def barra(a, b):
        adicionar_barra(verts, faces, a, b, p.espessura)

    D = p.divisoes
    baixo, topo = [], []
    for i in range(D * 2 + 1):
        x = -p.largura / 2 + i * p.largura / (D * 2)
        t = 1 - abs(x) / (p.largura / 2)
        z = p.subida * t
        baixo.append((x, 0, z))
        topo.append((x, 0, z + p.altura_ponta
                     + (p.altura_meio - p.altura_ponta) * t))

    # banzos e diagonais
    for i in range(D * 2):
        barra(baixo[i], baixo[i + 1])
        barra(topo[i], topo[i + 1])

        # "perto" é o ponto mais próximo do centro
        if i < D:
            perto, longe = i + 1, i
        else:
            perto, longe = i, i + 1

        if abs(perto - D) % 2 == 0:
            barra(baixo[perto], topo[longe])
        else:
            barra(topo[perto], baixo[longe])

    # barras em pé
    for b, c in zip(baixo, topo):
        barra(b, c)

    return verts, faces


def construir_pilar(p):
    """Devolve (vertices, faces) de um pilar treliçado, no plano XZ."""
    verts, faces = [], []

    def barra(a, b):
        adicionar_barra(verts, faces, a, b, p.espessura)

    esq = -p.largura / 2
    dire = p.largura / 2
    passo = p.altura / p.divisoes

    # duas barras em pé
    barra((esq, 0, 0), (esq, 0, p.altura))
    barra((dire, 0, 0), (dire, 0, p.altura))

    # travessas retas
    for i in range(p.divisoes + 1):
        z = i * passo
        barra((esq, 0, z), (dire, 0, z))

    # diagonais em zigue-zague
    for i in range(p.divisoes):
        z1, z2 = i * passo, (i + 1) * passo
        if i % 2 == 0:
            barra((esq, 0, z1), (dire, 0, z2))
        else:
            barra((dire, 0, z1), (esq, 0, z2))

    return verts, faces


def construir_tercas(pts, p):
    """Devolve (vertices, faces) das terças em U sobre as tesouras.

    pts: pontos das tesouras no espaço do mundo.
    As tesouras vão de um lado ao outro no eixo X e ficam em fila no eixo Y.
    """
    x_min = min(v.x for v in pts)
    x_max = max(v.x for v in pts)
    if x_max - x_min < 0.01:
        raise ValueError("As tesouras precisam ter largura no eixo X")
    x_meio = (x_min + x_max) / 2
    y_ini = min(v.y for v in pts) - p.beiral
    y_fim = max(v.y for v in pts) + p.beiral
    z_meio = max(v.z for v in pts)

    verts, faces = [], []

    # formato em U
    l, h, c = p.largura / 2, p.altura, p.chapa
    perfil = [(-l, 0), (l, 0), (l, h), (-l, h),
              (-l, h - c), (l - c, h - c), (l - c, c), (-l, c)]

    for x_ponta in (x_min, x_max):
        z_ponta = max(v.z for v in pts if abs(v.x - x_ponta) < 0.15)

        inicio = Vector((x_ponta, 0, z_ponta))
        fim = Vector((x_meio, 0, z_meio))
        comprimento = (fim - inicio).length
        rampa = (fim - inicio).normalized()
        normal = Vector((-rampa.z, 0, rampa.x))
        if normal.z < 0:
            normal.negate()

        for i in range(p.por_lado):
            fator = i / max(p.por_lado - 1, 1)
            dist = p.recuo_ponta + fator * (
                comprimento - p.recuo_ponta - p.recuo_topo)
            centro = inicio + rampa * dist

            n, q = len(verts), len(perfil)
            for y in (y_ini, y_fim):
                for u, w in perfil:
                    ponto = centro + rampa * u + normal * w
                    verts.append((ponto.x, y, ponto.z))

            for j in range(q):
                k = (j + 1) % q
                faces.append((n + j, n + k, n + q + k, n + q + j))
            faces.append(tuple(n + j for j in range(q)))
            faces.append(tuple(n + q + j for j in reversed(range(q))))

    return verts, faces


def construir_telhado(pts, p):
    """Devolve a telha lisa e a cumeeira, cada uma como (vertices, faces, uvs).

    pts: pontos das tesouras no espaço do mundo.
    Os uvs saem em metros; quem cria o objeto divide pelo tamanho da textura.
    """
    x_min = min(v.x for v in pts)
    x_max = max(v.x for v in pts)
    if x_max - x_min < 0.01:
        raise ValueError("As tesouras precisam ter largura no eixo X")
    x_meio = (x_min + x_max) / 2
    y_ini = min(v.y for v in pts) - p.beiral
    y_fim = max(v.y for v in pts) + p.beiral
    z_meio = max(v.z for v in pts)

    verts, faces, uvs = [], [], []
    cum_pontas, topos = [], []

    for x_ponta in (x_min, x_max):
        z_ponta = max(v.z for v in pts if abs(v.x - x_ponta) < 0.15)
        inicio = Vector((x_ponta, 0, z_ponta))
        rampa = (Vector((x_meio, 0, z_meio)) - inicio).normalized()
        normal = Vector((-rampa.z, 0, rampa.x))
        if normal.z < 0:
            normal.negate()

        base = inicio + normal * (p.altura_t + 0.002)
        topo = base + rampa * ((x_meio - base.x) / rampa.x)
        beira = base - rampa * p.beiral_lateral
        comp = (topo - beira).length

        n = len(verts)
        for y in (y_ini, y_fim):
            for ponto, v in ((beira, 0.0), (topo, comp)):
                verts.append((ponto.x, y, ponto.z))
                uvs.append((y - y_ini, v))

        f = (n, n + 1, n + 3, n + 2)
        faces.append(f if rampa.x > 0 else f[::-1])

        sobe = Vector((0, 0, (p.espessura + 0.003) / normal.z))
        topos.append(topo + sobe)
        cum_pontas.append(topo - rampa * p.cumeeira + sobe)

    # cumeeira
    cum_verts, cum_uvs = [], []
    linhas = (cum_pontas[0], topos[0], cum_pontas[1])
    for ponto, v in zip(linhas, (0.0, p.cumeeira, p.cumeeira * 2)):
        for y in (y_ini, y_fim):
            cum_verts.append((ponto.x, y, ponto.z))
            cum_uvs.append((y - y_ini, v))
    cum_faces = [(0, 2, 3, 1), (2, 4, 5, 3)]

    return (verts, faces, uvs), (cum_verts, cum_faces, cum_uvs)


def criar_objeto_telha(context, nome, verts, faces, uvs, p):
    """Cria um objeto com UV e modificador de espessura (Solidify)."""
    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(verts, [], faces)
    camada = malha.uv_layers.new(name="UVMap")
    for poli in malha.polygons:
        for li in poli.loop_indices:
            u, v = uvs[malha.loops[li].vertex_index]
            camada.data[li].uv = (u / p.tam_textura, v / p.tam_textura)
    malha.update()

    obj = bpy.data.objects.new(nome, malha)
    context.collection.objects.link(obj)
    mod = obj.modifiers.new("Espessura", 'SOLIDIFY')
    mod.thickness = p.espessura
    mod.offset = 1
    return obj


def pontos_do_mundo(objetos):
    return [o.matrix_world @ v.co for o in objetos for v in o.data.vertices]


# ---------------------------------------------------------------------------
# Botões de criar
# ---------------------------------------------------------------------------

def criar_pecas(context, nome, nome_colecao, verts, faces,
                quantidade, distancia, no_cursor):
    """Cria a malha e as cópias em fileira, numa coleção nova."""
    if context.object and context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    malha = bpy.data.meshes.new(nome)
    malha.from_pydata(verts, [], faces)
    malha.update()

    colecao = bpy.data.collections.new(nome_colecao)
    context.scene.collection.children.link(colecao)

    origem = (context.scene.cursor.location.copy()
              if no_cursor else Vector((0, 0, 0)))

    for o in context.selected_objects:
        o.select_set(False)

    ultimo = None
    for i in range(quantidade):
        obj = bpy.data.objects.new(nome, malha)
        obj.location = origem + Vector((0, i * distancia, 0))
        colecao.objects.link(obj)
        obj.select_set(True)
        ultimo = obj
    context.view_layer.objects.active = ultimo


class IM_OT_criar_tesouras(Operator):
    bl_idname = "im.criar_tesouras"
    bl_label = "Criar tesouras"
    bl_description = "Cria as tesouras com as medidas do painel"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        if not licenciado(context):
            self.report({'ERROR'}, MSG_SEM_LICENCA)
            return {'CANCELLED'}

        p = context.scene.im_tesouras
        verts, faces = construir_malha(p)
        criar_pecas(context, "Tesoura", "Tesouras", verts, faces,
                    p.quantidade, p.distancia, p.no_cursor)
        self.report({'INFO'}, "%d tesouras criadas" % p.quantidade)
        return {'FINISHED'}


class IM_OT_criar_tercas(Operator):
    bl_idname = "im.criar_tercas"
    bl_label = "Criar terças"
    bl_description = ("Cria as terças em cima das tesouras selecionadas, "
                      "com as medidas do painel")
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        if not licenciado(context):
            self.report({'ERROR'}, MSG_SEM_LICENCA)
            return {'CANCELLED'}

        p = context.scene.im_tercas

        tesouras = [o for o in context.selected_objects if o.type == 'MESH']
        if not tesouras:
            self.report({'ERROR'}, "Selecione as tesouras antes de criar as terças")
            return {'CANCELLED'}

        sair_do_modo_edicao(context)

        try:
            verts, faces = construir_tercas(pontos_do_mundo(tesouras), p)
        except ValueError as erro:
            self.report({'ERROR'}, str(erro))
            return {'CANCELLED'}

        malha = bpy.data.meshes.new("Tercas")
        malha.from_pydata(verts, [], faces)

        bm = bmesh.new()
        bm.from_mesh(malha)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(malha)
        bm.free()

        obj = bpy.data.objects.new("Tercas", malha)
        context.collection.objects.link(obj)

        self.report({'INFO'}, "%d terças criadas" % (2 * p.por_lado))
        return {'FINISHED'}


class IM_OT_criar_telhado(Operator):
    bl_idname = "im.criar_telhado"
    bl_label = "Criar telhado"
    bl_description = ("Cria a telha lisa e a cumeeira sobre as tesouras "
                      "selecionadas, com UV para a sua textura")
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        if not licenciado(context):
            self.report({'ERROR'}, MSG_SEM_LICENCA)
            return {'CANCELLED'}

        p = context.scene.im_telhado

        tesouras = [o for o in context.selected_objects if o.type == 'MESH']
        if not tesouras:
            self.report({'ERROR'}, "Selecione as tesouras antes de criar o telhado")
            return {'CANCELLED'}

        sair_do_modo_edicao(context)

        try:
            telha, cumeeira = construir_telhado(pontos_do_mundo(tesouras), p)
        except ValueError as erro:
            self.report({'ERROR'}, str(erro))
            return {'CANCELLED'}

        criar_objeto_telha(context, "Telhado", *telha, p)
        criar_objeto_telha(context, "Cumeeira", *cumeeira, p)

        self.report({'INFO'}, "Telhado e cumeeira criados")
        return {'FINISHED'}


class IM_OT_criar_pilares(Operator):
    bl_idname = "im.criar_pilares"
    bl_label = "Criar pilares"
    bl_description = "Cria os pilares treliçados com as medidas do painel"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        if not licenciado(context):
            self.report({'ERROR'}, MSG_SEM_LICENCA)
            return {'CANCELLED'}

        p = context.scene.im_pilares
        verts, faces = construir_pilar(p)
        criar_pecas(context, "Pilar", "Pilares", verts, faces,
                    p.quantidade, p.distancia, p.no_cursor)
        self.report({'INFO'}, "%d pilares criados" % p.quantidade)
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Corrigir faces: une as barras numa malha só
# ---------------------------------------------------------------------------

def sair_do_modo_edicao(context):
    if context.object and context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')


def unir_malha(context, malha):
    """Separa as barras de uma malha e une todas com Boolean (Union).

    Todos os objetos que usavam a malha passam a usar a nova.
    Devolve False quando não há nada para unir.
    """
    usuarios = [o for o in bpy.data.objects if o.data == malha]

    temp = bpy.data.objects.new("temp", malha.copy())
    context.collection.objects.link(temp)
    colecao = bpy.data.collections.new("barras_temp")
    partes = [temp]
    nova = None

    try:
        bpy.ops.object.select_all(action='DESELECT')
        temp.select_set(True)
        context.view_layer.objects.active = temp

        # separa cada barra solta
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.separate(type='LOOSE')
        bpy.ops.object.mode_set(mode='OBJECT')

        partes = list(context.selected_objects)
        if temp not in partes:
            partes.append(temp)
        for p in partes:
            if p != temp:
                colecao.objects.link(p)

        if not colecao.objects:
            return False        # só havia uma barra, nada a unir

        # une todas as barras
        mod = temp.modifiers.new("Uniao", 'BOOLEAN')
        mod.operation = 'UNION'
        mod.solver = 'EXACT'
        mod.use_self = True
        mod.operand_type = 'COLLECTION'
        mod.collection = colecao
        context.view_layer.objects.active = temp
        bpy.ops.object.modifier_apply(modifier=mod.name)

        nova = temp.data
        for o in usuarios:
            o.data = nova
        return True

    finally:
        # apaga os temporários, também quando dá erro
        try:
            sair_do_modo_edicao(context)
        except Exception:
            pass
        malhas = {p.data for p in partes if p.type == 'MESH'}
        for p in partes:
            bpy.data.objects.remove(p)
        bpy.data.collections.remove(colecao)
        for m in malhas:
            if m != nova and m.users == 0:
                bpy.data.meshes.remove(m)


class IM_OT_corrigir_faces(Operator):
    bl_idname = "im.corrigir_faces"
    bl_label = "Corrigir faces"
    bl_description = ("Une as barras das peças selecionadas numa malha só, "
                      "para acabar com as faces atravessadas. "
                      "Salve o arquivo antes de usar")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return any(o.type == 'MESH' for o in context.selected_objects)

    def execute(self, context):
        if not licenciado(context):
            self.report({'ERROR'}, MSG_SEM_LICENCA)
            return {'CANCELLED'}

        sair_do_modo_edicao(context)

        originais = [o for o in context.selected_objects if o.type == 'MESH']
        ativo = context.view_layer.objects.active
        corrigidas = 0

        try:
            for malha in {o.data for o in originais}:
                if unir_malha(context, malha):
                    corrigidas += 1
        except Exception as erro:
            self.report({'ERROR'}, "Não deu certo: %s" % erro)
            return {'CANCELLED'}
        finally:
            # devolve a seleção que você tinha
            for o in context.selected_objects:
                o.select_set(False)
            for o in originais:
                o.select_set(True)
            if ativo:
                context.view_layer.objects.active = ativo

        if corrigidas == 0:
            self.report({'WARNING'}, "Nada para unir nas peças selecionadas")
        else:
            self.report({'INFO'}, "Faces corrigidas em %d malha(s)" % corrigidas)
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Painel na barra lateral (tecla N)
# ---------------------------------------------------------------------------

class IM_PT_tesouras(Panel):
    bl_label = "Tesouras"
    bl_idname = "IM_PT_tesouras"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"

    @classmethod
    def poll(cls, context):
        return licenciado(context)

    def draw_header(self, context):
        self.layout.label(text="", icon='MOD_LATTICE')

    def draw(self, context):
        p = context.scene.im_tesouras
        self.layout.label(
            text="%d barras por tesoura" % barras_por_tesoura(p.divisoes),
            icon='MOD_BUILD')


class IM_PT_galpao(Panel):
    bl_label = "Galpão"
    bl_idname = "IM_PT_galpao"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_tesouras"

    def draw_header(self, context):
        self.layout.label(text="", icon='ARROW_LEFTRIGHT')

    def draw(self, context):
        p = context.scene.im_tesouras
        col = self.layout.column(align=True)
        col.prop(p, "largura")
        col.prop(p, "subida")


class IM_PT_trelica(Panel):
    bl_label = "Treliça"
    bl_idname = "IM_PT_trelica"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_tesouras"

    def draw_header(self, context):
        self.layout.label(text="", icon='MOD_LATTICE')

    def draw(self, context):
        p = context.scene.im_tesouras
        col = self.layout.column(align=True)
        col.prop(p, "altura_ponta")
        col.prop(p, "altura_meio")
        col.separator()
        col.prop(p, "divisoes")
        col.prop(p, "espessura")


class IM_PT_repeticao(Panel):
    bl_label = "Quantidade"
    bl_idname = "IM_PT_repeticao"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_tesouras"

    def draw_header(self, context):
        self.layout.label(text="", icon='DUPLICATE')

    def draw(self, context):
        p = context.scene.im_tesouras
        col = self.layout.column(align=True)
        col.prop(p, "quantidade")
        col.prop(p, "distancia")
        self.layout.prop(p, "no_cursor")


class IM_PT_criar(Panel):
    bl_label = "Criar"
    bl_idname = "IM_PT_criar"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_tesouras"
    bl_options = {'HIDE_HEADER'}

    def draw(self, context):
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("im.criar_tesouras", icon='ADD')


class IM_PT_tercas(Panel):
    bl_label = "Terças"
    bl_idname = "IM_PT_tercas"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"

    @classmethod
    def poll(cls, context):
        return licenciado(context)

    def draw_header(self, context):
        self.layout.label(text="", icon='ALIGN_JUSTIFY')

    def draw(self, context):
        p = context.scene.im_tercas
        col = self.layout.column(align=True)
        col.label(text="%d terças no total" % (2 * p.por_lado),
                  icon='MOD_BUILD')
        col.label(text="Selecione as tesouras e clique em Criar.")


class IM_PT_terca_medidas(Panel):
    bl_label = "Medidas"
    bl_idname = "IM_PT_terca_medidas"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_tercas"

    def draw_header(self, context):
        self.layout.label(text="", icon='ARROW_LEFTRIGHT')

    def draw(self, context):
        p = context.scene.im_tercas
        col = self.layout.column(align=True)
        col.prop(p, "por_lado")
        col.separator()
        col.label(text="Perfil em U")
        col.prop(p, "largura")
        col.prop(p, "altura")
        col.prop(p, "chapa")
        col.separator()
        col.label(text="Posição")
        col.prop(p, "beiral")
        col.prop(p, "recuo_topo")
        col.prop(p, "recuo_ponta")


class IM_PT_terca_criar(Panel):
    bl_label = "Criar"
    bl_idname = "IM_PT_terca_criar"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_tercas"
    bl_options = {'HIDE_HEADER'}

    def draw(self, context):
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("im.criar_tercas", icon='ADD')


class IM_PT_telhado(Panel):
    bl_label = "Telhado"
    bl_idname = "IM_PT_telhado"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"

    @classmethod
    def poll(cls, context):
        return licenciado(context)

    def draw_header(self, context):
        self.layout.label(text="", icon='HOME')

    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="Selecione as tesouras e clique em Criar.")
        col.label(text="Use as mesmas medidas das terças.")


class IM_PT_telhado_medidas(Panel):
    bl_label = "Medidas"
    bl_idname = "IM_PT_telhado_medidas"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_telhado"

    def draw_header(self, context):
        self.layout.label(text="", icon='ARROW_LEFTRIGHT')

    def draw(self, context):
        p = context.scene.im_telhado
        col = self.layout.column(align=True)
        col.prop(p, "altura_t")
        col.prop(p, "beiral")
        col.separator()
        col.prop(p, "beiral_lateral")
        col.prop(p, "espessura")
        col.prop(p, "cumeeira")
        col.separator()
        col.prop(p, "tam_textura")


class IM_PT_telhado_criar(Panel):
    bl_label = "Criar"
    bl_idname = "IM_PT_telhado_criar"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_telhado"
    bl_options = {'HIDE_HEADER'}

    def draw(self, context):
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("im.criar_telhado", icon='ADD')


class IM_PT_pilares(Panel):
    bl_label = "Pilares"
    bl_idname = "IM_PT_pilares"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"

    @classmethod
    def poll(cls, context):
        return licenciado(context)

    def draw_header(self, context):
        self.layout.label(text="", icon='MESH_CYLINDER')

    def draw(self, context):
        p = context.scene.im_pilares
        self.layout.label(
            text="%d barras por pilar" % barras_por_pilar(p.divisoes),
            icon='MOD_BUILD')


class IM_PT_pilar_medidas(Panel):
    bl_label = "Medidas"
    bl_idname = "IM_PT_pilar_medidas"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_pilares"

    def draw_header(self, context):
        self.layout.label(text="", icon='ARROW_LEFTRIGHT')

    def draw(self, context):
        p = context.scene.im_pilares
        col = self.layout.column(align=True)
        col.prop(p, "altura")
        col.prop(p, "largura")
        col.separator()
        col.prop(p, "divisoes")
        col.prop(p, "espessura")


class IM_PT_pilar_quantidade(Panel):
    bl_label = "Quantidade"
    bl_idname = "IM_PT_pilar_quantidade"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_pilares"

    def draw_header(self, context):
        self.layout.label(text="", icon='DUPLICATE')

    def draw(self, context):
        p = context.scene.im_pilares
        col = self.layout.column(align=True)
        col.prop(p, "quantidade")
        col.prop(p, "distancia")
        self.layout.prop(p, "no_cursor")


class IM_PT_pilar_criar(Panel):
    bl_label = "Criar"
    bl_idname = "IM_PT_pilar_criar"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"
    bl_parent_id = "IM_PT_pilares"
    bl_options = {'HIDE_HEADER'}

    def draw(self, context):
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("im.criar_pilares", icon='ADD')


class IM_PT_corrigir(Panel):
    bl_label = "Corrigir faces"
    bl_idname = "IM_PT_corrigir"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ian Modding"

    @classmethod
    def poll(cls, context):
        return licenciado(context)

    def draw_header(self, context):
        self.layout.label(text="", icon='MODIFIER')

    def draw(self, context):
        col = self.layout.column(align=True)
        col.label(text="Selecione tesouras ou pilares.")
        col.label(text="Use por último e salve antes.")
        linha = self.layout.row()
        linha.scale_y = 1.4
        linha.operator("im.corrigir_faces", icon='MOD_BOOLEAN')


# ---------------------------------------------------------------------------

classes = (
    IM_Preferencias,
    IM_OT_ativar_licenca,
    IM_PT_licenca,
    IM_TesouraProps,
    IM_TercaProps,
    IM_TelhadoProps,
    IM_PilarProps,
    IM_OT_criar_tesouras,
    IM_OT_criar_tercas,
    IM_OT_criar_telhado,
    IM_OT_criar_pilares,
    IM_OT_corrigir_faces,
    IM_PT_tesouras,
    IM_PT_galpao,
    IM_PT_trelica,
    IM_PT_repeticao,
    IM_PT_criar,
    IM_PT_tercas,
    IM_PT_terca_medidas,
    IM_PT_terca_criar,
    IM_PT_telhado,
    IM_PT_telhado_medidas,
    IM_PT_telhado_criar,
    IM_PT_pilares,
    IM_PT_pilar_medidas,
    IM_PT_pilar_quantidade,
    IM_PT_pilar_criar,
    IM_PT_corrigir,
)


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.im_tesouras = PointerProperty(type=IM_TesouraProps)
    bpy.types.Scene.im_tercas = PointerProperty(type=IM_TercaProps)
    bpy.types.Scene.im_telhado = PointerProperty(type=IM_TelhadoProps)
    bpy.types.Scene.im_pilares = PointerProperty(type=IM_PilarProps)


def unregister():
    del bpy.types.Scene.im_pilares
    del bpy.types.Scene.im_telhado
    del bpy.types.Scene.im_tercas
    del bpy.types.Scene.im_tesouras
    for c in reversed(classes):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    register()
