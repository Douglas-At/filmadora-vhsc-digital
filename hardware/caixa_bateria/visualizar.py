"""Visualizador 3D (saida/visualizador.html). Rodar depois do caixa.py. Só a câmera é maquete; o resto sai do modelo."""
import json
import numpy as np
import caixa as c


def malha(s):
    """Triângulos no sistema da tela: x = direita, y = cima, z = para trás (rotação do modelo, sem espelhar)."""
    out = []
    for sol in s.vals():
        v, t = sol.tessellate(0.1, 0.25)
        v = np.array([p.toTuple() for p in v])[np.array(t)].reshape(-1, 3)
        out.append(np.c_[-v[:, 0], v[:, 2], v[:, 1]])
    return np.concatenate(out).round(2).ravel().tolist()


def limites(s):
    b = s.val().BoundingBox()
    return [[round(x, 2) for x in p] for p in ((-b.xmax, b.zmin, b.ymin), (-b.xmin, b.zmax, b.ymax))]


dados = {"rascunho": not c.M["confirmado"], "tam": [round(v) for v in (c.L, c.H, c.F)], "acima": round(c.H - c.A["altura"], 1),
         "caixa": malha(c.caixa), "tampa": malha(c.tampa), "acoplador": limites(c.acoplador),
         "pecas": {n: limites(s) for n, s in c.pecas.items()}}
html = (c.AQUI / "visualizador.modelo.html").read_text("utf-8")
assert html.count("/*DADOS*/null") == 1
(c.SAIDA / "visualizador.html").write_text(html.replace("/*DADOS*/null", json.dumps(dados, separators=(",", ":"))), "utf-8")
print("saida/visualizador.html pronto")
