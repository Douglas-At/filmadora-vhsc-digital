"""Imagens (montagem.png) e molde de papel 1:1 (molde_papel.pdf). Rodar depois do caixa.py."""
import cadquery as cq, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
import caixa as c

COR = {"caixa": "#4a4f57", "tampa": "#7b828c", "pack": "#1e88ff", "placa": "#c62828", "componentes": "#e8a33d", "chave": "#222222",
       "entrada_carga": "#2e7d32", "fusivel": "#ab47bc", "calombo": "#000000", "acoplador": "#9e9e9e"}
def malha(s):
    tris = []
    for sol in s.vals():
        v, t = sol.tessellate(0.3, 0.4)
        if not t: continue
        v = np.array([p.toTuple() for p in v]); tris.append(v[np.array(t)])
    return np.concatenate(tris)
def cena(ax, partes, elev, azim, titulo):
    luz = np.array([.3, .7, .65]); luz = luz / np.linalg.norm(luz); T, K = [], []
    for nome, s, a in partes:
        t = malha(s); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        b = .55 + .45 * np.clip(n @ luz, 0, 1); rgb = np.array(matplotlib.colors.to_rgb(COR[nome]))
        T.append(t); K.append(np.c_[np.clip(b[:, None] * rgb, 0, 1), np.full(len(t), a)])
    T, K = np.concatenate(T), np.concatenate(K)
    ax.add_collection3d(Poly3DCollection(T, facecolors=K, edgecolors="none"))
    lo, hi = T.min((0, 1)), T.max((0, 1)); ax.set(xlim=(lo[0], hi[0]), ylim=(lo[1], hi[1]), zlim=(lo[2], hi[2]))
    ax.set_box_aspect(hi - lo, zoom=1.15); ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(titulo, fontsize=12)

ok = c.M["confirmado"]; aviso = "" if ok else "RASCUNHO: medidas estimadas, não encomendar"
fig = plt.figure(figsize=(16, 11)); A = lambda i: fig.add_subplot(2, 2, i, projection="3d", computed_zorder=True)
meia = c.caixa.intersect(c.bloco(-200, 200, -50, 200, -50, 300))
cena(A(1), [("acoplador", c.acoplador, 1), ("caixa", c.caixa, 1), ("tampa", c.tampa, 1)], 24, 130, "Fechada, vista por trás")
abre = [("caixa", c.caixa, 1), ("tampa", c.tampa.translate((0, 85, 0)), 1)] 
cena(A(2), abre, 18, 62, "Caixa e tampa")
cena(A(3), [(n, s, 1) for n, s in c.pecas.items()], 22, 130, "O que vai dentro (azul = pack, vermelho/laranja = XL4015,\npreto = chave, verde = carga, roxo = fusível)")
cena(A(4), [("caixa", c.caixa, 1)], 12, -62, "Lado que cola no acoplador: janela do fio e 2 rasgos M3")
fig.suptitle(f"Caixa da bateria GR-AX700   {c.L:.0f} x {c.H:.0f} x {c.F:.0f} mm   {aviso}", fontsize=15, color="black" if ok else "#b00020")
fig.tight_layout(); fig.savefig(c.SAIDA / "montagem.png", dpi=85)

# corte no meio do pack/placa: plano YZ
fig, axs = plt.subplots(1, 2, figsize=(13, 9))
def corte(ax, eixo, pos, rot):
    for nome, s in [("caixa", c.caixa), ("tampa", c.tampa), *c.pecas.items(), ("acoplador", c.acoplador)]:
        e = .05; g = c.bloco(pos, pos + e, -99, 200, -9, 300) if eixo == "x" else c.bloco(-99, 99, pos, pos + e, -9, 300)
        f = s.intersect(g).solids()
        if not f.vals() or not any(k.tessellate(.3, .4)[1] for k in f.vals()): continue
        t = malha(f)[:, :, (1, 2)] if eixo == "x" else malha(f)[:, :, (0, 2)]
        ax.add_collection(matplotlib.collections.PolyCollection(t, facecolor=COR[nome], edgecolor=COR[nome], lw=.3))
    ax.autoscale(); ax.set_aspect("equal"); ax.set_title(rot); ax.grid(alpha=.3); ax.set_axisbelow(True)
corte(axs[0], "x", -8, "Corte de lado (câmera à esquerda)"); corte(axs[1], "y", c.ych, "Corte visto por trás, na altura da chave"); axs[1].invert_xaxis()
fig.suptitle(aviso, color="#b00020"); fig.tight_layout(); fig.savefig(c.SAIDA / "corte.png", dpi=80)

pdf = canvas.Canvas(str(c.SAIDA / "molde_papel.pdf"), pagesize=(210 * mm, 297 * mm)); pdf.setTitle("Molde 1:1 caixa GR-AX700")
def pagina(tit, faces):
    pdf.setFont("Helvetica-Bold", 12); pdf.drawString(12 * mm, 284 * mm, tit)
    pdf.setFont("Helvetica", 9); pdf.drawString(12 * mm, 278 * mm, "Imprimir em TAMANHO REAL (100%, sem ajustar à página). A barra abaixo tem que medir 100 mm na régua.")
    pdf.setLineWidth(1.5); pdf.line(12 * mm, 272 * mm, 112 * mm, 272 * mm); pdf.setLineWidth(.6)
    for i in (12, 112): pdf.line(i * mm, 270 * mm, i * mm, 274 * mm)
    if aviso: pdf.setFillColorRGB(.7, 0, 0); pdf.drawString(118 * mm, 271 * mm, aviso); pdf.setFillColorRGB(0, 0, 0)
    for nome, x, y, a, b, extra in faces:
        pdf.rect(x * mm, y * mm, a * mm, b * mm); pdf.setFont("Helvetica", 8)
        pdf.drawCentredString((x + a / 2) * mm, (y + 3) * mm, f"{nome}  {a:.1f} x {b:.1f}")
        for (tipo, u, v, p, q) in extra:
            pdf.setDash(2, 2)
            (pdf.rect if tipo == "r" else pdf.ellipse)(*((x + u) * mm, (y + v) * mm, p * mm, q * mm) if tipo == "r" else ((x + u) * mm, (y + v) * mm, (x + u + p) * mm, (y + v + q) * mm))
            pdf.setDash()
    pdf.showPage()
L, H, F, x0 = c.L, c.H, c.F, c.xe
jan = [("r", -c.cx - x0, c.cz0, 2 * c.cx, c.cz1 - c.cz0)] + [("o", 6 - 1.7 - x0, z - 1.7, 3.4, 3.4) for z in c.zfix]
pagina("1/3  Frente (cola no acoplador, vista por trás) e costas", [("FRENTE", 12, 150, L, H, jan), ("COSTAS", 24 + L, 150, L, H, [])])
pagina("2/3  Laterais", [("ESQUERDA", 12, 150, F, H, []), ("DIREITA", 24 + F, 150, F, H, [])])
teto = [("r", c.xs - c.N["chave_x"] / 2 - x0, c.ych - c.N["chave_y"] / 2, c.N["chave_x"], c.N["chave_y"]),
        ("o", c.xs - c.N["carga_furo"] / 2 - x0, c.yca - c.N["carga_furo"] / 2, c.N["carga_furo"], c.N["carga_furo"])]
teto = [(t, L - u - a, v, a, b) for t, u, v, a, b in teto]   # visto de cima com a câmera embaixo, a esquerda dela fica à direita do papel
pagina("3/3  Teto (beirada de baixo = lado da câmera) e fundo", [("TETO", 12, 185, L, F, teto), ("FUNDO", 24 + L, 185, L, F, [])])
pdf.save(); print("imagens e molde prontos")
