# Corrigir Cód. C.I.: App Desktop · passo a passo no Studio

Tela: `Tela_Subestações`. Mockup aprovado: `docs/mockups/corrigir-cod-ci/mockup.png`.
**Estado em 28.12.2026: no ar está a versão 379, publicada às 09:49 com autorização do usuário (a 378 tinha ido ao ar às 07:56 sem estar previsto). A 379 acrescenta as mensagens dentro da janela (`varCciMsg`). Correção, recusa, falha e Tentar de novo testados pelo botão no Studio, num projeto fictício já apagado. Passo 8 aplicado também no Asset Pro Inventariantes: versão 118, publicada às 09:49; compilou sem erro novo, falta ver funcionando num dia de correção.**

| Arquivo | Onde vai |
|---|---|
| [cCciBtnAbrir.yaml](cCciBtnAbrir.yaml) | botão **Corrigir**, dentro do popup Editar local |
| [cCorrigirCodCIOut.yaml](cCorrigirCodCIOut.yaml) | popup completo (formulário, andamento, falha, corrigido), no nível da tela |

Os `.yaml` são colados com **Colar código** e ficam em formato en-US; o Studio converte sozinho. As fórmulas deste guia já estão em PT-BR.

## Antes

1. O fluxo `flxCorrigirCodCI` tem que existir e estar salvo, com as colunas e o índice da parte A: [flxCorrigirCodCI.md](../../automate/flxCorrigirCodCI.md).
2. Fazer uma cópia do app (**Salvar como**) ou anotar a versão atual.
3. Os nomes de controle abaixo vêm da cópia do app de 26.11.2026. Se algum não existir mais, parar e conferir antes de colar.

## Passos

### 1. Fontes de dados
Painel **Dados** → `Subestacoes` → ⋯ → **Atualizar**. Repetir em `Fotos`.

### 2. Fluxo
Painel **Power Automate** → **Adicionar fluxo** → `flxCorrigirCodCI`.

### 3. Popup
Na árvore, clicar com o botão direito em `Tela_Subestações` → **Colar** → **Colar código**, com o conteúdo de `cCorrigirCodCIOut.yaml`.
Depois, botão direito em `cCorrigirCodCIOut` → **Reordenar** → **Trazer para frente**. O toast da tela precisa continuar acima dele.

### 4. Botão Corrigir
Na árvore: `cMaskNovoLocalGas` → `cCardNovoLocalGas` → `cLocalGasLinha1`. Botão direito em `cLocalGasLinha1` → **Colar código**, com `cCciBtnAbrir.yaml`.
Arrastar `cCciBtnAbrir` para a **segunda** posição, logo depois de `cFldCodLocalGas`.

### 5. `lblNovoLocalGasMsg` → `Text`
Procurar só este trecho:

```
"O código não muda. Salva altera nome, município, segmento, tramo, coordenadas e inventariante."
```

Trocar por:

```
"Para trocar o código, use Corrigir. Salvar altera nome, município, segmento, tramo, coordenadas e inventariante."
```

### 5b. `txtNomeLocalGas` e `drpMunLocalGas`
Sem isto, os dois campos ficam cortados à direita quando o botão Corrigir aparece.
`AlignInContainer` → `AlignInContainer.Start` e `Width` → `Parent.Width-Self.X*2`.

### 6. Botão Editar do card do local → `OnSelect`
É o `Image` dentro da galeria de locais, ao lado de `btnExcluirSECard`. A fórmula começa com `Set(varSEEditando; ThisItem);;`.

**6a.** Logo **depois** de `Clear(colNovaSEFila);;`, colar:

```powerfx
Set(varCciLocal; LookUp(Subestacoes; ID = varSEEditando.ID));;
```

**6b.** Logo **depois** do `If(` seguinte, **antes** de `gblInventarioSelecionado.Setor = "Gás";`, colar:

```powerfx
    gblInventarioSelecionado.Setor = "Gás" && !IsBlank(varCciLocal.CorrecaoCI);
    Set(varCciEnviando; false);;
    Set(varCciNovo; varCciLocal.CorrecaoCI);;
    Set(varCciMsg; "");;
    Set(varCciErro; Coalesce(varCciLocal.CorrecaoErro; ""));;
    Set(varCciEtapa; If(IsBlank(varCciLocal.CorrecaoErro); "ANDAMENTO"; "FALHA"));;
    Set(varCciOn; true);
```

O resto da fórmula não muda. Com isso, abrir um local com correção pendente mostra o andamento ou a falha, e ninguém edita o local no meio da troca.

### 7. `Tela_Subestações` → `OnVisible`
No **começo** da fórmula, colar:

```powerfx
Set(varCciOn; false);;
Set(varCciEtapa; "FORM");;
```

### 8. `App` → `OnStart` (Desktop e Inventariantes)
Os dois apps também leem a base da meia-noite. Sem este bloco, as sobras aparecem duas vezes no dia da correção, até a próxima base.
Procurar o `With(` que começa com `TabelaHoje: Filter(Inventario; Modificado >= Today())` e colar **logo antes**:

```powerfx
// —— Correção de Cód. C.I.: a base da meia-noite pode trazer o código antigo ——
ForAll(
    Filter(Subestacoes; StartsWith(CodSEAntigos; "|")) As loc;
    ForAll(
        Filter(Split(loc.CodSEAntigos; "|"); !IsBlank(Trim(Value))) As parte;
        If(
            IsBlank(LookUp(Subestacoes; CodSE = parte.Value && CodInventario = loc.CodInventario));
            UpdateIf(
                colTabelaFinal;
                CodInventario = loc.CodInventario && CodSE = parte.Value;
                {
                    CodSE: loc.CodSE;
                    CodAsset: If(IsBlank(CodAsset); CodAsset; Substitute(CodAsset; "SOBRA-" & parte.Value & "-"; "SOBRA-" & loc.CodSE & "-"))
                }
            )
        )
    )
);;
```

No Inventariantes, atualizar antes a fonte `Subestacoes`.

### 9. Conferir e testar
O Verificador de aplicativo não pode mostrar erro novo. Seguir a lista de testes da parte C do fluxo **antes de publicar**.

- [x] Studio: editar local de gás mostra **Corrigir**; criar local não mostra
- [x] Studio: código vazio, igual, `REDE...` ou repetido → botão bloqueado
- [x] Repetido só pelo zero (`3225` × `03225`) → botão bloqueado
- [x] Studio: sem marcar a confirmação → botão bloqueado
- [x] Correção completa pelo botão, `PROV-001` → `3118`: itens, sobras, TAGs, fotos, alocação e pastas (OneDrive e site)
- [x] **Atualizar** durante a correção → "Conferido às hh:mm:ss: ainda em andamento", dentro da janela (379; na 378 o aviso sai no canto e não dá para ver)
- [x] Recusa do fluxo → motivo em vermelho dentro do formulário (379)
- [x] Fechar e abrir **Editar** de novo → volta para o andamento
- [x] Falha → mostra etapa e motivo, também ao reabrir **Editar**; **Tentar de novo** retoma (`3118` → `98`, pasta repetida de propósito)
- [x] Depois de terminar → o card do local mostra o código novo
- [ ] Passo 8: no dia da correção, sobras aparecem uma vez só no Desktop e no Inventariantes

## Diferenças em relação ao mockup

- **Confirmação:** é um botão com ☐/☑, porque o Desktop não usa caixa de seleção em nenhuma tela.
- **Quantidades:** um `+` (ex.: `500+`) indica que o app chegou ao limite de leitura. O fluxo corrige todos, não só os contados.

## Atenção

- Publicar **antes** os ajustes do Mobile: [passo a passo](../mobile-corrigir-cod-ci/README-studio.md).
- Digitar o código **como está nos outros locais**. Hoje nenhum local da lista começa com zero: usar `3225`, não `03225`.
- Não excluir o local enquanto a correção estiver em andamento.
