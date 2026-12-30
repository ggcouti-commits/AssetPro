# SharePoint — Rendição de gastos

Fenômeno cria as listas/colunas. App e Automate só depois do ok.

Site: **AssetPro**.

---

## A. Lista existente `Inventariantes` — colunas novas

Tu já criou 3. Confere os **nomes internos** iguais aos abaixo (sem acento no nome interno).

| Nome interno | Tipo | Obrigatório | Uso |
|---|---|---|---|
| `CNPJ` | Texto (uma linha) | Não | Cabeçalho da planilha Sulgipe |
| `Agencia` | Texto (uma linha) | Não | Cabeçalho |
| `Conta` | Texto (uma linha) | Não | Cabeçalho |
| `ChavePIX` | Texto (uma linha) | Não | Cabeçalho / pagamento |

Depois de criar: Studio Desktop → Dados → `Inventariantes` → **⋯ → Atualizar**.

---

## B. Lista nova `Gastos`

Lista customizada. Nome exato: **`Gastos`** (sem acento).

Habilitar **Anexos** = Sim (comprovante = anexo do item; igual espírito da lista `Fotos`).

### Colunas

| Nome interno | Tipo | Obrigatório | Notas |
|---|---|---|---|
| `Title` | Título (já vem) | — | Pode gravar o mesmo valor de `CodGasto` |
| `CodGasto` | Texto | Sim | Ex.: `GASTO-INV006-Inventariante01-001` |
| `CodInventario` | Texto | Sim | Projeto (`Campanhas.CodInventario`) |
| ~~`NomeInventario`~~ | — | — | **Não criar** — LookUp em `Campanhas` / `colCampanhas` |
| `Login` | Texto | Sim | Slot (`Inventariantes.Login`) |
| `UsadoPor` | Texto | Não | Nome fornecedor no momento do lançamento |
| `DataGasto` | Data | Sim | Só data |
| `TipoGasto` | Escolha / Texto | Sim | Opções: `ALIMENTAÇÃO` · `MOBILIDADE` · `HOTELARIA` · `OUTROS GASTOS` |
| `Descricao` | Texto várias linhas | Não | Obs / descrição do gasto |
| `NumRefNF` | Texto (no SP atual) | Não | Sequencial na planilha; app pode preencher no envio ou no export |
| `ValorGasto` | Texto (no SP atual) | Sim | Nome real na lista = **`ValorGasto`** (não `Valor`). App usa `Value`/`Text` |
| `Status` | Escolha / Texto | Sim | `Pendente` · `Aprovado` · `Reprovado` — padrão **Pendente** |
| `AprovadoPor` | Texto | Não | Quem aprovou/reprovou no Desktop |
| `DataAprovacao` | Texto (no SP atual) | Não | Preenchido no aprovar/reprovar (gravar ISO ou `Text(Now())`) |
| `MotivoReprova` | Texto várias linhas | Não | Opcional se reprovar com comentário |

### Conferido no Studio (Desktop · 23.11.2026 · atualizado 26.11)

Lista conectada. Campos: `CodGasto`, `CodInventario`, `Login`, `UsadoPor`, `DataGasto`, `TipoGasto`, `Descricao`, `NumRefNF`, `ValorGasto`, `Status`, `AprovadoPor`, `DataAprovacao`, `MotivoReprova`, Anexos.  
Sem `NomeInventario` (LookUp em Campanhas).

**Comprovante:** lista `Fotos` · `TipoFoto = COMPROVANTE` · `CodAsset = CodGasto` (coleção mobile `colFotosGastos`).  
Coluna **`FotoGasto`** em `Gastos`: **stand-by / excluir** depois do Desktop ler `Fotos` (spec `Tela_RendicaoCapturaFoto.txt`).

### Índices (opcional, lista grande)

- `CodInventario`
- `Login`
- `Status`

### Não criar

- Coluna Image nativa em `Gastos` / `Depositos` (comprovante = lista `Fotos`)

---

## B2. Lista `Depositos` (criada 26.11.2026)

Escritório lança adiantamento por inventariante/projeto. Comprovante em `Fotos` (`TipoFoto = DEPOSITO`, `CodAsset = CodDeposito`).

| Nome interno | Tipo | Notas |
|---|---|---|
| `Title` | Título | = `CodDeposito` |
| `CodDeposito` | Texto | `DEP-{CodInventario}-{Login}-{nnn}` |
| `CodInventario` | Texto | Projeto |
| `Login` | Texto | Inventariante |
| `UsadoPor` | Texto | Nome no lançamento |
| `DataDeposito` | Data | |
| `ValorDeposito` | Texto | Mesmo padrão de `ValorGasto` |
| `Descricao` | Texto várias linhas | Obs / PIX / TED |
| `LancadoPor` | Texto | Quem cadastrou |
| `DataLancamento` | Data | (no SP atual = Data, não Texto) |

---

## B3. Lista `Fechamentos` (criada 26.11.2026)

Uma linha por `CodInventario` + `Login`. Snapshot do saldo + status de acerto (NF / devolução).

| Nome interno | Tipo | Notas |
|---|---|---|
| `Title` | Título | = `CodFechamento` |
| `CodFechamento` | Texto | `FCH-{CodInventario}-{Login}` |
| `CodInventario` | Texto | |
| `Login` | Texto | |
| `UsadoPor` | Texto | |
| `TotalDepositado` | Texto | Snapshot |
| `TotalAprovado` | Texto | Snapshot |
| `Saldo` | Texto | Depositado − Aprovado |
| `TipoSaldo` | Texto | `A_REAVER` · `A_DEVOLVER` · `QUITADO` |
| `Status` | Texto | `Fechado` · `DescontadoNF` · `Devolvido` · `Quitado` |
| `DataFechamento` | Texto | |
| `FechadoPor` | Texto | |
| `NumNF` | Texto | |
| `ValorAjuste` | Texto | Abs(Saldo) |
| `DataAjuste` | Data | |
| `Observacoes` | Texto várias linhas | |

---

## C. Relação com o app

```
Inventariante (Login) + Projeto (CodInventario)
        │
        ├── Gastos          (mobile lança · desktop aprova)
        ├── Depositos       (desktop lança + foto DEPOSITO)
        └── Fechamentos     (desktop fecha saldo · NF / devolução)
```

Saldo ao vivo = Sum(Depositos) − Sum(Gastos Aprovado).  
Fechar saldo grava snapshot em `Fechamentos`.

Mobile: gastos. Desktop Rendição: aprovar + depósitos + fechamento.

---

## D. Conferência rápida

1. `Inventariantes`: `CNPJ`, `Agencia`, `Conta`, `ChavePIX`
2. Listas `Gastos`, `Depositos`, `Fechamentos` + `Fotos`
3. Desktop (e Mobile se precisar): Dados → as três listas + Refresh
