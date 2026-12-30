# Fluxo `flxImportarCampanhaGas` — passo a passo

> Importa a **Base Modelo Gás Canalizado**.  
> Casca = mesma do `flxImportarCampanha` elétrico.  
> Script: **`scrLerBaseGas`** (`docs/bases/script-ler-base-gas.ts`).  
> Site: o mesmo do elétrico (`AssetPro493` / AssetPro).  
> Regra: **não reimporta** se o projeto já tem instalação (`JaImportou`).  
> App: Desktop chama este fluxo quando `Campanhas.Setor = "Gás"`.
>
> **Status 23.11.2026:** fluxo **montado e ligado** no Automate (`13c339cd-fcfb-7fed-9683-553e6005e7d3`).  
> Stub vazio antigo apagado. Cópia auxiliar `flxImportarCampanhaGas_build` pode existir desligada — pode apagar no Automate.

---

## Decisões fechadas (23.11.2026)

| Tema | Decisão |
|------|---------|
| Reimport | Bloqueia se já existe SE/local no `CodInventario` |
| NomeSE | OSI; se vazio, DESCRIÇÃO DO EMPREENDIMENTO |
| CodSE | Cód C.I. |
| NÚMERO DE PATRIMÔNIO | `Inventario.IdUC` (não `Imobilizado`) |
| TAG | `Inventario.Tag` |
| CoordX/Y | **SE/local** → `Subestacoes`; **Rede** (`REDE-` / `EhRede`) → `Inventario` |
| Disparo | `Setor = "Gás"` → este fluxo; senão elétrico |
| Município | `scrLerBaseGas` casa com `colGasMunicipio` sem acento (`JEQUIE`→`JEQUIÉ`, `DIAS D'AVILA`→`DIAS DÁVILA`). Fora do catálogo: grava Upper da base. Catálogo + ITAGIBA (`34`). |

---

## A. Office Script (uma vez)

1. Abre o Excel Online do site AssetPro (mesmo lugar do `scrLerBaseEletrica`).
2. **Automatizar** → **Novo script**.
3. Nome: `scrLerBaseGas`.
4. Apaga o código padrão. Cola o conteúdo de `docs/bases/script-ler-base-gas.ts`.
5. **Salvar script**.

Quando atualizar o script (ex.: normalização de município 25.11.2026): abre **`scrLerBaseGas`** → apaga tudo → cola de novo `docs/bases/script-ler-base-gas.ts` → **Salvar**. O fluxo já aponta pro mesmo `scriptId`.

Teste manual (opcional): sobe a planilha `26-11-23-jpp - Base Modelo Gas Canalizado.xlsx` numa biblioteca, roda o script — deve criar abas `_ImportSEs` / `_ImportItens`; em `_ImportSEs.Municipio` deve sair o nome do catálogo (`JEQUIÉ`, não `JEQUIE`).

---

## B. Fluxo — caminho rápido (recomendado)

O `flxImportarCampanhaGas` que você criou está quase vazio. Mais seguro:

### B1. Copiar a elétrica

1. Automate → `flxImportarCampanha` (elétrico).
2. **⋯ → Salvar como** → nome temporário `flxImportarCampanhaGas_tmp` (ou exporta/importa).
3. No fluxo **vazio** `flxImportarCampanhaGas`: apaga a ação `Obter_itens` solta.
4. Ou: apaga o fluxo vazio e **renomeia** a cópia para `flxImportarCampanhaGas` (se o Studio Desktop ainda não tiver a referência).

### B2. Trocas obrigatórias (em cima da cópia)

#### 1. `Executar_script`

- Script: **`scrLerBaseGas`** (não `scrLerBaseEletrica`).

#### 2. Mensagens de erro do script

Onde falar de “CÓDIGO ODI” / “SE”, troca para **Cód C.I.** / **local** (só texto).

#### 3. `Criar_SE` (lista `Subestacoes`)

**Apaga** do card (não preencher):

- TI · LocalInstalacao · ArranjoFisico · ClasseTensao

**Preenche** (além de Title / CodSE / NomeSE / CodInventario / UF / Status = Pendente):

| Campo | Valor (fx) |
|-------|------------|
| Municipio | `items('Aplicar_SEs')?['Municipio']` |
| Segmento | `items('Aplicar_SEs')?['Segmento']` |
| Tramo | `items('Aplicar_SEs')?['Tramo']` |
| CoordX | só se **não** for rede — ver B3 |
| CoordY | só se **não** for rede — ver B3 |
| EhRede | `if(startsWith(items('Aplicar_SEs')?['CodSE'], 'REDE'), 'Sim', null)` — se a coluna existir; senão deixa em branco |

#### 4. `Criar_Item` / `Criar_item` (lista `Inventario`)

**Apaga** do card: TI · LocalInstalacao · ArranjoFisico · A1…A6 · CM · Bay · CodOperacao · Projeto · Imobilizado (não usar).

**Preenche** (fx; números vazios = `null` como na elétrica):

| Campo | Expressão |
|-------|-----------|
| Title | `if(empty(string(items('Aplicar_Itens')?['CodAsset'])), items('Aplicar_Itens')?['DescricaoBem'], items('Aplicar_Itens')?['CodAsset'])` |
| CodInventario | `outputs('CodLimpo')` |
| CodSE | `items('Aplicar_Itens')?['CodSE']` |
| NomeSE | `items('Aplicar_Itens')?['NomeSE']` |
| CodAsset | `items('Aplicar_Itens')?['CodAsset']` |
| IdItem **N** | `if(empty(string(items('Aplicar_Itens')?['IdItem'])), null, items('Aplicar_Itens')?['IdItem'])` |
| IdUC | `items('Aplicar_Itens')?['IdUC']` ← patrimônio |
| CodTUC | `items('Aplicar_Itens')?['CodTUC']` |
| DescricaoTUC | `items('Aplicar_Itens')?['DescricaoTUC']` |
| DescricaoBem | `items('Aplicar_Itens')?['DescricaoBem']` |
| DescricaoComplementar | `items('Aplicar_Itens')?['DescricaoComplementar']` |
| Diametro | `items('Aplicar_Itens')?['Diametro']` |
| ClassePressao | `items('Aplicar_Itens')?['ClassePressao']` |
| Quantidade **N** | `if(empty(string(items('Aplicar_Itens')?['Quantidade'])), null, items('Aplicar_Itens')?['Quantidade'])` |
| Unidade | `items('Aplicar_Itens')?['Unidade']` |
| Elegivel | `items('Aplicar_Itens')?['Elegivel']` |
| Reserva | `items('Aplicar_Itens')?['Reserva']` |
| Fabricante | `items('Aplicar_Itens')?['Fabricante']` |
| Modelo | `items('Aplicar_Itens')?['Modelo']` |
| NumSerie | `items('Aplicar_Itens')?['NumSerie']` |
| Ano **N** | `if(empty(string(items('Aplicar_Itens')?['Ano'])), null, items('Aplicar_Itens')?['Ano'])` |
| Tag | `items('Aplicar_Itens')?['Tag']` |
| CoordX / CoordY | só se **for rede** — ver B3 |
| Observacoes | `items('Aplicar_Itens')?['Observacoes']` |
| Status | `Pendente` |

#### 5. Gatilho

Mantém Power Apps (V2) com as mesmas entradas da elétrica que o Desktop já manda (`arquivo` / `CodInventario` / `NomeProjeto` se existir).

#### 6. Publicar

**Publicar** o fluxo. Studio Desktop → Power Automate → **Atualizar** / adicionar `flxImportarCampanhaGas`.

---

## B3. CoordX / CoordY (SE vs Rede)

**Rede** = `startsWith(CodSE, 'REDE')` (ou `EhRede = Sim` se preferir).

### Em `Criar_SE`

CoordX (fx) — exemplo:

```
if(startsWith(items('Aplicar_SEs')?['CodSE'], 'REDE'), null, items('Aplicar_SEs')?['CoordX'])
```

Idem CoordY.

### Em `Criar_Item`

```
if(startsWith(items('Aplicar_Itens')?['CodSE'], 'REDE'), items('Aplicar_Itens')?['CoordX'], null)
```

Idem CoordY.

(SE/local: coord fica na `Subestacoes`. Rede: coord fica no item.)

Se a coluna Coord no SP for **Texto**, `null` pode ser `''` — confere o tipo igual o elétrico.

---

## C. Desktop — Importar projeto

**Montado 23.11.2026** — `Tela_Exportar` → `btnImportarProjeto` → `OnSelect`: `If(varSetorNovo = "Gás"; flxImportarCampanhaGas.Run(...); flxImportarCampanha.Run(...))`.

Referência da fórmula:

```powerfx
If(
    Coalesce(varSetorNovo; varNovaCampanha.Setor; "") = "Gás";
    flxImportarCampanhaGas.Run(
        {
            contentBytes: First(attPlanilha.Attachments).Value;
            name: First(attPlanilha.Attachments).Name
        };
        varCodNovo;
        varNomeProjeto
    );
    flxImportarCampanha.Run(
        {
            contentBytes: First(attPlanilha.Attachments).Value;
            name: First(attPlanilha.Attachments).Name
        };
        varCodNovo;
        varNomeProjeto
    )
)
```

(Ajusta nomes de vars/`NomeProjeto` ao que o botão já usa hoje — o elétrico manda 3 args: file, CodInventario, NomeProjeto.)

Antes: Dados → adicionar fluxo **`flxImportarCampanhaGas`**.

---

## D. Teste

1. Cria projeto Desktop com **Setor = Gás**.
2. Importa `26-11-23-jpp - Base Modelo Gas Canalizado.xlsx`.
3. Esperado: 1 local (00742 / ACRINOR ou OSI), ~24 itens; Tag e IdUC (patrimônio) preenchidos onde a base tem.
4. Roda de novo no **mesmo** projeto → erro de já tem instalação.
5. Mobile: abre item → Número de patrimônio = IdUC.

---

## Tabelas do script

### `tblImportSEs`

`CodSE · NomeSE · Municipio · Segmento · Tramo · CoordX · CoordY · QtdItens`

### `tblImportItens`

`CodSE · NomeSE · CodAsset · IdItem · IdUC · CodTUC · DescricaoTUC · DescricaoBem · DescricaoComplementar · Diametro · ClassePressao · Quantidade · Unidade · Elegivel · Reserva · Fabricante · Modelo · NumSerie · Ano · Tag · CoordX · CoordY · Observacoes`
