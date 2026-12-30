# -*- coding: utf-8 -*-
"""Gera Tela_EditarItemGasColeta (App Inventariantes, desktop) a partir de:
- layout/estilo/overlay de fotos de Tela_EditarItemColeta (snapshot live)
- campos de gas do App Mobile (Tela_EditarItemGas)
Grava online no SharePoint (Patch Inventario) - premissa do Inventariantes.

Uso: python scripts/build_tela_editaritemgascoleta.py <snapshot Tela_EditarItemColeta.pa.yaml> <saida_dir>
Saidas: Tela_EditarItemGasColeta.pa.yaml (tela inteira), controles.yaml (so os filhos), OnVisible.txt
"""
import re
import sys
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
src_lines = SRC.read_text(encoding="utf-8").splitlines()


def find_line(pattern, start=0):
    rx = re.compile(pattern)
    for i in range(start, len(src_lines)):
        if rx.search(src_lines[i]):
            return i
    raise SystemExit("nao achei: " + pattern)


def block(start_pat, end_pat):
    a = find_line(start_pat)
    b = find_line(end_pat, a + 1)
    return src_lines[a:b]


# ---------- template do botao Mundo Power (Image) ----------
i_conf = find_line(r"^\s+- btnColConfirmado:$")
i_img = find_line(r"^\s+Image: \|-$", i_conf)
i_end = find_line(r"^\s+LayoutMinHeight:", i_img)
img_lines = src_lines[i_img + 1:i_end]
ind = len(img_lines[0]) - len(img_lines[0].lstrip())
IMG_TEMPLATE = "\n".join(l[ind:] if l.strip() else "" for l in img_lines)
assert IMG_TEMPLATE.startswith("=With({")


def svg_of(btn):
    i = find_line(r"^\s+- %s:$" % btn)
    j = find_line(r"IconSVG:", i)
    return src_lines[j + 1].strip()  # linha com "....</svg>"


SVG_CHECK = svg_of("btnColConfirmado")
SVG_X = svg_of("btnColNaoEncontrado")
SVG_SAVE = svg_of("btnColSalvarItem")
SVG_FOTO = svg_of("btnColFotoItem")
SVG_COPY = ("\"<rect x='128' y='128' width='336' height='336' rx='57' ry='57' style='fill:none;stroke:#000;"
            "stroke-linejoin:round;stroke-width:32px'/><path d='M383.5,128l.5-24a56.16,56.16,0,0,0-56-56H112a64.19,"
            "64.19,0,0,0-64,64V328a56.16,56.16,0,0,0,56,56h24' style='fill:none;stroke:#000;stroke-linecap:round;"
            "stroke-linejoin:round;stroke-width:32px'/></svg>\"")


def mp_image(svg, text, icon_color, text_color):
    t = IMG_TEMPLATE.splitlines()
    out = []
    k = 0
    while k < len(t):
        line = t[k]
        if line.strip() == "IconSVG:":
            out.append(line)
            out.append(line.replace("IconSVG:", "") + svg)
            k += 2
            continue
        s = line.strip()
        if s.startswith("IconText:"):
            line = line[: len(line) - len(line.lstrip())] + "IconText: " + text + ","
        elif s.startswith("IconColor:"):
            line = line[: len(line) - len(line.lstrip())] + "IconColor: " + icon_color + ","
        elif s.startswith("TextColor:"):
            line = line[: len(line) - len(line.lstrip())] + "TextColor: " + text_color + ","
        out.append(line)
        k += 1
    return "\n".join(out)


# ---------- emissor YAML ----------
class C:
    def __init__(self, name, control, props, children=None, variant=None):
        self.name, self.control, self.props = name, control, props
        self.children, self.variant = children or [], variant


def emit_prop(k, v, pad):
    v = v if v.startswith("=") else "=" + v
    if "\n" in v or ": " in v or " #" in v or v.endswith(":"):
        lines = [pad + k + ": |-"]
        for l in v.splitlines():
            lines.append(pad + "  " + l if l else "")
        return lines
    return [pad + k + ": " + v]


def emit(c, pad):
    out = [pad + "- " + c.name + ":"]
    p2 = pad + "    "
    out.append(p2 + "Control: " + c.control)
    if c.variant:
        out.append(p2 + "Variant: " + c.variant)
    out.append(p2 + "Properties:")
    for k in sorted(c.props):
        out += emit_prop(k, c.props[k], p2 + "  ")
    if c.children:
        out.append(p2 + "Children:")
        for ch in c.children:
            out += emit(ch, p2 + "  ")
    return out


# ---------- componentes ----------
EDIT = 'If(gblSEselecionada.Status = "Finalizada", DisplayMode.View, DisplayMode.Edit)'


def gc(name, props, children, variant="AutoLayout"):
    return C(name, "GroupContainer@1.5.0", props, children, variant)


def card(name, height, children, extra=None):
    p = {
        "DropShadow": "DropShadow.Semibold", "Fill": "Cor.BackgroundStandard", "FillPortions": "0",
        "Height": str(height), "LayoutAlignItems": "LayoutAlignItems.Stretch",
        "LayoutDirection": "LayoutDirection.Horizontal", "LayoutGap": "8", "LayoutMinHeight": "0",
        "LayoutMinWidth": "0", "PaddingBottom": "10", "PaddingLeft": "20", "PaddingRight": "20",
        "PaddingTop": "10", "RadiusBottomLeft": "15", "RadiusBottomRight": "15", "RadiusTopLeft": "15",
        "RadiusTopRight": "15",
    }
    p.update(extra or {})
    return gc(name, p, children)


def field(name, portions, children):
    return gc(name, {
        "DropShadow": "DropShadow.None", "Fill": "Cor.Transparent", "FillPortions": str(portions),
        "LayoutAlignItems": "LayoutAlignItems.Stretch", "LayoutDirection": "LayoutDirection.Vertical",
        "LayoutGap": "4", "LayoutMinHeight": "0", "LayoutMinWidth": "0", "PaddingLeft": "10", "PaddingRight": "10",
    }, children)


def row(name, height, children, gap=6):
    return gc(name, {
        "DropShadow": "DropShadow.None", "Fill": "Cor.Transparent", "FillPortions": "0", "Height": str(height),
        "LayoutAlignItems": "LayoutAlignItems.Stretch", "LayoutDirection": "LayoutDirection.Horizontal",
        "LayoutGap": str(gap), "LayoutMinHeight": "0", "LayoutMinWidth": "0",
    }, children)


def label(name, text, extra=None):
    p = {
        "AlignInContainer": "AlignInContainer.Stretch", "Color": "Cor.NeutralL30", "FontWeight": "FontWeight.Semibold",
        "Height": "20", "LayoutMinHeight": "0", "LayoutMinWidth": "0", "PaddingBottom": "0", "PaddingLeft": "0",
        "PaddingRight": "0", "PaddingTop": "0", "Size": "12", "Text": text, "Wrap": "false",
    }
    p.update(extra or {})
    return C(name, "ModernText@1.0.0", p)


def base_label(caption, base_expr):
    return '"%s" & If(varColModo = "ITEM", " · base: " & Coalesce(%s, "—"), "")' % (caption, base_expr)


def tinput(name, acc, default, extra=None):
    p = {
        "AccessibleLabel": '"%s"' % acc, "AlignInContainer": "AlignInContainer.Stretch",
        "Appearance": "Appearance.FilledLighter", "BorderColor": "Cor.Border", "BorderThickness": "1",
        "Default": default, "DisplayMode": EDIT, "Height": "40", "LayoutMinHeight": "16", "LayoutMinWidth": "16",
        "RadiusBottomLeft": "10", "RadiusBottomRight": "10", "RadiusTopLeft": "10", "RadiusTopRight": "10",
    }
    p.update(extra or {})
    return C(name, "ModernTextInput@1.1.3", p)


def combo(name, acc, items, display, default_sel, onchange, extra=None):
    p = {
        "AccessibleLabel": '"%s"' % acc, "AlignInContainer": "AlignInContainer.Stretch",
        "Appearance": "Appearance.FilledLighter", "BorderColor": "Cor.Border", "BorderThickness": "1",
        "DefaultSelectedItems": default_sel, "DisplayMode": EDIT, "Height": "40",
        "InputTextPlaceholder": '"Selecione"', "ItemDisplayText": display, "Items": items,
        "LayoutMinHeight": "16", "LayoutMinWidth": "16", "OnChange": onchange, "RadiusBottomLeft": "10",
        "RadiusBottomRight": "10", "RadiusTopLeft": "10", "RadiusTopRight": "10", "SelectMultiple": "false",
    }
    p.update(extra or {})
    return C(name, "ModernCombobox@1.1.2", p)


def pill(name, text, active, onselect):
    return C(name, "Classic/Button@2.2.0", {
        "AlignInContainer": "AlignInContainer.Center", "BorderColor": "Self.Fill",
        "Color": "If(%s, Cor.PrimaryD30, Cor.NeutralL30)" % active, "DisplayMode": EDIT,
        "Fill": "If(%s, Cor.PrimaryL90, Cor.NeutralL90)" % active, "Font": "Font.'Open Sans'", "Height": "32",
        "OnSelect": onselect, "RadiusBottomLeft": "100", "RadiusBottomRight": "100", "RadiusTopLeft": "100",
        "RadiusTopRight": "100", "Size": "11", "Text": '"%s"' % text, "Width": "90",
    })


def mp_button(name, acc, svg, text, icon_color, text_color, fill, border, onselect, visible=None,
              display=None, portions="1", width=None):
    p = {
        "AccessibleLabel": '"%s"' % acc, "AlignInContainer": "AlignInContainer.Center", "BorderColor": border,
        "BorderThickness": "1", "DisabledBorderColor": "Cor.Disabled", "DisabledFill": "Cor.Disabled", "Fill": fill,
        "FocusedBorderThickness": "1", "Height": "40", "HoverBorderColor": "ColorFade(Self.BorderColor, -10%)",
        "HoverFill": "ColorFade(Self.Fill, -10%)", "Image": mp_image(svg, text, icon_color, text_color)[1:],
        "LayoutMinHeight": "16", "LayoutMinWidth": "16", "OnSelect": onselect, "PaddingBottom": "5",
        "PaddingTop": "5", "PressedBorderColor": "ColorFade(Self.BorderColor, -30%)",
        "PressedFill": "ColorFade(Self.Fill, -30%)", "RadiusBottomLeft": "10", "RadiusBottomRight": "10",
        "RadiusTopLeft": "10", "RadiusTopRight": "10", "TabIndex": "0",
    }
    if width:
        p["Width"] = width
    else:
        p["FillPortions"] = portions
    if visible:
        p["Visible"] = visible
    if display:
        p["DisplayMode"] = display
    return C(name, "Image@2.2.3", p)


# ---------- formulas ----------
DESC_AUTO = """With(
    {
        atual: Trim(Coalesce(inpGcDescComp.Text, "")),
        auto: Trim(Coalesce(varGcDescAuto, "")),
        frase: Trim(
            Coalesce(varGcDesc, "")
            & If(IsBlank(Coalesce(varGcDiam, "")), "", " " & Substitute(varGcDiam, "-", " "))
            & If(IsBlank(Coalesce(varGcPressao, "")), "", " " & varGcPressao & " Pa")
        )
    },
    If(
        IsBlank(atual) || Upper(atual) = Upper(auto),
        Set(varGcDescComp, frase);
        Set(varGcDescAuto, frase);
        Reset(inpGcDescComp)
    )
)"""

RESET_ALL = """Reset(cmbGcDesc);
Reset(cmbGcUC);
Reset(inpGcDescComp);
Reset(inpGcQtd);
Reset(cmbGcUM);
Reset(cmbGcDiam);
Reset(cmbGcPressao);
Reset(inpGcFab);
Reset(inpGcMod);
Reset(inpGcSerie);
Reset(inpGcAno);
Reset(inpGcTag);
Reset(inpGcPat);
Reset(inpGcObs)"""

ON_VISIBLE = """=If(IsBlank(Cor), Set(Cor, CoresLight); Set(TCor, TextCoresLight));
If(
    IsEmpty(colColFotos),
    ClearCollect(
        colColFotos,
        Filter(Fotos, CodInventario = gblInventarioSelecionado.CodInventario && CodSE = gblSEselecionada.CodSE)
    )
);
Set(varColRecibo, "");
Set(varColFotoExcluir, Blank());
Set(varColFotoAberto, false);
If(
    varColModo = "SOBRA_NOVA",
    Set(varColItem, Blank());
    Set(varColDesfecho, Blank()),
    Set(
        varColDesfecho,
        Switch(Coalesce(varColItem.Status, ""), "ADERENTE", "CONFIRMACAO", "NÃO_ELEGIVEL", "NAO_ENCONTRADO", "CONFIRMACAO")
    )
);
Set(varGcDesc, Upper(Trim(Coalesce(varColItem.DescricaoBem, ""))));
Set(varGcUC, varColItem.CodTUC);
Set(varGcDescComp, Coalesce(varColItem.DescricaoComplementar, ""));
Set(varGcDescAuto, "");
Set(varGcDiam, Coalesce(varColItem.Diametro, ""));
Set(varGcDiamGrand, If(EndsWith(Coalesce(varColItem.Diametro, ""), "-MM"), "MM", "POL"));
Set(varGcPressao, Coalesce(varColItem.ClassePressao, ""));
Set(varGcUM, Coalesce(varColItem.Unidade, "UN"));
Set(
    varGcQtd,
    If(
        varColModo = "SOBRA_NOVA",
        "1",
        Text(If(Coalesce(varColItem.Status, "") = "ADERENTE" || varColModo = "SOBRA", varColItem.QtdeContado, varColItem.Quantidade))
    )
);
Set(varGcFab, Coalesce(varColItem.Fabricante, ""));
Set(varGcMod, Coalesce(varColItem.Modelo, ""));
Set(varGcSerie, Coalesce(varColItem.NumSerie, ""));
Set(varGcAno, If(IsBlank(varColItem.Ano), "", Text(varColItem.Ano)));
Set(varGcTag, Coalesce(varColItem.Tag, ""));
Set(varGcPat, Coalesce(varColItem.IdUC, ""));
Set(varGcObs, Coalesce(varColItem.Observacoes, ""));
Set(varGcElegivel, Upper(Trim(Coalesce(varColItem.Elegivel, "SIM"))) <> "NÃO");
Set(varGcReserva, Upper(Trim(Coalesce(varColItem.Reserva, "NÃO"))) = "SIM");
""" + RESET_ALL

REC = """{
            CodTUC: Coalesce(Value(cmbGcUC.Selected.Codigo), varGcUC),
            DescricaoTUC: Coalesce(
                cmbGcUC.Selected.Descricao,
                LookUp(colGasUC, Value(Codigo) = varGcUC, Descricao),
                varColItem.DescricaoTUC,
                ""
            ),
            DescricaoBem: Upper(Trim(Coalesce(cmbGcDesc.Selected.Valor, varGcDesc, ""))),
            DescricaoComplementar: Upper(Trim(Coalesce(inpGcDescComp.Text, ""))),
            Diametro: Coalesce(cmbGcDiam.Selected.Valor, varGcDiam, ""),
            ClassePressao: Coalesce(cmbGcPressao.Selected.Valor, varGcPressao, ""),
            Tag: Upper(Trim(Coalesce(inpGcTag.Text, ""))),
            IdUC: Upper(Trim(Coalesce(inpGcPat.Text, ""))),
            Unidade: Coalesce(cmbGcUM.Selected.Valor, varGcUM, "UN"),
            Elegivel: If(varGcElegivel, "SIM", "NÃO"),
            Reserva: If(varGcReserva, "SIM", "NÃO"),
            Fabricante: Upper(Trim(Coalesce(inpGcFab.Text, ""))),
            Modelo: Upper(Trim(Coalesce(inpGcMod.Text, ""))),
            NumSerie: Upper(Trim(Coalesce(inpGcSerie.Text, ""))),
            Ano: If(IsNumeric(inpGcAno.Text), Value(inpGcAno.Text), Blank()),
            Observacoes: Upper(Trim(Coalesce(inpGcObs.Text, ""))),
            ValidadoPor: gblUsuario.Nome
        }"""

SALVAR = """=Set(varColDesfechoSalvo, varColDesfecho);
Set(varGcQtdSalva, If(varColDesfecho = "NAO_ENCONTRADO", 0, Value(inpGcQtd.Text)));
Switch(
    varColModo,
    "SOBRA_NOVA",
    Set(
        varColNovoCod,
        "SOBRA-" & gblSEselecionada.CodSE & "-" & Text(
            Max(
                Filter(
                    Inventario,
                    CodInventario = gblInventarioSelecionado.CodInventario
                    && CodSE = gblSEselecionada.CodSE
                    && StartsWith(CodAsset, "SOBRA-" & gblSEselecionada.CodSE & "-")
                ),
                IfError(Value(Last(Split(CodAsset, "-")).Value), 0)
            ) + 1,
            "00"
        )
    );
    Set(
        varColGravado,
        Patch(
            Inventario,
            Defaults(Inventario),
        REC_HERE,
            {
                CodInventario: gblInventarioSelecionado.CodInventario,
                CodSE: gblSEselecionada.CodSE,
                NomeSE: gblSEselecionada.NomeSE,
                CodAsset: varColNovoCod,
                Quantidade: varGcQtdSalva,
                QtdeContado: varGcQtdSalva,
                Origem: "CAMPO",
                Status: "ADERENTE",
                Sobra: "SOBRA_FISICA"
            }
        )
    ),
    "SOBRA",
    Set(
        varColGravado,
        Patch(
            Inventario,
            LookUp(Inventario, ID = varColItem.ID),
        REC_HERE,
            {
                Quantidade: varGcQtdSalva,
                QtdeContado: varGcQtdSalva,
                Status: "ADERENTE"
            }
        )
    ),
    Set(
        varColGravado,
        Patch(
            Inventario,
            LookUp(Inventario, ID = varColItem.ID),
        REC_HERE,
            {
                Status: If(varColDesfechoSalvo = "NAO_ENCONTRADO", "NÃO_ELEGIVEL", "ADERENTE"),
                Sobra: If(varColDesfechoSalvo = "NAO_ENCONTRADO", "SOBRA_CONTABIL", Blank()),
                QtdeContado: varGcQtdSalva
            }
        )
    )
);
If(
    IsEmpty(Errors(Inventario)) && !IsBlank(varColGravado.ID),
    If(
        varColModo = "SOBRA_NOVA",
        Collect(colColItens, varColGravado);
        RemoveIf(
            colInventarioBase,
            CodInventario = varColGravado.CodInventario && CodAsset = varColGravado.CodAsset
        );
        Collect(colInventarioBase, varColGravado),
        Patch(colColItens, LookUp(colColItens, ID = varColGravado.ID), varColGravado)
    );
    If(
        Coalesce(gblSEselecionada.Status, "Pendente") = "Pendente",
        Patch(Subestacoes, LookUp(Subestacoes, ID = gblSEselecionada.ID), {Status: "Em campo"});
        Patch(colSubestacoes, LookUp(colSubestacoes, ID = gblSEselecionada.ID), {Status: "Em campo"});
        Set(gblSEselecionada, Patch(gblSEselecionada, {Status: "Em campo"}))
    );
    Set(
        varColRecibo,
        varColGravado.CodAsset
        & Switch(
            varColModo,
            "SOBRA_NOVA", " → Sobra criada · ",
            "SOBRA", " → Sobra atualizada · ",
            If(varColDesfechoSalvo = "NAO_ENCONTRADO", " → Não encontrado · ", " → Confirmado · ")
        )
        & gblUsuario.Nome & " · " & Text(Now(), "hh:mm")
    );
    If(varColModo = "SOBRA_NOVA", Set(varColAba, "SOBRAS"));
    Set(varColItem, LookUp(colColItens, ID = varColGravado.ID));
    Set(varColModo, If(varColModo = "SOBRA_NOVA", "SOBRA", varColModo));
    Navigate(Tela_InventarioColeta, ScreenTransition.None),
    Notify(
        "Não foi possível salvar no SharePoint: " & Coalesce(First(Errors(Inventario)).Message, "erro desconhecido"),
        NotificationType.Error
    )
)""".replace("        REC_HERE", "            " + REC.replace("\n", "\n    "))

SALVAR_DISPLAY = """=If(
    gblSEselecionada.Status = "Finalizada"
    || (varColModo <> "SOBRA_NOVA" && IsBlank(varColItem.ID))
    || (varColModo = "ITEM" && IsBlank(varColDesfecho))
    || (
        varColDesfecho <> "NAO_ENCONTRADO"
        && (!IsNumeric(inpGcQtd.Text) || Value(inpGcQtd.Text) <= 0)
    )
    || IsBlank(Coalesce(cmbGcDesc.Selected.Valor, varGcDesc))
    || IsBlank(Coalesce(Value(cmbGcUC.Selected.Codigo), varGcUC)),
    DisplayMode.Disabled,
    DisplayMode.Edit
)"""

DUPLICAR = """=Set(varGcDesc, Coalesce(cmbGcDesc.Selected.Valor, varGcDesc));
Set(varGcUC, Coalesce(Value(cmbGcUC.Selected.Codigo), varGcUC));
Set(varGcDiam, Coalesce(cmbGcDiam.Selected.Valor, varGcDiam));
Set(varGcPressao, Coalesce(cmbGcPressao.Selected.Valor, varGcPressao));
Set(varGcUM, Coalesce(cmbGcUM.Selected.Valor, varGcUM, "UN"));
Set(varGcDescComp, inpGcDescComp.Text);
Set(varGcDescAuto, "");
Set(varGcQtd, Coalesce(inpGcQtd.Text, "1"));
Set(varGcAno, inpGcAno.Text);
Set(varGcObs, inpGcObs.Text);
Set(varGcFab, inpGcFab.Text);
Set(varGcMod, inpGcMod.Text);
Set(varGcSerie, "");
Set(varGcTag, "");
Set(varGcPat, "");
Set(varColModo, "SOBRA_NOVA");
Set(varColItem, Blank());
Set(varColDesfecho, Blank());
Set(varColRecibo, "");
""" + RESET_ALL + """;
Notify("Cópia pronta como nova sobra: preencha TAG, nº de série e patrimônio e clique em Salvar.", NotificationType.Information)"""

CANCELAR = "=Navigate(Tela_InventarioColeta, ScreenTransition.None)"

# ---------- arvore ----------
back_blk = block(r"^\s+- Image6_arrow_back_3:$", r"^\s+- lblEdiTitulo:$")

local_card = card("cGcLocal", 70, [
    gc("cGcLocalTxt", {
        "DropShadow": "DropShadow.None", "Fill": "Cor.Transparent", "FillPortions": "1",
        "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "2", "LayoutMinHeight": "0", "LayoutMinWidth": "0",
        "LayoutAlignItems": "LayoutAlignItems.Stretch", "PaddingLeft": "10", "PaddingRight": "10",
    }, [
        label("lblGcLocalRot", '"Local"'),
        label("lblGcLocal", 'Coalesce(gblSEselecionada.CodSE, "") & " · " & Coalesce(gblSEselecionada.NomeSE, "")'
              ' & If(IsBlank(gblSEselecionada.Municipio), "", " · " & gblSEselecionada.Municipio)'
              ' & If(IsBlank(gblSEselecionada.Segmento), "", " · " & gblSEselecionada.Segmento)'
              ' & If(IsBlank(gblSEselecionada.Tramo), "", " · Tramo " & gblSEselecionada.Tramo)',
              {"Color": "Cor.TextStandard", "Height": "26", "Size": "15"}),
    ]),
])

rowA = card("cGcRowA", 100, [
    field("cGcFDesc", 3, [
        label("lblGcDescRot", base_label("Descrição resumida", "varColItem.DescricaoBem")),
        combo("cmbGcDesc", "Descrição resumida", 'SortByColumns(colGasDescResumida, "Valor", SortOrder.Ascending)',
              "ThisItem.Valor", "Filter(colGasDescResumida, Valor = varGcDesc)",
              "If(\n    !IsBlank(Self.Selected),\n    Set(varGcDesc, Self.Selected.Valor);\n    " + DESC_AUTO.replace("\n", "\n    ") + "\n)"),
    ]),
    field("cGcFUC", 3, [
        label("lblGcUCRot", base_label("UC", 'Text(varColItem.CodTUC, "00") & " - " & varColItem.DescricaoTUC')),
        combo("cmbGcUC", "UC", "colGasUC", 'ThisItem.Codigo & " - " & ThisItem.Descricao',
              "Filter(colGasUC, Value(Codigo) = varGcUC)",
              "If(!IsBlank(Self.Selected), Set(varGcUC, Value(Self.Selected.Codigo)))"),
    ]),
])

rowB = card("cGcRowB", 100, [
    field("cGcFDescComp", 1, [
        label("lblGcDescCompRot", base_label("Descrição técnica complementar", "varColItem.DescricaoComplementar")),
        tinput("inpGcDescComp", "Descrição técnica complementar", "varGcDescComp",
               {"OnChange": "Set(varGcDescComp, Self.Text)"}),
    ]),
])

diam_items = 'Filter(colGasDiametro, EndsWith(Valor, "-" & Coalesce(varGcDiamGrand, "POL")))'
diam_disp = ('If(EndsWith(ThisItem.Valor, "-MM"), Left(ThisItem.Valor, Len(ThisItem.Valor) - 3), '
             'Left(ThisItem.Valor, Len(ThisItem.Valor) - 4))')


def grand(g):
    return ('Set(varGcDiamGrand, "%s");\nSet(varGcDiam, "");\nReset(cmbGcDiam);\n' % g) + DESC_AUTO


rowC = card("cGcRowC", 140, [
    field("cGcFQtd", 2, [
        label("lblGcQtdRot", 'If(varColModo = "ITEM", "Quantidade · base: " & Text(varColItem.Quantidade) & " " & Coalesce(varColItem.Unidade, ""), "Quantidade")'),
        row("cGcQtdLinha", 40, [
            tinput("inpGcQtd", "Quantidade contada", "varGcQtd", {
                "FillPortions": "1", "OnChange": "Set(varGcQtd, Self.Text)",
                "DisplayMode": 'If(gblSEselecionada.Status = "Finalizada" || varColDesfecho = "NAO_ENCONTRADO", DisplayMode.View, DisplayMode.Edit)',
            }),
            combo("cmbGcUM", "Unidade de medida", "colGasUM", "ThisItem.Valor", "Filter(colGasUM, Valor = varGcUM)",
                  "If(!IsBlank(Self.Selected), Set(varGcUM, Self.Selected.Valor))", {"Width": "96"}),
        ]),
    ]),
    field("cGcFDiam", 3, [
        label("lblGcDiamRot", base_label("Diâmetro", "varColItem.Diametro")),
        combo("cmbGcDiam", "Diâmetro", diam_items, diam_disp, "Filter(colGasDiametro, Valor = varGcDiam)",
              "If(\n    !IsBlank(Self.Selected),\n    Set(varGcDiam, Self.Selected.Valor);\n    " + DESC_AUTO.replace("\n", "\n    ") + "\n)"),
        row("cGcDiamGrand", 34, [
            pill("btnGcDiamPOL", "POL", 'Coalesce(varGcDiamGrand, "POL") = "POL"', grand("POL")),
            pill("btnGcDiamMM", "MM", 'varGcDiamGrand = "MM"', grand("MM")),
        ]),
    ]),
    field("cGcFPressao", 3, [
        label("lblGcPressaoRot", base_label("Classe de pressão (Pa)", "varColItem.ClassePressao")),
        combo("cmbGcPressao", "Classe de pressão", "colGasClassePressao", "ThisItem.Valor",
              "Filter(colGasClassePressao, Valor = varGcPressao)",
              "If(\n    !IsBlank(Self.Selected),\n    Set(varGcPressao, Self.Selected.Valor);\n    " + DESC_AUTO.replace("\n", "\n    ") + "\n)"),
    ]),
])


def txt_field(fname, lname, iname, caption, base, var, portions=1):
    return field(fname, portions, [
        label(lname, base_label(caption, base)),
        tinput(iname, caption, var, {"OnChange": "Set(%s, Self.Text)" % var}),
    ])


rowD = card("cGcRowD", 100, [
    txt_field("cGcFFab", "lblGcFabRot", "inpGcFab", "Fabricante", "varColItem.Fabricante", "varGcFab", 2),
    txt_field("cGcFMod", "lblGcModRot", "inpGcMod", "Modelo", "varColItem.Modelo", "varGcMod", 2),
    txt_field("cGcFSerie", "lblGcSerieRot", "inpGcSerie", "Nº de série", "varColItem.NumSerie", "varGcSerie", 2),
    txt_field("cGcFAno", "lblGcAnoRot", "inpGcAno", "Ano", "Text(varColItem.Ano)", "varGcAno", 1),
])


def simnao(fname, lname, caption, base, var, pfx):
    return field(fname, 2, [
        label(lname, base_label(caption, base)),
        row("cGc%sLinha" % pfx, 40, [
            pill("btnGc%sSim" % pfx, "Sim", var, "Set(%s, true)" % var),
            pill("btnGc%sNao" % pfx, "Não", "!" + var, "Set(%s, false)" % var),
        ]),
    ])


rowE = card("cGcRowE", 100, [
    txt_field("cGcFTag", "lblGcTagRot", "inpGcTag", "TAG", "varColItem.Tag", "varGcTag", 2),
    txt_field("cGcFPat", "lblGcPatRot", "inpGcPat", "Número de patrimônio", "varColItem.IdUC", "varGcPat", 2),
    simnao("cGcFEleg", "lblGcElegRot", "Elegível", "varColItem.Elegivel", "varGcElegivel", "Eleg"),
    simnao("cGcFRes", "lblGcResRot", "Reserva", "varColItem.Reserva", "varGcReserva", "Res"),
])

rowF = card("cGcRowF", 130, [
    field("cGcFObs", 1, [
        label("lblGcObsRot", '"Observações de campo"'),
        tinput("inpGcObs", "Observações de campo", "varGcObs",
               {"Height": "72", "OnChange": "Set(varGcObs, Self.Text)"}),
    ]),
], {"LayoutDirection": "LayoutDirection.Vertical"})

ficha = gc("cGcFicha", {
    "DropShadow": "DropShadow.None", "Fill": "Cor.BackgroundScreen", "LayoutAlignItems": "LayoutAlignItems.Stretch",
    "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "20", "LayoutMinHeight": "0", "LayoutMinWidth": "0",
    "LayoutOverflowY": "LayoutOverflow.Scroll", "PaddingBottom": "16", "PaddingLeft": "40", "PaddingRight": "40",
    "PaddingTop": "16", "Visible": '!IsBlank(varColItem.ID) || varColModo = "SOBRA_NOVA"', "Width": "Parent.Width",
}, [local_card, rowA, rowB, rowC, rowD, rowE, rowF])

vazio = C("lblGcVazio", "ModernText@1.0.0", {
    "Align": "Align.Center", "AlignInContainer": "AlignInContainer.Stretch", "Color": "Cor.NeutralL30",
    "FillPortions": "1", "Size": "16", "Text": '"Clique em um item na coleta para editar"',
    "Visible": 'IsBlank(varColItem.ID) && varColModo <> "SOBRA_NOVA"', "Width": "Parent.Width",
})

ITEM_DIS = 'If(gblSEselecionada.Status = "Finalizada" || IsBlank(varColItem.ID), DisplayMode.Disabled, DisplayMode.Edit)'
acoes = gc("cGcAcoes", {
    "DropShadow": "DropShadow.None", "Fill": "Cor.BackgroundScreen", "FillPortions": "0", "Height": "90",
    "LayoutAlignItems": "LayoutAlignItems.Center", "LayoutDirection": "LayoutDirection.Horizontal", "LayoutGap": "15",
    "LayoutMinHeight": "0", "LayoutMinWidth": "0", "PaddingBottom": "8", "PaddingLeft": "40", "PaddingRight": "40",
    "PaddingTop": "8", "Width": "Parent.Width",
}, [
    mp_button("btnGcNaoEncontrado", "Marcar item como não encontrado", SVG_X, '"Não encontrado"',
              'If(varColDesfecho = "NAO_ENCONTRADO", TCor.Delete, TCor.NeutralL30)',
              'If(varColDesfecho = "NAO_ENCONTRADO", TCor.Delete, TCor.NeutralL30)',
              'If(varColDesfecho = "NAO_ENCONTRADO", ColorFade(Cor.Delete, 0.85), Cor.BackgroundStandard)',
              'If(varColDesfecho = "NAO_ENCONTRADO", ColorFade(Cor.Delete, 0.4), Cor.Border)',
              'Set(varColDesfecho, "NAO_ENCONTRADO"); Set(varGcQtd, "0"); Reset(inpGcQtd)',
              'varColModo = "ITEM"', ITEM_DIS),
    mp_button("btnGcConfirmado", "Confirmar item", SVG_CHECK, '"Confirmado"',
              'If(varColDesfecho = "CONFIRMACAO", TCor.SuccessD30, TCor.NeutralL30)',
              'If(varColDesfecho = "CONFIRMACAO", TCor.SuccessD30, TCor.NeutralL30)',
              'If(varColDesfecho = "CONFIRMACAO", Cor.SuccessL90, Cor.BackgroundStandard)',
              'If(varColDesfecho = "CONFIRMACAO", Cor.SuccessL70, Cor.Border)',
              'If(varColDesfecho = "NAO_ENCONTRADO", Set(varGcQtd, Text(varColItem.Quantidade)); Reset(inpGcQtd)); Set(varColDesfecho, "CONFIRMACAO")',
              'varColModo = "ITEM"', ITEM_DIS),
    mp_button("btnGcCancelar", "Cancelar nova sobra", SVG_X, '"Cancelar"', "TCor.PrimaryD60", "TCor.PrimaryD60",
              "Cor.BackgroundStandard", "Cor.PrimaryD60", CANCELAR, 'varColModo = "SOBRA_NOVA"'),
    mp_button("btnGcDuplicar", "Duplicar como nova sobra", SVG_COPY, '"Duplicar"', "TCor.PrimaryD30", "TCor.PrimaryD30",
              "Cor.BackgroundStandard", "Cor.Border", DUPLICAR[1:],
              'varColModo <> "SOBRA_NOVA" && !IsBlank(varColItem.ID)',
              'If(gblSEselecionada.Status = "Finalizada", DisplayMode.Disabled, DisplayMode.Edit)'),
    mp_button("btnGcFotos", "Fotos do item", SVG_FOTO, '"Fotos"', "TCor.NeutralL30", "TCor.NeutralL30",
              "Cor.BackgroundStandard", "Cor.Border",
              'Set(varColFotoModo, "ITEM"); Set(varColFotoRecibo, ""); Set(varColFotoExcluir, Blank()); Reset(attColFotoEdiGc); Set(varColFotoAberto, true)',
              "!IsBlank(varColItem.ID)", width="120"),
    mp_button("btnGcSalvar", "Salvar item no SharePoint", SVG_SAVE, '"Salvar"', "TCor.SuccessD30", "TCor.SuccessD30",
              'ColorValue("#ECF6EC")', 'ColorValue("#C6E5C5")', SALVAR[1:], display=SALVAR_DISPLAY[1:]),
])

scroll = gc("cGcScroll", {
    "DropShadow": "DropShadow.None", "Fill": "Cor.BackgroundScreen", "Height": "Parent.Height - 56",
    "LayoutAlignItems": "LayoutAlignItems.Stretch", "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "12",
    "LayoutMinHeight": "0", "LayoutMinWidth": "0", "PaddingTop": "12", "Width": "Parent.Width",
}, [ficha, vazio, acoes])

titulo = C("lblGcTitulo", "ModernText@1.0.0", {
    "AlignInContainer": "AlignInContainer.Stretch", "Color": "Cor.TextInverted", "FillPortions": "1",
    "FontWeight": "FontWeight.Semibold", "Height": "40", "Size": "16", "Wrap": "false",
    "Text": 'If(varColModo = "SOBRA_NOVA", "Nova sobra · " & Coalesce(gblSEselecionada.NomeSE, ""), '
            'Coalesce(varColItem.CodAsset, "") & " · " & Coalesce(varColItem.DescricaoBem, varColItem.DescricaoTUC, "Item"))',
})

# --- emitir topo com a seta copiada ---
master_lines = emit(gc("cGcMaster", {
    "DropShadow": "DropShadow.None", "Fill": "Cor.BackgroundScreen", "Height": "Max(App.Height, App.MinScreenHeight)",
    "LayoutAlignItems": "LayoutAlignItems.Stretch", "LayoutDirection": "LayoutDirection.Vertical", "Width": "App.Width",
}, [gc("cGcTopo", {
    "DropShadow": "DropShadow.None", "Fill": "Cor.PrimaryD30", "FillPortions": "0", "Height": "56",
    "LayoutAlignItems": "LayoutAlignItems.Center", "LayoutDirection": "LayoutDirection.Horizontal", "LayoutGap": "12",
    "LayoutJustifyContent": "LayoutJustifyContent.SpaceBetween", "LayoutMinHeight": "0", "LayoutMinWidth": "0",
    "PaddingLeft": "16", "PaddingRight": "16", "Width": "Parent.Width",
}, [C("__BACK__", "x", {}), titulo]), scroll]), "      ")

# troca placeholder da seta pelo bloco copiado (reindentado)
bi = next(i for i, l in enumerate(master_lines) if l.strip() == "- __BACK__:")
bpad = len(master_lines[bi]) - len(master_lines[bi].lstrip())
bj = bi + 1
while bj < len(master_lines) and (len(master_lines[bj]) - len(master_lines[bj].lstrip()) > bpad or not master_lines[bj].strip()):
    bj += 1
spad = len(back_blk[0]) - len(back_blk[0].lstrip())
back = [(" " * bpad + l[spad:]) if l.strip() else l for l in back_blk]
back[0] = back[0].replace("Image6_arrow_back_3", "imgGcVoltar")
master_lines[bi:bj] = back

# --- overlays de foto copiados (renomeados) ---
ov = block(r"^      - cColFotoMaskEdi:$", r"^      - cColDesmembrar:$")
names = [re.match(r"^\s+- ([A-Za-z0-9_]+):$", l).group(1) for l in ov if re.match(r"^\s+- ([A-Za-z0-9_]+):$", l)]
ov_txt = "\n".join(ov)
for n in sorted(set(names), key=len, reverse=True):
    ov_txt = re.sub(r"\b%s\b" % re.escape(n), n + "Gc", ov_txt)

children = "\n".join(master_lines) + "\n" + ov_txt

screen = ["Screens:", "  Tela_EditarItemGasColeta:", "    Properties:",
          "      Fill: =Coalesce(Cor.BackgroundScreen, ColorValue(\"#EBEAEA\"))",
          "      LoadingSpinnerColor: =Cor.Primary", "      OnVisible: |-"]
screen += ["        " + l if l else "" for l in ON_VISIBLE.splitlines()]
screen += ["    Children:"]
(OUT / "Tela_EditarItemGasColeta.pa.yaml").write_text("\n".join(screen) + "\n" + children + "\n", encoding="utf-8")

# controles soltos (indent 0) para colar numa tela em branco
ctrl = "\n".join(l[6:] if l.startswith("      ") else l for l in children.splitlines())
(OUT / "controles.yaml").write_text(ctrl + "\n", encoding="utf-8")
(OUT / "OnVisible.en-US.txt").write_text(ON_VISIBLE + "\n", encoding="utf-8")
(OUT / "Duplicar.en-US.txt").write_text(DUPLICAR + "\n", encoding="utf-8")

# =====================================================================
# Tela_InventarioColeta: botao "Local" no cabecalho + popup Local gas
# (edita o local atual direto no SharePoint: Patch(Subestacoes))
# =====================================================================
SVG_PIN = ("\"<path d='M256,48c-79.5,0-144,61.39-144,137,0,87,96,224.87,131.25,272.49a15.77,15.77,0,0,0,25.5,0C304,409.89,"
           "400,272.07,400,185,400,109.39,335.5,48,256,48Z' style='fill:none;stroke:#000;stroke-linecap:round;"
           "stroke-linejoin:round;stroke-width:32px'/><circle cx='256' cy='192' r='48' style='fill:none;stroke:#000;"
           "stroke-linecap:round;stroke-linejoin:round;stroke-width:32px'/></svg>\"")

ABRIR_LOCAL = """=Set(varPopGcX, Coalesce(gblSEselecionada.CoordX, ""));
Set(varPopGcY, Coalesce(gblSEselecionada.CoordY, ""));
Reset(inpPopGcNome);
Reset(cmbPopGcMun);
Reset(cmbPopGcSeg);
Reset(cmbPopGcTramo);
Reset(inpPopGcX);
Reset(inpPopGcY);
Set(varColLocalGasOn, true)"""

btn_local = mp_button("btnColLocalGas", "Dados do local (gás)", SVG_PIN, '"Local"', "TCor.TextInverted",
                      "TCor.TextInverted", "Cor.Transparent", "Cor.TextInverted", ABRIR_LOCAL[1:],
                      'gblInventarioSelecionado.Setor = "Gás"', width="130")
btn_local.props.update({"HoverBorderColor": "Cor.PrimaryL60", "HoverFill": "Cor.PrimaryD30",
                        "FocusedBorderThickness": "0", "PaddingBottom": "7", "PaddingTop": "7"})

SALVAR_LOCAL = """=If(
    IsBlank(Trim(inpPopGcNome.Text)),
    Notify("Informe a OSI.", NotificationType.Error),
    IsBlank(Coalesce(cmbPopGcMun.Selected.Nome, gblSEselecionada.Municipio)),
    Notify("Informe o Município.", NotificationType.Error),
    IsBlank(Coalesce(cmbPopGcSeg.Selected.Valor, gblSEselecionada.Segmento)),
    Notify("Informe o Segmento.", NotificationType.Error),
    IsBlank(Coalesce(cmbPopGcTramo.Selected.Valor, gblSEselecionada.Tramo)),
    Notify("Informe o Tramo.", NotificationType.Error),
    With(
        {
            rec: {
                NomeSE: Upper(Trim(inpPopGcNome.Text)),
                Municipio: Upper(Trim(Coalesce(cmbPopGcMun.Selected.Nome, gblSEselecionada.Municipio, ""))),
                Segmento: Upper(Trim(Coalesce(cmbPopGcSeg.Selected.Valor, gblSEselecionada.Segmento, ""))),
                Tramo: Upper(Trim(Coalesce(cmbPopGcTramo.Selected.Valor, gblSEselecionada.Tramo, ""))),
                CoordX: Trim(Coalesce(inpPopGcX.Text, "")),
                CoordY: Trim(Coalesce(inpPopGcY.Text, ""))
            }
        },
        Patch(Subestacoes, LookUp(Subestacoes, ID = gblSEselecionada.ID), rec);
        If(
            IsEmpty(Errors(Subestacoes)),
            Patch(colSubestacoes, LookUp(colSubestacoes, ID = gblSEselecionada.ID), rec);
            Set(gblSEselecionada, Patch(gblSEselecionada, rec));
            Set(varColLocalGasOn, false);
            Notify("Local salvo no SharePoint.", NotificationType.Success),
            Notify(
                "Não foi possível salvar o local: " & Coalesce(First(Errors(Subestacoes)).Message, "erro desconhecido"),
                NotificationType.Error
            )
        )
    )
)"""

COLETAR = """=If(
    IsBlank(Location.Latitude) || (Location.Latitude = 0 && Location.Longitude = 0),
    Notify("Não foi possível obter a localização deste computador. Digite X e Y.", NotificationType.Warning),
    Set(varPopGcX, Text(Location.Longitude, "[$-en-US]0.000000"));
    Set(varPopGcY, Text(Location.Latitude, "[$-en-US]0.000000"));
    Reset(inpPopGcX);
    Reset(inpPopGcY);
    Notify("Coordenada coletada.", NotificationType.Success)
)"""

pop_card = gc("cPopColLocalGas", {
    "DropShadow": "DropShadow.Bold", "Fill": "Cor.BackgroundStandard", "Height": "560",
    "LayoutAlignItems": "LayoutAlignItems.Stretch", "LayoutDirection": "LayoutDirection.Vertical", "LayoutGap": "14",
    "PaddingBottom": "24", "PaddingLeft": "28", "PaddingRight": "28", "PaddingTop": "20", "RadiusBottomLeft": "16",
    "RadiusBottomRight": "16", "RadiusTopLeft": "16", "RadiusTopRight": "16", "Width": "Min(Parent.Width - 48, 720)",
    "X": "(Parent.Width - Self.Width) / 2", "Y": "(Parent.Height - Self.Height) / 2",
}, [
    row("cPopGcTopo", 40, [
        label("lblPopGcTitulo", '"Local"', {"Color": "Cor.PrimaryD30", "FontWeight": "FontWeight.Bold", "Height": "40",
                                           "Size": "24", "FillPortions": "1", "AlignInContainer": "AlignInContainer.Center"}),
        pill("btnPopGcFechar", "Fechar", "false", "Set(varColLocalGasOn, false)"),
    ]),
    row("cPopGcL1", 64, [
        field("cPopGcFCod", 1, [label("lblPopGcCodRot", '"Cód C.I."'),
                                tinput("inpPopGcCod", "Código do local", 'Coalesce(gblSEselecionada.CodSE, "")',
                                       {"DisplayMode": "DisplayMode.View"})]),
        field("cPopGcFNome", 2, [label("lblPopGcNomeRot", '"OSI"'),
                                 tinput("inpPopGcNome", "OSI", 'Coalesce(gblSEselecionada.NomeSE, "")')]),
    ], gap=8),
    row("cPopGcL2", 64, [
        field("cPopGcFMun", 1, [label("lblPopGcMunRot", '"Município"'),
                                combo("cmbPopGcMun", "Município", "colGasMunicipio", "ThisItem.Resumo",
                                      'Filter(colGasMunicipio, Nome = Coalesce(gblSEselecionada.Municipio, ""))', "false")]),
    ], gap=8),
    row("cPopGcL3", 64, [
        field("cPopGcFSeg", 1, [label("lblPopGcSegRot", '"Segmento"'),
                                combo("cmbPopGcSeg", "Segmento", "colGasSegmento", "ThisItem.Valor",
                                      'Filter(colGasSegmento, Valor = Coalesce(gblSEselecionada.Segmento, ""))', "false")]),
        field("cPopGcFTramo", 1, [label("lblPopGcTramoRot", '"Tipo de tramo"'),
                                  combo("cmbPopGcTramo", "Tipo de tramo", "colGasTramo", "ThisItem.Valor",
                                        'Filter(colGasTramo, Valor = Coalesce(gblSEselecionada.Tramo, ""))', "false")]),
    ], gap=8),
    row("cPopGcL4", 64, [
        field("cPopGcFX", 1, [label("lblPopGcXRot", '"Coordenada X (longitude)"'),
                              tinput("inpPopGcX", "Coordenada X", "varPopGcX")]),
        field("cPopGcFY", 1, [label("lblPopGcYRot", '"Coordenada Y (latitude)"'),
                              tinput("inpPopGcY", "Coordenada Y", "varPopGcY")]),
    ], gap=8),
    row("cPopGcL5", 44, [
        mp_button("btnPopGcColetar", "Coletar coordenada", SVG_PIN, '"Coletar coordenada"', "TCor.PrimaryD30",
                  "TCor.PrimaryD30", "Cor.BackgroundStandard", "Cor.Border", COLETAR[1:]),
    ], gap=8),
    label("lblPopGcEspaco", '""', {"FillPortions": "1", "Height": "4"}),
    row("cPopGcAcoes", 44, [
        mp_button("btnPopGcCancelar", "Cancelar", SVG_X, '"Cancelar"', "TCor.PrimaryD60", "TCor.PrimaryD60",
                  "Cor.BackgroundStandard", "Cor.PrimaryD60", "Set(varColLocalGasOn, false)"),
        mp_button("btnPopGcSalvar", "Salvar local no SharePoint", SVG_SAVE, '"Salvar local"', "TCor.SuccessD30",
                  "TCor.SuccessD30", 'ColorValue("#ECF6EC")', 'ColorValue("#C6E5C5")', SALVAR_LOCAL[1:],
                  display='If(gblSEselecionada.Status = "Finalizada", DisplayMode.Disabled, DisplayMode.Edit)'),
    ], gap=15),
])
for ch in pop_card.children:
    if ch.control.startswith("GroupContainer"):
        ch.props["Width"] = "Parent.Width - 56"
mask = C("cMaskColLocalGas", "GroupContainer@1.5.0", {
    "DropShadow": "DropShadow.None", "Fill": "RGBA(0, 0, 0, 0.5)", "Height": "Parent.Height",
    "Visible": 'Coalesce(varColLocalGasOn, false) && gblInventarioSelecionado.Setor = "Gás"', "Width": "Parent.Width",
}, [pop_card], variant="ManualLayout")

(OUT / "coleta-btnLocal.yaml").write_text("\n".join(emit(btn_local, "")) + "\n", encoding="utf-8")
(OUT / "coleta-popLocal.yaml").write_text("\n".join(emit(mask, "")) + "\n", encoding="utf-8")
print("ok", len(children.splitlines()), "linhas; overlay renomeou", len(set(names)), "controles")
