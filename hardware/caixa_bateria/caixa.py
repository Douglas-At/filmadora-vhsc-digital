"""Caixa da bateria da GR-AX700, paramétrica. Uso: python caixa.py  (lê medidas.toml, grava em saida/)
Eixos das contas, olhando a câmera por trás: X = direita, Y = para trás, Z = para cima. Y=0 são as costas do acoplador.
Esse trio é canhoto e o CAD é destro: por isso tudo é espelhado em X antes de exportar (nas peças prontas, +X = ESQUERDA)."""
import sys, tomllib
from pathlib import Path
import cadquery as cq

AQUI = Path(__file__).parent
M = tomllib.loads((AQUI / (sys.argv[1] if len(sys.argv) > 1 else "medidas.toml")).read_text("utf-8"))
P, X, A, N, C = M["pack"], M["xl4015"], M["acoplador"], M["painel"], M["caixa"]
SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)
PRE = "" if M["confirmado"] else "RASCUNHO_"
w, tp, fp = C["parede"], C["tampa"], C["folga_pack"]


def bloco(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


# --- contas ---
TRILHO, BOSS = 3.0, 6.5
frente = max(4.0, A["calombo_sobe"] + 1)                      # parede colada no acoplador; o calombo mora nela
faixa = max(N["chave_moldura_x"], N["carga_porca"]) + 2       # faixa livre à esquerda da placa
placa_ocupa = 2 * TRILHO + X["largura"] - 2 * X["borda_livre"]
larg_i = max(P["largura"] + fp, placa_ocupa + faixa)
fundo_i = max(P["fundo"] + fp, X["comprimento"] + 1)
alto_pack = P["altura"] + fp
alto_bay = max(X["abaixo"] + 1 + X["placa"] + X["acima"] + 0.7 + BOSS, N["carga_fundo"] + 3, N["chave_fundo"] + 3)
L, H = larg_i + 2 * w, alto_pack + alto_bay + 3 * w
xd = L / 2; xe = -xd                                          # centrada no acoplador
yi, yr = frente, frente + fundo_i                             # começo e fim do espaço interno
zp = w; zs = w + alto_pack; zb = zs + w; zt = H - w           # pack, prateleira, compartimento, teto
F = yr + tp

# --- caixa ---
caixa = bloco(xe, xd, 0, yr, 0, H).edges("|Y").fillet(3)
caixa = caixa.cut(bloco(xe + w, xd - w, yi, yr, zp, zs)).cut(bloco(xe + w, xd - w, yi, yr, zb, zt))
xf = xe + w + faixa                                           # fim da faixa livre
caixa = caixa.cut(bloco(xe + w, xe + w + 12, yi, yi + 12, zs - 1, zb + 1))   # passagem dos fios do pack
# trilhos da placa (correm no sentido da impressão: sem suporte)
zpl = zb + X["abaixo"] + 1
xp1 = xd - w - TRILHO + X["borda_livre"]; xp0 = xp1 - X["largura"]
fenda = X["placa"] + 0.5
for x0, x1 in ((xd - w - TRILHO, xd - w), (xp0 + X["borda_livre"] - TRILHO, xp0 + X["borda_livre"])):
    caixa = caixa.union(bloco(x0, x1, yi, yr - 1, zb, zpl + fenda + 2))
caixa = caixa.cut(bloco(xp0 - 0.3, xp1 + 0.3, yi, yr, zpl, zpl + fenda))
# torres dos 2 parafusos da tampa, com rampa de 45 graus embaixo
xb = (xe + w + BOSS / 2, xd - w - BOSS / 2); zbo = zt - BOSS / 2
for x, s in zip(xb, (-1, 1)):
    t = bloco(x - BOSS / 2, x + BOSS / 2, yr - 12, yr, zt - BOSS, zt)
    rampa = (cq.Workplane("YZ").polyline([(yr - 12 - BOSS, zt), (yr - 12, zt - BOSS), (yr - 12, zt)]).close()
             .extrude(BOSS).translate((x - BOSS / 2, 0, 0)))
    caixa = caixa.union(t).union(rampa)
furo = lambda x, d, y0, y1: cq.Workplane("XZ").center(x, zbo).circle(d / 2).extrude(-(y1 - y0)).translate((0, y0, 0))
for x in xb:
    caixa = caixa.cut(furo(x, C["parafuso"], yr - 11, yr))
# trava de baixo: cunha de 45 graus que segura a tampa sem parafuso
cunha = lambda g: cq.Workplane("YZ").polyline([(yr, w + g), (yr, 0), (F, 0), (F, w + tp + g)]).close()
caixa = caixa.union(cunha(0).extrude(L - 12).translate((xe + 6, 0, 0)))
# janela do calombo + caminho do fio até em cima (atravessam a parede da frente)
g = 1.0
cz0 = max(w + 2, A["calombo_base"] - A["saida_fio"] - 8); cz1 = A["calombo_base"] + A["calombo_altura"] + g
cx = A["calombo_largura"] / 2 + g
canal = A["fio"] + 1.5
xc0 = max(xe + w + 0.5, -cx - canal)
caixa = caixa.cut(bloco(-cx, cx, 0, yi, cz0, cz1)).cut(bloco(xc0, -cx + 1, 0, yi, cz0, zb + 8))
# 2 rasgos para parafuso M3 no acoplador, com a cabeça afundada
zfix = (min(zb + 14, A["altura"] - 8), max(w + 5, cz0 / 2 + 1))
def rasgo(z, d, y0, y1, comp=6):
    return cq.Workplane("XZ").center(6, z).slot2D(comp + d, d, 90 if z > 40 else 0).extrude(-(y1 - y0)).translate((0, y0, 0))
for z in zfix:
    caixa = caixa.cut(rasgo(z, 3.4, 0, yi)).cut(rasgo(z, 6.5, yi - 2.4, yi))
# chave e entrada de carga no teto, do lado esquerdo
xs = xe + w + faixa / 2
ych = yi + 3 + N["chave_moldura_y"] / 2
yca = ych + N["chave_moldura_y"] / 2 + 3 + N["carga_porca"] / 2
caixa = caixa.cut(bloco(xs - N["chave_x"] / 2, xs + N["chave_x"] / 2, ych - N["chave_y"] / 2, ych + N["chave_y"] / 2, zt - 1, H + 1))
caixa = caixa.cut(cq.Workplane("XY").center(xs, yca).circle(N["carga_furo"] / 2).extrude(w + 2).translate((0, 0, zt - 1)))
# respiros: teto em cima da placa e lateral esquerda
for k in range(4):
    x = xf + 5 + k * 5
    if x + 2 < xd - w - 2:
        caixa = caixa.cut(bloco(x, x + 2, yi + 6, yr - 22, zt - 1, H + 1))
for k in range(3):
    z = zb + 5 + k * 5
    caixa = caixa.cut(bloco(xe - 1, xe + w + 0.01, yi + 8, yr - 22, z, z + 2))

# --- tampa ---
gp = C["folga_peca"]
tampa = bloco(xe, xd, yr, F, 0, H).edges("|Y").fillet(3)
tampa = tampa.cut(cunha(gp).extrude(L + 2).translate((xe - 1, 0, 0)))
for x in xb:
    tampa = tampa.cut(furo(x, 3.4, yr - 1, F + 1)).cut(furo(x, 6.4, F - 1.6, F + 1))

# --- peças de verdade (para conferir se algo bate) ---
pecas = {
    "pack": bloco(xd - w - fp / 2 - P["largura"], xd - w - fp / 2, yi + fp / 2, yi + fp / 2 + P["fundo"], zp + fp / 2, zp + fp / 2 + P["altura"]),
    "placa": bloco(xp0, xp1, yi + .5, yi + .5 + X["comprimento"], zpl + .2, zpl + .2 + X["placa"]),
    "componentes": bloco(xp0 + X["borda_livre"] + .1, xp1 - X["borda_livre"] - .1, yi + .5, yi + .5 + X["comprimento"], zpl + .2 + X["placa"], zpl + .2 + X["placa"] + X["acima"]),
    "chave": bloco(xs - N["chave_x"] / 2 + .1, xs + N["chave_x"] / 2 - .1, ych - N["chave_y"] / 2 + .1, ych + N["chave_y"] / 2 - .1, H - N["chave_fundo"], H),
    "entrada_carga": cq.Workplane("XY").center(xs, yca).circle(N["carga_furo"] / 2 - .1).extrude(N["carga_fundo"]).translate((0, 0, H - N["carga_fundo"])),
    "fusivel": bloco(xe + w + 1, xe + w + 8, yr - 30, yr - 2, zb + .5, zb + 7.5),
    "calombo": bloco(-A["calombo_largura"] / 2, A["calombo_largura"] / 2, 0, A["calombo_sobe"], A["calombo_base"], A["calombo_base"] + A["calombo_altura"]),
}
acoplador = bloco(-A["largura"] / 2, A["largura"] / 2, -14, 0, 0, A["altura"])

# --- das contas (canhoto) para o mundo real (destro) ---
caixa, tampa, acoplador = (s.mirror("YZ") for s in (caixa, tampa, acoplador))
pecas = {n: s.mirror("YZ") for n, s in pecas.items()}


def conferir():
    vol = lambda s: sum(k.Volume() for k in s.vals()) if s.vals() else 0
    erros = []
    tudo = {"caixa": caixa, "tampa": tampa, **pecas}
    nomes = list(tudo)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            v = vol(tudo[a].intersect(tudo[b]))
            if v > 0.5: erros.append(f"{a} bate em {b} ({v:.0f} mm3)")
    for n, s in (("caixa", caixa), ("tampa", tampa)):
        if s.solids().size() != 1 or not s.val().isValid(): erros.append(f"{n}: peça quebrada em {s.solids().size()} partes")
    if H - A["altura"] > C["subir_max"]: erros.append(f"passa {H - A['altura']:.1f} mm do topo do acoplador (máx. {C['subir_max']})")
    for n in ("chave", "entrada_carga"):
        if pecas[n].val().BoundingBox().center.x <= 0: erros.append(f"{n} ficou à direita, do lado do REC e da mão (modelo espelhado)")
    if xe + w > xc0: erros.append("caminho do fio saiu da caixa")
    return erros


if __name__ == "__main__":
    print(f"Por fora: {L:.1f} larg x {H:.1f} alt x {F:.1f} fundo mm | passa {H - A['altura']:.1f} mm acima do acoplador")
    print(f"Plástico: {(caixa.val().Volume() + tampa.val().Volume()) / 1000 * 1.27:.0f} g em PETG, se fosse maciço")
    e = conferir()
    print("ERROS:\n - " + "\n - ".join(e) if e else "Conferência: nada bate em nada")
    if e: sys.exit(1)
    for n, s in (("caixa", caixa), ("tampa", tampa)):
        # posição de impressão: caixa com a frente na mesa; tampa deitada pelo lado de fora
        q = s.rotate((0, 0, 0), (1, 0, 0), 90 if n == "caixa" else -90)
        b = q.val().BoundingBox(); q = q.translate((-b.center.x, -b.center.y, -b.zmin))
        cq.exporters.export(q, str(SAIDA / f"{PRE}{n}.stl"), tolerance=0.05, angularTolerance=0.2)
        cq.exporters.export(q, str(SAIDA / f"{PRE}{n}.step"))
    print("Gravado em", SAIDA)
