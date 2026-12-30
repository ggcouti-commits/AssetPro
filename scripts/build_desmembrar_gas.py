# -*- coding: utf-8 -*-
"""Gera o Desmembrar da tela de gas do App Inventariantes (Tela_EditarItemGasColeta).

Parte do painel cColDesmembrar da tela eletrica (Tela_EditarItemColeta) e do botao
btnGcDuplicar da tela de gas, e troca a gravacao pelos campos de gas.

Uso: python scripts/build_desmembrar_gas.py <Tela_EditarItemColeta.pa.yaml> <Tela_EditarItemGasColeta.pa.yaml> <saida_dir>
Saidas:
  btnGcDesmembrar.yaml  -> colar dentro de cGcAcoes (barra de botoes)
  cGcDesmembrar.yaml    -> colar na tela (nivel da tela, como os overlays de foto)
"""
import re
import sys
from pathlib import Path

ELE = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
GAS = Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()
OUT = Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)


def find(lines, pat, start=0):
    rx = re.compile(pat)
    for i in range(start, len(lines)):
        if rx.search(lines[i]):
            return i
    raise SystemExit("nao achei: " + pat)


def ctrl_block(lines, name):
    """Linhas do controle `name` (ate o proximo irmao ou pai)."""
    a = find(lines, r"^\s+- %s:$" % re.escape(name))
    pad = len(lines[a]) - len(lines[a].lstrip())
    b = a + 1
    while b < len(lines) and (not lines[b].strip() or len(lines[b]) - len(lines[b].lstrip()) > pad):
        b += 1
    while not lines[b - 1].strip():
        b -= 1
    return [l[pad:] if l.strip() else "" for l in lines[a:b]]


def set_prop(blk, prop, formula):
    """Troca a propriedade `prop` (nivel Properties do controle raiz) por `formula` (sem '=')."""
    i = next(k for k, l in enumerate(blk) if re.match(r"^    Properties:$", l))
    j = next((k for k in range(i + 1, len(blk)) if re.match(r"^      %s:" % prop, blk[k])), None)
    new = ["      %s: |-" % prop] + ["        " + ("=" if n == 0 else "") + l if l else "" for n, l in enumerate(formula.splitlines())]
    if len(formula.splitlines()) == 1:
        new = ["      %s: =%s" % (prop, formula)]
    if j is None:
        # insere em ordem alfabetica
        k = i + 1
        while k < len(blk) and re.match(r"^      [A-Za-z]", blk[k]) and blk[k].split(":")[0].strip() < prop:
            k += 1
            while k < len(blk) and re.match(r"^        ", blk[k]):
                k += 1
        blk[k:k] = new
        return
    e = j + 1
    while e < len(blk) and (re.match(r"^        ", blk[e]) or not blk[e].strip()):
        e += 1
    blk[j:e] = new


# ====================== botao na barra de acoes ======================
btn = ctrl_block(GAS, "btnGcDuplicar")
btn[0] = "- btnGcDesmembrar:"
txt = "\n".join(btn)
SVG_COPY_START = "\"<rect x='128' y='128' width='336' height='336'"
i0 = txt.index(SVG_COPY_START)
i1 = txt.index("</svg>\"", i0) + len("</svg>\"")
SVG_SPLIT = ("\"<path d='M256,448V272' style='fill:none;stroke:#000;stroke-linecap:round;stroke-linejoin:round;stroke-width:32px'/>"
             "<path d='M256,272,144,144' style='fill:none;stroke:#000;stroke-linecap:round;stroke-linejoin:round;stroke-width:32px'/>"
             "<path d='M256,272,368,144' style='fill:none;stroke:#000;stroke-linecap:round;stroke-linejoin:round;stroke-width:32px'/>"
             "<polyline points='128 224 128 128 224 128' style='fill:none;stroke:#000;stroke-linecap:round;stroke-linejoin:round;stroke-width:32px'/>"
             "<polyline points='288 128 384 128 384 224' style='fill:none;stroke:#000;stroke-linecap:round;stroke-linejoin:round;stroke-width:32px'/></svg>\"")
txt = txt[:i0] + SVG_SPLIT + txt[i1:]
txt = txt.replace('IconText: "Duplicar"', 'IconText: "Desmembrar"')
txt = txt.replace('AccessibleLabel: ="Duplicar como nova sobra"', 'AccessibleLabel: ="Desmembrar o item em mais registros"')
btn = txt.splitlines()
set_prop(btn, "OnSelect", """Clear(colGcDesmPartes);
Set(varGcDesmPor, Blank());
Set(varGcDesmItemID, varColItem.ID);
Set(varGcDesmOn, true);
Reset(inpGcDesmPor)""")
set_prop(btn, "Visible", """varColModo = "ITEM"
&& gblSEselecionada.Status <> "Finalizada"
&& Coalesce(varColItem.Quantidade, 0) > 1
&& !StartsWith(Coalesce(Text(varColItem.CodAsset), ""), "SOBRA-")
&& !IsBlank(varColItem.ID)""")
set_prop(btn, "DisplayMode", "DisplayMode.Edit")
(OUT / "btnGcDesmembrar.yaml").write_text("\n".join(btn) + "\n", encoding="utf-8")

# ====================== painel ======================
pan = ctrl_block(ELE, "cColDesmembrar")
txt = "\n".join(pan)
names = sorted({m.group(1) for m in re.finditer(r"^\s*- ([A-Za-z0-9_]+):$", txt, re.M)}, key=len, reverse=True)
for n in names:
    txt = re.sub(r"\b%s\b" % re.escape(n), n.replace("Col", "Gc", 1), txt)
txt = re.sub(r"\bcolDesmPartes\b", "colGcDesmPartes", txt)
txt = re.sub(r"\bvarDesmPor\b", "varGcDesmPor", txt)
txt = re.sub(r"\bvarDesmOn\b", "varGcDesmOn", txt)
pan = txt.splitlines()

# linha da parte ocupa a largura da galeria (ajuste do Fenomeno, 18.12)
i = find(pan, r"^\s+- cGcDesmParteRow:$")
j = find(pan, r"^\s+Width: =320$", i)
pan[j] = pan[j].replace("320", "Parent.TemplateWidth")

# o Visible fica so no fundo de tela inteira (rules/popup-fundo-tela-inteira.mdc)
pan = [l for l in pan if not re.match(r"^      Visible:", l)]

# descricao do item no painel (gas: codigo + descricao + complementar)
a = find(pan, r"^\s+- lblGcDesmItemDesc:$")
sub = ctrl_block(pan, "lblGcDesmItemDesc")
pad = len(pan[a]) - len(pan[a].lstrip())
set_prop(sub, "Text", """Coalesce(Text(varColItem.CodAsset), "")
& " · " & Coalesce(varColItem.DescricaoBem, varColItem.DescricaoTUC, "")
& If(IsBlank(Trim(Coalesce(varColItem.DescricaoComplementar, ""))), "", " · " & varColItem.DescricaoComplementar)""")
pan[a:a + len(ctrl_block(pan, "lblGcDesmItemDesc"))] = [(" " * pad + l) if l else "" for l in sub]

CRIAR = """With(
    {
        codRef: Text(varColItem.CodAsset),
        idPai: varColItem.ID,
        item: varColItem
    },
    // refazer: apaga as partes que ja existiam deste item (por ID, sem filtrar a lista grande)
    ForAll(
        Filter(colColItens, StartsWith(Coalesce(Text(CodAsset), ""), codRef & "-P")) As velha,
        Remove(Inventario, LookUp(Inventario, ID = velha.ID))
    );
    RemoveIf(colColItens, StartsWith(Coalesce(Text(CodAsset), ""), codRef & "-P"));
    Set(
        varColGravado,
        Patch(
            Inventario,
            LookUp(Inventario, ID = idPai),
            {
                Quantidade: LookUp(colGcDesmPartes, N = 1).Qtd,
                QtdeContado: 0,
                Tag: "",
                Fabricante: "",
                Modelo: "",
                NumSerie: "",
                Ano: Blank(),
                Observacoes: "",
                Origem: "DESMEMBRADO",
                Status: Blank(),
                Sobra: Blank(),
                ValidadoPor: ""
            }
        )
    );
    If(
        !IsEmpty(Errors(Inventario)) || IsBlank(varColGravado.ID),
        Notify(
            "Não foi possível desmembrar: " & Coalesce(First(Errors(Inventario)).Message, "erro desconhecido"),
            NotificationType.Error
        ),
        Patch(colColItens, LookUp(colColItens, ID = idPai), varColGravado);
        ForAll(
            Filter(colGcDesmPartes, N > 1) As parte,
            Collect(
                colColItens,
                Patch(
                    Inventario,
                    Defaults(Inventario),
                    {
                        CodInventario: gblInventarioSelecionado.CodInventario,
                        CodSE: gblSEselecionada.CodSE,
                        NomeSE: gblSEselecionada.NomeSE,
                        CodAsset: codRef & "-P" & Text(parte.N),
                        IdItem: Coalesce(item.IdItem, 0) + parte.N / 1000,
                        Imobilizado: Coalesce(item.Imobilizado, ""),
                        Projeto: Coalesce(item.Projeto, ""),
                        TI: Coalesce(item.TI, gblSEselecionada.TI, 0),
                        LocalInstalacao: Coalesce(item.LocalInstalacao, gblSEselecionada.LocalInstalacao, 0),
                        ArranjoFisico: Coalesce(item.ArranjoFisico, gblSEselecionada.ArranjoFisico, 0),
                        CodTUC: Coalesce(item.CodTUC, 0),
                        DescricaoTUC: Coalesce(item.DescricaoTUC, ""),
                        DescricaoBem: Coalesce(item.DescricaoBem, ""),
                        DescricaoComplementar: Coalesce(item.DescricaoComplementar, ""),
                        Diametro: Coalesce(item.Diametro, ""),
                        ClassePressao: Coalesce(item.ClassePressao, ""),
                        IdUC: Coalesce(item.IdUC, ""),
                        Unidade: Coalesce(item.Unidade, "UN"),
                        Elegivel: Coalesce(item.Elegivel, ""),
                        Reserva: Coalesce(item.Reserva, ""),
                        Quantidade: parte.Qtd,
                        QtdeContado: 0,
                        Tag: "",
                        Fabricante: "",
                        Modelo: "",
                        NumSerie: "",
                        Ano: Blank(),
                        Observacoes: "",
                        Status: Blank(),
                        Sobra: Blank(),
                        ValidadoPor: "",
                        Origem: "DESMEMBRADO"
                    }
                )
            )
        );
        If(
            IsEmpty(Errors(Inventario)),
            Set(varColRecibo, codRef & " → desmembrado em " & CountRows(colGcDesmPartes) & " · " & Text(Now(), "hh:mm")),
            Notify(
                "Parte das peças não foi gravada: " & Coalesce(First(Errors(Inventario)).Message, "erro desconhecido"),
                NotificationType.Error
            )
        );
        Set(varColItem, LookUp(colColItens, ID = idPai));
        Set(varColModo, "ITEM");
        Set(varColAba, "FALTA");
        Set(varGcDesmOn, false);
        Clear(colGcDesmPartes);
        Set(varGcDesmPor, Blank());
        Navigate(Tela_InventarioColeta, ScreenTransition.None)
    )
)"""
a = find(pan, r"^\s+- btnGcCriarDesm:$")
sub = ctrl_block(pan, "btnGcCriarDesm")
n_old = len(sub)
pad = len(pan[a]) - len(pan[a].lstrip())
set_prop(sub, "OnSelect", CRIAR)
pan[a:a + n_old] = [(" " * pad + l) if l else "" for l in sub]

FUNDO = """- cGcDesmembrarOut:
    Control: GroupContainer@1.5.0
    Variant: ManualLayout
    Properties:
      DropShadow: =DropShadow.None
      Fill: =RGBA(0, 0, 0, 0.6)
      Height: =Parent.Height
      RadiusBottomLeft: =0
      RadiusBottomRight: =0
      RadiusTopLeft: =0
      RadiusTopRight: =0
      Visible: =varGcDesmOn && varGcDesmItemID = varColItem.ID
      Width: =Parent.Width
    Children:""".splitlines()
pan = FUNDO + [("      " + l) if l else "" for l in pan]

(OUT / "cGcDesmembrar.yaml").write_text("\n".join(pan) + "\n", encoding="utf-8")
print("ok", len(btn), len(pan))
