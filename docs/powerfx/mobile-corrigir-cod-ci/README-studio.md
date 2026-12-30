# Corrigir Cód. C.I.: App Mobile · passo a passo no Studio

Ao **Baixar dados**, o tablet troca o código antigo pelo novo na lista de locais, nos itens e na **fila offline** (itens e fotos ainda não enviados).
**Estado: aplicado e salvo no Asset Pro Mobile em 27.12.2026, sem erros de fórmula. Testado no Studio em 27.12 (projeto fictício, já apagado). Versão 343 publicada em 28.12 às 08:45.** Testado num tablet em 28.12 (login INV02): 2 itens e 2 fotos coletados em `PROV-001` e ainda não enviados; código corrigido para `98`; **Baixar dados** e envio. Itens, fotos e pasta do OneDrive chegaram com `98`, sem nada em `PROV-001`. **Sobra não enviada: passou em 28.12** (`PROV-002` para `317` com a sobra só no tablet; chegou como `SOBRA-317-GGC-0001`, TAG `PI-00317-201`, foto e pasta com o código novo). Os dados do `INV-TESTE-CCI` (11 registros e a pasta do OneDrive) foram para a lixeira em 28.12, depois do teste. Fórmulas em PT-BR.

## Como funciona

O fluxo guarda os códigos que o local já teve em `Subestacoes.CodSEAntigos`, no formato `|PROV-001|955|`. O tablet lê essa coluna a cada download.

| No tablet | Como muda |
|---|---|
| `colSubestacoes`, `colAlocacoes`, `colCampanhas` | já são baixadas de novo; não precisam de ajuste |
| `colCampoOffline` / `cache_CampoOffline` | `CodSE`, `CodAsset` das sobras e `Tag` (bloco 1) |
| `colFotosCampo` / `cache_FotosCampo` | `CodSE` e `CodAsset` das sobras (bloco 1) |
| `colSEsFinalizadas` / `cache_SEsFinalizadas` | `CodSE` (bloco 1) |
| `colTabelaFinal`, `colInventarioBase` | base da meia-noite convertida antes de juntar com os itens de hoje (bloco 2) |
| Gastos | não usam código de local |

A tag sai sempre com o código em 5 dígitos: `PI-03117-201` → `PI-00955-201`; `FQIT-3117-201` → `FQIT-00955-201`; `FE-3117` → `FE-00955`. Tag sem o código do local não muda.

## Antes

1. Coluna `CodSEAntigos` em `Subestacoes` (texto, opcional): criada em 27.12.
2. Studio → **Dados** → `Subestacoes` → ⋯ → **Atualizar**.
3. Trechos conferidos com o app em 27.12.2026, antes de aplicar. Se for refazer e uma âncora não existir, parar e conferir.

Os blocos 0, 1 e 2 entram em **dois** botões, iguais: o **Baixar dados** da `Tela_Home` (`btnBaixarDados`) e o da `Tela_Login` (`btnBaixarDadosLogin`).

## 0. Baixar dados → `OnSelect`: ler de novo as listas

Sem isto, um segundo **Baixar dados** com o app aberto reaproveita a consulta da memória e traz o código antigo (visto no teste de 27.12).
Colar **logo depois** da primeira linha, `Set(varCarregando; true);;`:

```powerfx
// —— Correção de Cód. C.I.: lê de novo as listas, sem reaproveitar a memória ——
Refresh(Subestacoes);;
Refresh(Alocacoes);;
Refresh(BasesJSON);;
Refresh(Inventario);;
// locais finalizados neste aparelho e ainda não enviados: o download não pode desfazer
ClearCollect(
    colCciFin;
    ForAll(
        Filter(
            colSubestacoes As loc;
            loc.Status = "Finalizada"
            && Coalesce(loc.ID; 0) > 0
            && (
                CountRows(Filter(colCampoOffline As it; !it.Sincronizada && it.CodInventario = loc.CodInventario && it.CodSE = loc.CodSE)) > 0
                || CountRows(Filter(colFotosCampo As ft; !ft.Sincronizada && ft.CodInventario = loc.CodInventario && ft.CodSE = loc.CodSE)) > 0
            )
        ) As f;
        {cciId: f.ID}
    )
);;
```

## 1. Baixar dados → `OnSelect`: fila offline

Procurar a linha abaixo e colar o bloco **logo antes** dela:

```
IfError(SaveData(colSubestacoes; "cache_Subestacoes"); Blank());;
```

Bloco:

```powerfx
// —— Correção de Cód. C.I.: mantém "Finalizada" no que ainda não foi enviado ——
ForAll(
    colCciFin As f;
    UpdateIf(colSubestacoes; ID = f.cciId; {Status: "Finalizada"})
);;
// —— Correção de Cód. C.I.: troca o código antigo na fila offline ——
ClearCollect(colCciTroca; {cciInv: ""; cciAntigo: ""; cciNovo: ""; cciTagAntigo: ""; cciTagNovo: ""});;
Clear(colCciTroca);;
ForAll(
    Filter(Subestacoes; StartsWith(CodSEAntigos; "|")) As loc;
    Collect(
        colCciTroca;
        ForAll(
            Filter(Split(loc.CodSEAntigos; "|"); !IsBlank(Trim(Value))) As parte;
            {
                cciInv: Text(loc.CodInventario);
                cciAntigo: Trim(parte.Value);
                cciNovo: Text(loc.CodSE);
                cciTagAntigo: If(IsMatch(Trim(parte.Value); "\d{1,5}"); Right("00000" & Trim(parte.Value); 5); Upper(Trim(parte.Value)));
                cciTagNovo: If(IsMatch(Text(loc.CodSE); "\d{1,5}"); Right("00000" & Text(loc.CodSE); 5); Upper(Text(loc.CodSE)))
            }
        )
    )
);;
// código que hoje pertence a algum local não é trocado
ClearCollect(
    colCciEmUso;
    ForAll(colSubestacoes As loc; {cciUso: loc.CodInventario & "|" & loc.CodSE})
);;
RemoveIf(colCciTroca; (cciInv & "|" & cciAntigo) in colCciEmUso.cciUso);;
// conta antes de trocar: só regrava no aparelho a fila que mudou
ClearCollect(
    colCciMudou;
    {
        cciItens: Sum(colCciTroca As t; CountRows(Filter(colCampoOffline; CodInventario = t.cciInv && CodSE = t.cciAntigo)));
        cciFotos: Sum(colCciTroca As t; CountRows(Filter(colFotosCampo; CodInventario = t.cciInv && CodSE = t.cciAntigo)));
        cciSEs: Sum(colCciTroca As t; CountRows(Filter(colSEsFinalizadas; CodInventario = t.cciInv && CodSE = t.cciAntigo)))
    }
);;
ForAll(
    colCciTroca As t;
    UpdateIf(
        colCampoOffline;
        CodInventario = t.cciInv && CodSE = t.cciAntigo;
        {
            CodSE: t.cciNovo;
            CodAsset: If(IsBlank(CodAsset); CodAsset; Substitute(CodAsset; "SOBRA-" & t.cciAntigo & "-"; "SOBRA-" & t.cciNovo & "-"));
            Tag: With(
                {cciT: Trim(Coalesce(Tag; "")) & "-"};
                With(
                    {
                        cciR: If(
                            ("-" & t.cciTagAntigo & "-") exactin cciT;
                            Substitute(cciT; "-" & t.cciTagAntigo & "-"; "-" & t.cciTagNovo & "-");
                            Substitute(cciT; "-" & t.cciAntigo & "-"; "-" & t.cciTagNovo & "-")
                        )
                    };
                    Left(cciR; Len(cciR) - 1)
                )
            )
        }
    );;
    UpdateIf(
        colFotosCampo;
        CodInventario = t.cciInv && CodSE = t.cciAntigo;
        {
            CodSE: t.cciNovo;
            CodAsset: If(IsBlank(CodAsset); CodAsset; Substitute(CodAsset; "SOBRA-" & t.cciAntigo & "-"; "SOBRA-" & t.cciNovo & "-"))
        }
    );;
    UpdateIf(
        colSEsFinalizadas;
        CodInventario = t.cciInv && CodSE = t.cciAntigo;
        {CodSE: t.cciNovo}
    )
);;
If(
    Coalesce(First(colCciMudou).cciItens; 0) > 0;
    IfError(SaveData(colCampoOffline; "cache_CampoOffline"); Notify("Não foi possível salvar a troca de código dos itens neste aparelho."; NotificationType.Error);; Blank())
);;
If(
    Coalesce(First(colCciMudou).cciFotos; 0) > 0;
    IfError(SaveData(colFotosCampo; "cache_FotosCampo"); Notify("Não foi possível salvar a troca de código das fotos neste aparelho."; NotificationType.Error);; Blank())
);;
If(
    Coalesce(First(colCciMudou).cciSEs; 0) > 0;
    IfError(SaveData(colSEsFinalizadas; "cache_SEsFinalizadas"); Blank())
);;
```

Se o app fechar no meio, o próximo **Baixar dados** refaz só o que faltou.

## 2. Baixar dados → `OnSelect`: base da meia-noite

Mais abaixo, na mesma fórmula, procurar o `With(` que começa com `TabelaHoje: Filter(Inventario; Modificado >= Today())`. Colar **logo antes** desse `With(`:

```powerfx
// —— Correção de Cód. C.I.: a base da meia-noite pode trazer o código antigo ——
ForAll(
    colCciTroca As t;
    UpdateIf(
        colTabelaFinal;
        CodInventario = t.cciInv && CodSE = t.cciAntigo;
        {
            CodSE: t.cciNovo;
            CodAsset: If(IsBlank(CodAsset); CodAsset; Substitute(CodAsset; "SOBRA-" & t.cciAntigo & "-"; "SOBRA-" & t.cciNovo & "-"));
            Tag: With(
                {cciT: Trim(Coalesce(Tag; "")) & "-"};
                With(
                    {
                        cciR: If(
                            ("-" & t.cciTagAntigo & "-") exactin cciT;
                            Substitute(cciT; "-" & t.cciTagAntigo & "-"; "-" & t.cciTagNovo & "-");
                            Substitute(cciT; "-" & t.cciAntigo & "-"; "-" & t.cciTagNovo & "-")
                        )
                    };
                    Left(cciR; Len(cciR) - 1)
                )
            )
        }
    )
);;
```

A posição importa: convertida antes, a sobra casa com a versão de hoje e não aparece duas vezes. Por isso **não é mais preciso esperar a próxima base**.

## 3. `btnEnviarVisita` (Tela_Home) → `OnSelect`

Antes do segundo `If(` (o que vem depois do aviso "Sem conexão"), colar:

```
Refresh(Subestacoes);;
```


Impede enviar com o código antigo quando o tablet ainda não baixou a correção. Sem isso, sobras voltariam ao SharePoint com o código errado.

Procurar:

```
Notify("Não há alterações pendentes para enviar."; NotificationType.Warning);
```

Colar **logo depois**:

```powerfx
        CountRows(
            Filter(
                colSubestacoes As loc;
                loc.CodInventario = gblInventarioSelecionado.CodInventario
                && loc.Status = "Finalizada"
                && Coalesce(loc.ID; 0) > 0
                && (
                    CountRows(Filter(colCampoOffline As it; !it.Sincronizada && it.CodInventario = loc.CodInventario && it.CodSE = loc.CodSE)) > 0
                    || CountRows(Filter(colFotosCampo As ft; !ft.Sincronizada && ft.CodInventario = loc.CodInventario && ft.CodSE = loc.CodSE)) > 0
                )
                && With(
                    {srv: LookUp(Subestacoes; ID = loc.ID)};
                    !IsBlank(srv.ID) && (Text(srv.CodSE) <> loc.CodSE || !IsBlank(srv.CorrecaoCI))
                )
            )
        ) > 0;
        Notify("O código de um local foi corrigido ou está em correção. Toque em Baixar dados e envie de novo. Se o aviso continuar, aguarde a correção terminar."; NotificationType.Warning);
```

## Testes (projeto de teste, nunca no INV-009)

Preparar um tablet com item confirmado, sobra com TAG e fotos, **sem enviar**. Corrigir o código no Desktop.

- [x] Studio: **Enviar visita** antes de baixar → aviso, nada é enviado
- [x] Studio: **Baixar dados** → local, itens, sobra, TAG e fotos aparecem no código novo
- [x] Studio: tag com zeros (`PI-03117-201`), sem zeros (`FQIT-3117-201`) e no fim (`FE-3117`) → as três com o código novo em 5 dígitos
- [ ] Fechar e abrir o app **sem internet** → continua no código novo
- [x] Studio: **Enviar visita** depois de baixar, com o local ainda "Finalizada" → grava no código novo; nenhuma linha com o antigo no SharePoint
- [x] Studio: baixar no mesmo dia da correção → sobra aparece uma vez só
- [ ] Baixar no dia seguinte → itens continuam no local
- [ ] Corrigir o mesmo local duas vezes → tablet que perdeu a primeira vai direto ao código final

## Limites

- **Reusar um código antigo.** Se o código antigo for dado a **outro** local, a troca para de valer para ele. Antes de reusar, todos os tablets do local devem ter baixado os dados.
- **Tablet sem internet** continua mostrando o código antigo até o próximo **Baixar dados**.
