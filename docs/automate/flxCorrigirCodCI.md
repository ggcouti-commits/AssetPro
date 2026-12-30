# `flxCorrigirCodCI`: troca o Cód. C.I. de um local de gás

> Mockup aprovado em 27.12.2026: `docs/mockups/corrigir-cod-ci/mockup.png`
> Site: `https://assetexpertsdados.sharepoint.com/sites/AssetPro493`
> App: Desktop → Editar local → **Corrigir**. Fórmulas: `docs/powerfx/desk-corrigir-cod-ci/`
> **Estado: montado e ativado na solução Infralytics, testado em 27.12 num projeto fictício (já apagado).** Ligado ao botão **Corrigir** do Desktop e testado por ele em 28.12. Resultados e o que ficou sem teste: parte C.
> A parte B serve para conferir ou remontar. O fluxo mora na **Infralytics**; não criar outra solução.

Ordem: espera a cópia de fotos → `Inventario` → `Fotos` → `Alocacoes` → pastas → `Subestacoes` por último.
Tentar de novo é seguro: cada busca usa o código **antigo**, então só acha o que faltou.

Renomeia cada ação **exatamente** como está em negrito. Os nomes entram nas expressões.

---

## A. Antes: SharePoint (uma vez)

### A1. Lista `Subestacoes`: três colunas

Adicionar coluna → **Linha de texto única**, sem obrigatoriedade, sem valor padrão:

| Nome (sem acento, sem espaço) | Para quê |
|---|---|
| `CorrecaoCI` | código novo enquanto a correção não termina. Vazio = nenhuma correção |
| `CorrecaoErro` | `etapa\|motivo` se falhou. Vazio = sem falha |
| `CodSEAntigos` | códigos que o local já teve, ex. `\|PROV-001\|955\|`. Os tablets usam para trocar o código na fila offline |

27.12: as três colunas estão criadas e conferidas.

### A2. Lista `Fotos`: índices em `CodSE` e `CodInventario` (feito em 27.12)

Os dois índices estão ativos. Testado: o maior local (1.622 fotos) responde. O filtro tem que começar por `CodSE`; começando por `CodInventario`, o INV-009 ainda é recusado (mais de 5.000 fotos).

---

## B. Criar o fluxo

make.powerautomate.com, conta `inventariante` → **Criar** → **Fluxo da nuvem instantâneo** → nome `flxCorrigirCodCI` → gatilho **Quando o Power Apps chama um fluxo (V2)** → Criar.

**Padrão HTTP.** Toda ação "HTTP" abaixo é **SharePoint → Enviar uma solicitação HTTP ao SharePoint**. Quando o passo diz *cabeçalhos padrão*:

| Chave | Valor |
|---|---|
| `Accept` | `application/json;odata=nometadata` |
| `Content-Type` | `application/json;odata=nometadata` |

*Cabeçalhos de gravação* = os dois acima, mais `IF-MATCH` = `*`.

"**fx**" = apagar o que está na caixa, abrir a aba **Expressão** e colar.

### 1. Gatilho: `Quando_o_Power_Apps`

**+ Adicionar uma entrada** → Texto → `IdLocal`
**+ Adicionar uma entrada** → Texto → `CodNovo`

Nessa ordem: a primeira vira `text`, a segunda `text_1`.

### 2. Compor: `IdLimpo`

Entradas, **fx**:

```
trim(coalesce(triggerBody()?['text'], '0'))
```

### 3. Compor: `Novo`

Entradas, **fx**:

```
toUpper(trim(coalesce(triggerBody()?['text_1'], '')))
```

### 4. HTTP: `Obter_Local`

- Endereço do Site: AssetPro493
- Método: `GET`
- Uri, **fx**:

```
concat('_api/web/lists/getbytitle(''Subestacoes'')/items(', outputs('IdLimpo'), ')?$select=ID,Title,CodSE,CodInventario,CorrecaoCI,CorrecaoErro,CodSEAntigos,Modified')
```

- Cabeçalhos: só `Accept`

### 5. Compor: `Antigo`

```
trim(coalesce(body('Obter_Local')?['CodSE'], ''))
```

### 6. Compor: `Inv`

```
trim(coalesce(body('Obter_Local')?['CodInventario'], ''))
```

### 6b. Compor: `TagAntigo`

A TAG usa o código com 5 dígitos quando ele é número (`955` → `PI-00955-201`).

```
if(and(isInt(outputs('Antigo')), lessOrEquals(length(outputs('Antigo')), 5)), substring(concat('00000', outputs('Antigo')), length(outputs('Antigo')), 5), toUpper(outputs('Antigo')))
```

### 6c. Compor: `TagNovo`

```
if(and(isInt(outputs('Novo')), lessOrEquals(length(outputs('Novo')), 5)), substring(concat('00000', outputs('Novo')), length(outputs('Novo')), 5), outputs('Novo'))
```

### 7. SharePoint, Obter itens: `Obter_Locais`

- Lista: **Subestacoes**
- Consulta de filtro, **fx**: `concat('CodInventario eq ''', outputs('Inv'), '''')`
- Contagem superior: `5000`
- ⋯ → Configurações → Paginação **ligada**, limite `5000`

### 8. Filtrar matriz: `Repetidos`

- De, **fx**: `body('Obter_Locais')?['value']`
- **Editar no modo avançado**, colar:

```
@and(not(equals(string(item()?['ID']), outputs('IdLimpo'))), or(equals(substring(concat('00000000000000000000', toUpper(trim(coalesce(item()?['CodSE'], '')))), length(trim(coalesce(item()?['CodSE'], ''))), 20), substring(concat('00000000000000000000', outputs('Novo')), length(outputs('Novo')), 20)), equals(toUpper(trim(coalesce(item()?['CorrecaoCI'], ''))), outputs('Novo'))))
```

Completa com zeros à esquerda antes de comparar: `3225` e `03225` contam como o mesmo local.

### 9. Compor: `Recusa`

Entradas, **fx**:

```
if(or(empty(outputs('Novo')), empty(outputs('Antigo'))), 'Informe o código correto.',
if(equals(outputs('Novo'), toUpper(outputs('Antigo'))), 'O código informado é igual ao atual.',
if(or(startsWith(outputs('Novo'), 'REDE'), startsWith(toUpper(outputs('Antigo')), 'REDE')), 'Rede não usa esta correção.',
if(greater(length(body('Repetidos')), 0), 'Já existe um local com este código neste projeto.',
if(and(not(empty(body('Obter_Local')?['CorrecaoCI'])), not(equals(body('Obter_Local')?['CorrecaoCI'], outputs('Novo')))), concat('Este local tem uma correção não terminada para ', body('Obter_Local')?['CorrecaoCI'], '.'),
if(and(not(empty(body('Obter_Local')?['CorrecaoCI'])), empty(body('Obter_Local')?['CorrecaoErro']), greater(ticks(body('Obter_Local')?['Modified']), ticks(addHours(utcNow(), -2)))), 'A correção deste local já está em andamento.',
''))))))
```

### 10. Condição: `Foi_Recusado`

- Caixa da **esquerda**, **fx**: `empty(outputs('Recusa'))`
- **Meio**: é igual a
- Caixa da **direita**, **fx**: `false`

**Se sim:**

- **Responder a um Power App ou fluxo**: `Responder_Recusa`. Saídas do tipo Texto:
  - `ok` = `false`
  - `erro` = **fx** `outputs('Recusa')`
- **Encerrar**: `Parar_Recusa`, Status **Cancelado**

**Se não:** vazio. Os passos 11 em diante ficam **depois** da condição, fora dela.

### 11. HTTP: `Marcar_Inicio`

- Método: `PATCH`
- Uri, **fx**: `concat('_api/web/lists/getbytitle(''Subestacoes'')/items(', outputs('IdLimpo'), ')')`
- Cabeçalhos de gravação
- Corpo, **fx**:

```
string(setProperty(setProperty(json('{}'), 'CorrecaoCI', outputs('Novo')), 'CorrecaoErro', null))
```

### 12. Responder a um Power App: `Responder_OK`

Saídas Texto, com os **mesmos nomes** do passo 10: `ok` = `true` · `erro` = `-`

O app é liberado aqui. O resto continua no servidor.

### 13. Escopo: `Esc_Espera`

**Executar após**, com **duas** ações:

- `Responder_OK`: marcar **com êxito**, **falhou**, **foi ignorado** e **atingiu o tempo limite** (o app pode ter fechado antes da resposta)
- `Marcar_Inicio`: marcar **só com êxito**. Sem isso, uma falha no começo deixaria o fluxo seguir sem o código do local

Dentro, **Fazer até** `Ate_Copia`:

- Caixa da **esquerda**, **fx**: `length(body('Copiando'))` · **meio**: é igual a · **direita**: `0`
- Limites: contagem `40`, tempo limite `PT1H`

Dentro do Fazer até, nesta ordem:

1. **Obter itens** `Fotos_Recentes`. Lista **Fotos**, contagem superior `5000`, paginação ligada `5000`. Consulta de filtro, **fx**:

```
concat('CodSE eq ''', outputs('Antigo'), ''' and CodInventario eq ''', outputs('Inv'), ''' and Created ge ''', addMinutes(utcNow(), -30, 'yyyy-MM-ddTHH:mm:ssZ'), '''')
```

2. **Filtrar matriz** `Copiando`. De, **fx**: `body('Fotos_Recentes')?['value']`. Modo avançado:

```
@not(equals(item()?['CopiadoPasta'], true))
```

3. **Condição** `Ainda_Copiando`: esquerda **fx** `length(body('Copiando'))` · é maior que · `0`. **Se sim:** **Atraso** de `1` Minuto.

Só espera fotos dos últimos 30 minutos. Há fotos antigas que nunca foram copiadas (15 em 27.12); se contassem, a correção desses locais nunca começaria.

### 14. Escopo: `Esc_Inventario`

A lista é lida em faixas de 5.000 IDs, para um local poder ter mais de 5.000 itens. O limite é do SharePoint e não muda com a licença Premium.

1. **HTTP** `Ultimo_Item`. `GET`, cabeçalho de leitura (`Accept`). Uri: `_api/web/lists/getbytitle('Inventario')/items?$select=ID&$orderby=ID%20desc&$top=1`

2. **Aplicar a cada** `Aplicar_Faixas`, simultaneidade desligada. De, **fx**:

```
range(0, add(div(int(coalesce(first(body('Ultimo_Item')?['value'])?['ID'], 0)), 5000), 1))
```

Os passos 3 e 4 ficam **dentro** de `Aplicar_Faixas`.

3. **Obter itens** `Obter_Itens`. Lista **Inventario**, contagem superior `5000`, paginação ligada `5000`. Consulta de filtro, **fx**:

```
concat('ID gt ', mul(items('Aplicar_Faixas'), 5000), ' and ID le ', mul(add(items('Aplicar_Faixas'), 1), 5000), ' and CodSE eq ''', outputs('Antigo'), ''' and CodInventario eq ''', outputs('Inv'), '''')
```

A faixa de `ID` vem **primeiro**.

4. **Aplicar a cada** `Aplicar_Itens`. De, **fx**: `body('Obter_Itens')?['value']`. Configurações: simultaneidade ligada, grau `10`. Dentro, HTTP `Gravar_Item`:

- Método: `PATCH`
- Uri, **fx**: `concat('_api/web/lists/getbytitle(''Inventario'')/items(', string(items('Aplicar_Itens')?['ID']), ')')`
- Cabeçalhos de gravação
- Corpo, **fx**:

```
string(setProperty(setProperty(setProperty(json('{}'), 'CodSE', outputs('Novo')), 'CodAsset', if(empty(items('Aplicar_Itens')?['CodAsset']), null, replace(items('Aplicar_Itens')?['CodAsset'], concat('SOBRA-', outputs('Antigo'), '-'), concat('SOBRA-', outputs('Novo'), '-')))), 'Tag', if(empty(items('Aplicar_Itens')?['Tag']), null, substring(replace(concat(trim(items('Aplicar_Itens')?['Tag']), '-'), concat('-', if(contains(concat(trim(items('Aplicar_Itens')?['Tag']), '-'), concat('-', outputs('TagAntigo'), '-')), outputs('TagAntigo'), outputs('Antigo')), '-'), concat('-', outputs('TagNovo'), '-')), 0, sub(length(replace(concat(trim(items('Aplicar_Itens')?['Tag']), '-'), concat('-', if(contains(concat(trim(items('Aplicar_Itens')?['Tag']), '-'), concat('-', outputs('TagAntigo'), '-')), outputs('TagAntigo'), outputs('Antigo')), '-'), concat('-', outputs('TagNovo'), '-'))), 1)))))
```

`TagAntigo` e `TagNovo` vêm dos passos 6b e 6c. A tag sai sempre com o código em 5 dígitos, mesmo que estivesse sem os zeros:

| Tag | Local 3117 → 955 |
|---|---|
| `PI-03117-201` | `PI-00955-201` |
| `FQIT-3117-201`, `FE-3117` (sem zeros) | `FQIT-00955-201`, `FE-00955` |
| `PSV-317-201`, `TELBRA` (sem o código do local) | não muda |

Não usar **Atualizar item**: ele zera as colunas que não forem preenchidas.

### 15. Escopo: `Esc_Fotos`

Igual ao passo 14, com a lista **Fotos**:

1. **HTTP** `Ultima_Foto`. `GET`. Uri: `_api/web/lists/getbytitle('Fotos')/items?$select=ID&$orderby=ID%20desc&$top=1`
2. **Aplicar a cada** `Aplicar_Faixas_Fotos`, simultaneidade desligada. De: a expressão de `Aplicar_Faixas`, com `Ultima_Foto` no lugar de `Ultimo_Item`. Os passos 3 e 4 ficam dentro.
3. **Obter itens** `Obter_Fotos`. Lista **Fotos**, contagem `5000`, paginação ligada `5000`. Filtro: o de `Obter_Itens`, com `Aplicar_Faixas_Fotos` no lugar de `Aplicar_Faixas`.
4. **Aplicar a cada** `Aplicar_Fotos`. De, **fx**: `body('Obter_Fotos')?['value']`. Grau `10`. Dentro, HTTP `Gravar_Foto`:

- Método: `PATCH`
- Uri, **fx**: `concat('_api/web/lists/getbytitle(''Fotos'')/items(', string(items('Aplicar_Fotos')?['ID']), ')')`
- Cabeçalhos de gravação
- Corpo, **fx**:

```
string(setProperty(setProperty(json('{}'), 'CodSE', outputs('Novo')), 'CodAsset', if(empty(items('Aplicar_Fotos')?['CodAsset']), null, replace(items('Aplicar_Fotos')?['CodAsset'], concat('SOBRA-', outputs('Antigo'), '-'), concat('SOBRA-', outputs('Novo'), '-')))))
```

### 16. Escopo: `Esc_Alocacoes`

1. **Obter itens** `Obter_Alocacoes`. Lista **Alocacoes**, contagem `5000`. Consulta de filtro, **fx** (`CodSE` vem primeiro):

```
concat('CodSE eq ''', outputs('Antigo'), ''' and CodInventario eq ''', outputs('Inv'), '''')
```

2. **Aplicar a cada** `Aplicar_Alocacoes`. De, **fx**: `body('Obter_Alocacoes')?['value']`. Simultaneidade ligada, grau `1`. Dentro, nesta ordem:

   a. **Obter itens** `Obter_Usuario`. Lista **Inventariantes**, contagem `1`. Filtro, **fx**: `concat('Login eq ''', items('Aplicar_Alocacoes')?['Login'], '''')`

   b. **Condição** `Avisar_Tablet`. Esquerda **fx**:

```
and(equals(items('Aplicar_Alocacoes')?['Ativo'], 'Sim'), greater(length(body('Obter_Usuario')?['value']), 0))
```

   é igual a · direita **fx** `true`. **Se sim**, HTTP `Subir_Sessao`, `PATCH`, cabeçalhos de gravação:

   - Uri, **fx**: `concat('_api/web/lists/getbytitle(''Inventariantes'')/items(', string(first(body('Obter_Usuario')?['value'])?['ID']), ')')`
   - Corpo, **fx**: `string(setProperty(json('{}'), 'SessaoVersao', add(coalesce(first(body('Obter_Usuario')?['value'])?['SessaoVersao'], 0), 1)))`

   c. HTTP `Gravar_Alocacao`, depois da condição. `PATCH`, cabeçalhos de gravação:

   - Uri, **fx**: `concat('_api/web/lists/getbytitle(''Alocacoes'')/items(', string(items('Aplicar_Alocacoes')?['ID']), ')')`
   - Corpo, **fx**: `string(setProperty(setProperty(json('{}'), 'CodSE', outputs('Novo')), 'Title', concat(items('Aplicar_Alocacoes')?['Login'], '-', outputs('Novo'))))`

`SessaoVersao` é a regra que o app já segue ao mexer em `Alocacoes`: no próximo **Baixar dados**, o tablet pede novo login.

### 17. Escopo: `Esc_Pastas`

1. **Obter itens** `Obter_Campanha`. Lista **Campanhas** (escolher no dropdown), contagem `1`. Filtro, **fx**: `concat('CodInventario eq ''', outputs('Inv'), '''')`

2. **Compor** `PastaProjeto`: `trim(coalesce(first(body('Obter_Campanha')?['value'])?['PastaProjeto'], ''))`

3. **Compor** `Raizes`. Colar como texto, não em fx:

```json
[
  { "site": "https://assetexpertsdados-my.sharepoint.com/personal/inventariante_assetbrasil_com", "base": "/personal/inventariante_assetbrasil_com/Documents/Projetos/" },
  { "site": "https://assetexpertsdados.sharepoint.com/sites/AssetPro493", "base": "/sites/AssetPro493/Projetos/" }
]
```

A primeira é onde ficam as fotos. A segunda é a biblioteca do site, que também tem pastas por local.

4. **Condição** `Tem_PastaProjeto`: esquerda **fx** `empty(outputs('PastaProjeto'))` · é igual a · direita **fx** `false`. **Se sim:**

**Aplicar a cada** `Aplicar_Raizes`. De, **fx**: `outputs('Raizes')`. Simultaneidade ligada, grau `1`. Dentro:

   a. HTTP `Ver_Projeto`, `GET`, cabeçalho `Accept`
   - Endereço do Site → **Inserir valor personalizado** → **fx** `items('Aplicar_Raizes')?['site']`
   - Uri, **fx**:

```
concat('_api/web/GetFolderByServerRelativePath(decodedurl=''', uriComponent(replace(concat(items('Aplicar_Raizes')?['base'], outputs('PastaProjeto')), '''', '''''')), ''')?$select=Exists')
```

   b. **Condição** `Projeto_Existe`: esquerda **fx** `body('Ver_Projeto')?['Exists']` · é igual a · direita **fx** `true`. **Se sim**, os passos c e d:

   c. HTTP `Listar_Local`, `GET`, mesmo site do passo a, cabeçalho `Accept`. Uri, **fx**:

```
concat('_api/web/GetFolderByServerRelativePath(decodedurl=''', uriComponent(replace(concat(items('Aplicar_Raizes')?['base'], outputs('PastaProjeto')), '''', '''''')), ''')/Folders?$select=Name,ServerRelativeUrl&$top=5000&$filter=startswith(Name,''', uriComponent(outputs('Antigo')), ' - '')')
```

   d. **Aplicar a cada** `Aplicar_Locais`. De, **fx**: `body('Listar_Local')?['value']`. Grau `1`. Sem pasta, a lista vem vazia e nada roda. Dentro:

   - HTTP `Listar_Sobras`, `GET`, mesmo site, cabeçalho `Accept`. Uri, **fx**:

```
concat('_api/web/GetFolderByServerRelativePath(decodedurl=@o)/Folders?@o=''', uriComponent(replace(items('Aplicar_Locais')?['ServerRelativeUrl'], '''', '''''')), '''&$select=Name,ServerRelativeUrl&$top=5000&$filter=startswith(Name,''SOBRA-', uriComponent(outputs('Antigo')), '-'')')
```

   - **Aplicar a cada** `Aplicar_Sobras`. De, **fx**: `body('Listar_Sobras')?['value']`. Grau `5`. Dentro, HTTP `Renomear_Sobra`, `POST`, mesmo site, cabeçalho `Accept`, corpo vazio. Uri, **fx**:

```
concat('_api/web/GetFolderByServerRelativePath(decodedurl=@o)/MoveTo(newUrl=@n)?@o=''', uriComponent(replace(items('Aplicar_Sobras')?['ServerRelativeUrl'], '''', '''''')), '''&@n=''', uriComponent(replace(concat(items('Aplicar_Locais')?['ServerRelativeUrl'], '/', replace(items('Aplicar_Sobras')?['Name'], concat('SOBRA-', outputs('Antigo'), '-'), concat('SOBRA-', outputs('Novo'), '-'))), '''', '''''')), '''')
```

   - HTTP `Renomear_Local`, `POST`, depois do `Aplicar_Sobras` (só **com êxito**), mesmo site, cabeçalho `Accept`, corpo vazio. Uri, **fx**:

```
concat('_api/web/GetFolderByServerRelativePath(decodedurl=@o)/MoveTo(newUrl=@n)?@o=''', uriComponent(replace(items('Aplicar_Locais')?['ServerRelativeUrl'], '''', '''''')), '''&@n=''', uriComponent(replace(concat(items('Aplicar_Raizes')?['base'], outputs('PastaProjeto'), '/', outputs('Novo'), substring(items('Aplicar_Locais')?['Name'], length(outputs('Antigo')))), '''', '''''')), '''')
```

**Para trocar uma expressão no designer novo:** apagar o item `concat(...)` no **x** e adicionar de novo. Em 27.12 o botão **Atualizar** não gravou a troca. Conferir na aba **Exibição de código** antes de salvar.

Os caminhos vão depois do `?` (`@o` e `@n`), não dentro dos parênteses: dentro deles o SharePoint recusa nomes compridos com `maxUrlLength` (aconteceu no teste de 27.12).

Se já existir pasta com o nome novo, o `MoveTo` dá erro e não sobrescreve (testado em 27.12).

### 18. Escopo: `Esc_Local`

HTTP `Trocar_Codigo`, `PATCH`, cabeçalhos de gravação. **Por último:** é por aqui que o app sabe que terminou.

- Uri: a mesma do passo 11
- Corpo, **fx**:

```
string(setProperty(setProperty(setProperty(setProperty(setProperty(json('{}'), 'CodSEAntigos', concat(coalesce(body('Obter_Local')?['CodSEAntigos'], '|'), outputs('Antigo'), '|')), 'CodSE', outputs('Novo')), 'Title', if(equals(body('Obter_Local')?['Title'], outputs('Antigo')), outputs('Novo'), body('Obter_Local')?['Title'])), 'CorrecaoCI', null), 'CorrecaoErro', null))
```

### 19. Compor: `Falha`

**Executar após** `Esc_Local`: **desmarcar** "com êxito"; marcar **falhou**, **foi ignorado** e **atingiu o tempo limite**.

Entradas, **fx**:

```
if(not(equals(actions('Esc_Espera')?['status'], 'Succeeded')), 'Cópia das fotos|Não foi possível conferir as fotos recentes.',
if(not(equals(actions('Esc_Inventario')?['status'], 'Succeeded')), 'Itens do inventário|Parte dos itens não foi gravada.',
if(not(equals(actions('Esc_Fotos')?['status'], 'Succeeded')), 'Fotos|Parte das fotos não foi gravada.',
if(not(equals(actions('Esc_Alocacoes')?['status'], 'Succeeded')), 'Alocações|Parte das alocações não foi gravada.',
if(not(equals(actions('Esc_Pastas')?['status'], 'Succeeded')), 'Pastas de fotos|Confira se já existe uma pasta com o código novo.',
'Código do local|O código não foi gravado no local.')))))
```

### 20. HTTP: `Registrar_Falha`

`PATCH`, Uri do passo 11, cabeçalhos de gravação. Corpo, **fx**:

```
string(setProperty(json('{}'), 'CorrecaoErro', outputs('Falha')))
```

### 21. Encerrar: `Marcar_Run_Com_Falha`

Status **Falhou**. Mensagem, **fx**: `outputs('Falha')`. Assim o histórico não mostra "Êxito" numa correção incompleta.

### 22. Salvar e ligar a conexão

1. **Salvar**. O Verificador de fluxo não pode ter erro.
2. Página de detalhes → **Usuário somente para execução** → **Editar** → SharePoint → **Usar esta conexão (conta `inventariante`)**. As pastas ficam no OneDrive dessa conta; com a conexão de outra pessoa, a etapa de pastas falha.

---

## C. Testes de 27.12

Feitos num projeto **de teste**, nunca no INV-009:

- [x] Local `PROV-001` com itens de base, 2 sobras, 1 TAG, fotos de ambiente, de item e de sobra
- [x] Trocar para um código livre: as 4 listas e as pastas (local e sobras, OneDrive e site) mudam e os arquivos mantêm o ID. A correção completa durou 13 s
- [x] `03225` com o `3225` já em uso, código igual ao atual e `REDE-01` → recusa em 2 s, nada muda
- [x] Foto ainda copiando → espera e continua sozinho
- [x] Pasta com nome maior que os do INV-009 (221 caracteres na URL; o maior real tem 153)
- [x] Criar à mão a pasta `{novo} - {nome}` antes → falha em "Pastas de fotos"; apagar a pasta, **Tentar de novo** → termina
- [x] Local sem pasta e sem foto → termina sem erro
- [x] Tags, 3117 → 317: `PI-03117-201` → `PI-00317-201`, `FQIT-3117-201` → `FQIT-00317-201`, `FE-3117` → `FE-00317`; tag sem o código do local não muda
- [x] Volume, sem nenhum registro errado (itens, tags, sobras, fotos e pastas conferidos um a um):

| Itens | Fotos | Pastas de sobra | Duração |
|---|---|---|---|
| 250 | 420 | 62 | 2 min 15 s |
| 1.250 | 1.450 | 312 | 10 min 17 s |
| 4.400 | 1.622 | 258 | 21 min 28 s (tamanho do 10005, o maior local real) |

- [x] `CodSEAntigos` termina com `|PROV-001|`; na segunda correção, `|PROV-001|10099|`

- [x] Leitura em faixas de ID: 60 itens e 20 fotos, sem erro, cerca de 50 s. Todos os IDs estavam numa faixa só
- [x] Leitura em faixas com mais de 5.000 itens: 5.200 itens em duas faixas (2.871 + 2.329) e 1.600 fotos, sem pastas, zero erros, 52 min 46 s

- [x] 28.12: chamada pelo botão do Desktop (`PROV-001` → `3118` e `3118` → `98`), com recusa, falha em "Pastas de fotos" e **Tentar de novo**

**Sem teste ainda:**

- [ ] Aviso ao tablet do inventariante alocado (`SessaoVersao`): a alocação de teste usava um login fictício
- [ ] As fotos abrindo no app depois da correção

---

## D. Limites

- **Tablets.** Trocam o código no próximo **Baixar dados**, inclusive na fila offline, com os ajustes de `docs/powerfx/mobile-corrigir-cod-ci/README-studio.md`. **Não usar a correção antes de publicar esses ajustes no Mobile.**
- **Foto antiga sem cópia.** Se o `flxPastaFotosVisita` copiar uma foto pendente antiga no mesmo instante, ele pode recriar a pasta com o código velho. Conferir a pasta do projeto no fim.
- **Local grande.** O SharePoint limita as chamadas da conta. No teste de 1.250 itens ele recusou até leituras da mesma conta por quase 2 minutos; o fluxo esperou e continuou sozinho. Corrigir local grande com ninguém em campo, um por vez.
- **Mais de 5.000 itens num local.** O fluxo lê `Inventario` e `Fotos` em faixas de 5.000 IDs (passos 14 e 15), então não há mais corte em 5.000. O maior local hoje tem 4.400.
- **Velocidade.** Com o laço dentro de outro, o Power Automate grava um item por vez, mesmo com grau `10`: cerca de 130 por minuto. A tabela de duração acima é da versão anterior, sem faixas; um local de 4.400 itens e 1.622 fotos passa de 21 para uns 45 minutos. Para voltar a gravar 10 por vez, separar a leitura da gravação.
- **Run interrompido.** Sem resposta por 2 horas, o app passa a oferecer **Tentar de novo**.
- **Planilhas já exportadas** continuam com o código antigo.
