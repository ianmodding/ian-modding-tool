# SPDX-FileCopyrightText: 2026 Ian Sousa
# SPDX-License-Identifier: GPL-3.0-or-later

"""O que todas as estruturas usam: campos do painel, formas e criação dos objetos."""

import math

import bmesh
import bpy
from bpy.props import BoolProperty, FloatProperty, IntProperty
from mathutils import Vector


# ---------- CAMPOS DO PAINEL ----------

def metros(nome, padrao, minimo, maximo, dica=""):
    return FloatProperty(name=nome, description=dica, default=padrao, min=minimo,
                         soft_max=maximo, precision=3, unit='LENGTH')


def numero(nome, padrao, minimo, maximo, dica=""):
    return IntProperty(name=nome, description=dica, default=padrao, min=minimo,
                       soft_max=maximo)


def graus(nome, padrao, dica=""):
    return FloatProperty(name=nome, description=dica, default=math.radians(padrao),
                         subtype='ANGLE')


def opcao(nome, padrao, dica=""):
    return BoolProperty(name=nome, description=dica, default=padrao)


def textura(padrao):
    return metros("Tamanho da textura", padrao, 0.01, 10.0,
                  "Metros que a textura cobre antes de repetir")


# ---------- FORMAS ----------

def loc(a, r, t, z):
    """a = ângulo, r = distância do centro, t = para o lado, z = altura"""
    return Vector((r * math.cos(a) - t * math.sin(a),
                   r * math.sin(a) + t * math.cos(a), z))


class Pecas(dict):
    """Cada peça é um nome com seus (vértices, faces) e vira um objeto."""

    def __init__(self, lados=40):
        super().__init__()
        self.lados = lados      # lados dos círculos
        self.uvs = {}           # só das peças que já têm UV próprio

    def solido(self, nome, a, b):
        verts, faces = self.setdefault(nome, ([], []))
        a = [Vector(p) for p in a]
        b = [Vector(p) for p in b]
        n, q = len(verts), len(a)
        verts.extend(a + b)
        for i in range(q):
            j = (i + 1) % q
            faces.append((n + i, n + j, n + q + j, n + q + i))
        faces.append(tuple(n + i for i in reversed(range(q))))
        faces.append(tuple(n + q + i for i in range(q)))

    def caixa(self, nome, x1, x2, y1, y2, z1, z2):
        pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        self.solido(nome, [(x, y, z1) for x, y in pts],
                          [(x, y, z2) for x, y in pts])

    def barra(self, nome, a, b, e=0.05):
        a, b = Vector(a), Vector(b)
        if (b - a).length < 0.0001:
            return
        d = (b - a).normalized()
        ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))
        u = d.cross(ref).normalized() * e / 2
        v = d.cross(u).normalized() * e / 2
        self.solido(nome, [a+u+v, a-u+v, a-u-v, a+u-v],
                          [b+u+v, b-u+v, b-u-v, b+u-v])

    def circulo(self, r, z, lados=None):
        lados = lados or self.lados
        return [loc(2 * math.pi * i / lados, r, 0, z) for i in range(lados)]

    def anel(self, nome, r, z, e):
        pts = self.circulo(r, z)
        for i in range(len(pts)):
            self.barra(nome, pts[i], pts[(i + 1) % len(pts)], e)

    def faixa(self, nome, r1, z1, r2, z2, raio, lados=40):
        """Parede, funil ou telhado redondo, com o UV enrolado na volta."""
        faces, uvs = [], []
        passo = 2 * math.pi * raio / lados
        altura = math.hypot(r2 - r1, z2 - z1)
        for i in range(lados):
            j = (i + 1) % lados
            faces.append((i, j, lados + j, lados + i))
            u1, u2 = i * passo, (i + 1) * passo
            uvs.append([(u1, 0), (u2, 0), (u2, altura), (u1, altura)])
        self[nome] = (self.circulo(r1, z1, lados) + self.circulo(r2, z2, lados), faces)
        self.uvs[nome] = uvs

    # ---------- OBJETOS ----------

    def criar(self, nome_colecao, prefixo, tam_textura):
        """Cria um objeto por peça numa coleção nova, sem materiais."""
        colecao = bpy.data.collections.new(nome_colecao)
        bpy.context.scene.collection.children.link(colecao)
        objetos = []
        for nome, (verts, faces) in self.items():
            malha = bpy.data.meshes.new(prefixo + nome)
            malha.from_pydata(verts, [], faces)
            camada = malha.uv_layers.new(name="UVMap")
            if nome in self.uvs:
                for poli, coords in zip(malha.polygons, self.uvs[nome]):
                    for li, (u, v) in zip(poli.loop_indices, coords):
                        camada.data[li].uv = (u / tam_textura, v / tam_textura)
            else:
                uv_de_caixa(malha, tam_textura)
            malha.update()
            obj = bpy.data.objects.new(prefixo + nome, malha)
            colecao.objects.link(obj)
            objetos.append(obj)
        return objetos


def uv_de_caixa(malha, tam_textura):
    """Vira as faces para fora e projeta o UV pelo lado que cada uma olha."""
    bm = bmesh.new()
    bm.from_mesh(malha)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.active
    for f in bm.faces:
        eixo = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][eixo]
        for loop in f.loops:
            p = loop.vert.co
            loop[uv].uv = (p[a] / tam_textura, p[b] / tam_textura)
    bm.to_mesh(malha)
    bm.free()


def repetir(objetos, quantidade, passo):
    """Copia os objetos em fileira. As cópias usam a mesma malha."""
    for original in list(objetos):
        for i in range(1, quantidade):
            copia = original.copy()
            copia.location = original.location + Vector(passo) * i
            original.users_collection[0].objects.link(copia)
            objetos.append(copia)
    return objetos
