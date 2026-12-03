"""Licença do Ian Modding Tool.

A chave tem o formato  <dados>.<assinatura>  (base64 url-safe).
Os dados são "email|v1" e a assinatura é Ed25519 feita com a chave privada
do Ian. Aqui dentro existe só a chave pública, que serve apenas para conferir.
Implementação em Python puro (RFC 8032), sem bibliotecas externas.
"""
import base64
import hashlib

CHAVE_PUBLICA = bytes.fromhex("10a623cb5bde168f59ccb823b18d7aa88a0cab9106d7a2bf7649927f347a4664")

_p = 2 ** 255 - 19
_q = 2 ** 252 + 27742317777372353535851937790883648493


def _inv(x):
    return pow(x, _p - 2, _p)


_d = -121665 * _inv(121666) % _p
_raiz_m1 = pow(2, (_p - 1) // 4, _p)


def _soma(P, Q):
    A = (P[1] - P[0]) * (Q[1] - Q[0]) % _p
    B = (P[1] + P[0]) * (Q[1] + Q[0]) % _p
    C = 2 * P[3] * Q[3] * _d % _p
    D = 2 * P[2] * Q[2] % _p
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _p, G * H % _p, F * G % _p, E * H % _p)


def _mult(s, P):
    Q = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            Q = _soma(Q, P)
        P = _soma(P, P)
        s >>= 1
    return Q


def _igual(P, Q):
    if (P[0] * Q[2] - Q[0] * P[2]) % _p != 0:
        return False
    return (P[1] * Q[2] - Q[1] * P[2]) % _p == 0


def _recupera_x(y, sinal):
    if y >= _p:
        return None
    x2 = (y * y - 1) * _inv(_d * y * y + 1) % _p
    if x2 == 0:
        return None if sinal else 0
    x = pow(x2, (_p + 3) // 8, _p)
    if (x * x - x2) % _p != 0:
        x = x * _raiz_m1 % _p
    if (x * x - x2) % _p != 0:
        return None
    if (x & 1) != sinal:
        x = _p - x
    return x


_gy = 4 * _inv(5) % _p
_gx = _recupera_x(_gy, 0)
_G = (_gx, _gy, 1, _gx * _gy % _p)


def _comprime(P):
    zi = _inv(P[2])
    x, y = P[0] * zi % _p, P[1] * zi % _p
    return int.to_bytes(y | ((x & 1) << 255), 32, "little")


def _descomprime(s):
    if len(s) != 32:
        return None
    y = int.from_bytes(s, "little")
    sinal = y >> 255
    y &= (1 << 255) - 1
    x = _recupera_x(y, sinal)
    if x is None:
        return None
    return (x, y, 1, x * y % _p)


def _h(s):
    return int.from_bytes(hashlib.sha512(s).digest(), "little") % _q


def chave_publica_de(segredo):
    h = hashlib.sha512(segredo).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return _comprime(_mult(a, _G))


def assinar(segredo, msg):
    h = hashlib.sha512(segredo).digest()
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    A = _comprime(_mult(a, _G))
    r = _h(h[32:] + msg)
    Rs = _comprime(_mult(r, _G))
    s = (r + _h(Rs + A + msg) * a) % _q
    return Rs + int.to_bytes(s, 32, "little")


def conferir(publica, msg, assinatura):
    if len(publica) != 32 or len(assinatura) != 64:
        return False
    A = _descomprime(publica)
    R = _descomprime(assinatura[:32])
    if A is None or R is None:
        return False
    s = int.from_bytes(assinatura[32:], "little")
    if s >= _q:
        return False
    h = _h(assinatura[:32] + publica + msg)
    return _igual(_mult(s, _G), _soma(R, _mult(h, A)))


def _b64(dados):
    return base64.urlsafe_b64encode(dados).decode().rstrip("=")


def _unb64(texto):
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def criar_chave(segredo, email):
    dados = ("%s|v1" % email.strip().lower()).encode("utf-8")
    return _b64(dados) + "." + _b64(assinar(segredo, dados))


_cache = {}


def verificar(chave):
    """Devolve o e-mail do comprador se a chave for válida, senão None."""
    chave = (chave or "").strip()
    if chave in _cache:
        return _cache[chave]
    email = None
    try:
        dados_b64, assin_b64 = chave.split(".")
        dados, assin = _unb64(dados_b64), _unb64(assin_b64)
        if conferir(CHAVE_PUBLICA, dados, assin):
            texto = dados.decode("utf-8")
            if texto.endswith("|v1"):
                email = texto[:-3]
    except Exception:
        email = None
    _cache[chave] = email
    return email
