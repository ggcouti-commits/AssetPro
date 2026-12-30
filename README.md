# AssetPro / Infralytics

**Inventário físico de redes de energia e gás: o tablet coleta em campo, mesmo sem sinal, e o escritório acompanha e exporta.**

Distribuidoras precisam provar que os equipamentos da base contábil existem de verdade. Na energia elétrica, isso alimenta a revisão tarifária da ANEEL (MCPSE). O AssetPro leva a base para o campo, compara item por item com o que está instalado e devolve uma planilha pronta para conferência, com fotos.

Projetei e desenvolvi os aplicativos, o modelo de dados e as automações.

## Em números

| | |
|---|---|
| Itens de inventário na base | mais de 8.700 |
| Subestações, redes e locais de gás | 225 |
| Fotos registradas | mais de 8.400 |
| Maior planilha exportada | 7.516 itens, preenchida em 36 segundos |

<sub>Dados de dezembro de 2026.</sub>

## No campo

| Baixar e enviar | Conferir o item | Registrar sobra | Desmembrar |
|:---:|:---:|:---:|:---:|
| <img src="docs/entrega/telas/readme/campo-home.png" width="200" alt="Tela inicial do tablet, com os botões Baixar dados e Enviar visita"> | <img src="docs/entrega/telas/readme/campo-ficha.png" width="200" alt="Ficha do item, comparando a base contábil com o que foi encontrado"> | <img src="docs/entrega/telas/readme/campo-sobra.png" width="200" alt="Lista de sobras físicas, itens que não estavam na base"> | <img src="docs/entrega/telas/readme/campo-desmembrar.png" width="200" alt="Tela que divide um item da base em vários registros"> |
| O dia de trabalho cabe em duas sincronizações | A tela mostra o que confere e o que diverge da base | Equipamento que existe e não estava na base | Uma linha da base vira vários registros, e a soma tem que fechar |

## No escritório

Importa a base, distribui os locais entre os inventariantes, acompanha o avanço e gera a planilha.

![Acompanhamento das subestações de um projeto, com status e avanço](docs/entrega/telas/readme/escritorio-subestacoes.png)

![Consulta de um item, com classificação e atributos técnicos](docs/entrega/telas/readme/escritorio-item.png)

<sub>Telas reais dos aplicativos. Nomes de projetos e locais, códigos e coordenadas foram substituídos.</sub>

## Como funciona

```mermaid
flowchart LR
    A[Base em Excel] -->|Power Automate| B[(SharePoint)]
    B -->|Baixar dados| C[App de campo<br/>offline]
    C -->|Enviar visita| B
    B <--> D[App de escritório]
    B -->|Power Automate +<br/>Office Scripts| E[Planilha final]
```

- **Aplicativos:** Power Apps (Canvas), em Power Fx
- **Dados e arquivos:** SharePoint Online
- **Automações:** Power Automate, com Office Scripts em TypeScript
- **Apoio:** scripts em PowerShell e Python

## Problemas que valeram o esforço

**Trabalhar sem sinal.** Em campo, o sinal costuma falhar. O app grava tudo no aparelho e só usa a rede para baixar os dados e enviar a visita. → [Especificação do modo offline](docs/powerfx/mobile-offline-total.txt)

**Exportar inventários grandes.** Com 7.516 itens, o Excel recusava a gravação e o fluxo falhava com erro 502. A causa mais provável era o limite de 5 MB por envio. Passei a gravar em blocos de 250 linhas, e a mesma exportação terminou em 36 segundos, sem item faltando. → [Script](docs/automate/PreencherExportacao.ts)

**Corrigir um código que está em todo lugar.** Trocar o código de um local afeta quatro listas e as pastas de fotos. O fluxo valida o código novo, atualiza tudo e registra a falha se parar no meio. → [Especificação do fluxo](docs/automate/flxCorrigirCodCI.md)

**Seguir as regras do setor.** Cada tipo de equipamento tem seus próprios atributos (tensão, potência, corrente). As regras ficam em tabelas, e o formulário muda conforme o equipamento.

## Próximos passos

- Login com a conta Microsoft (Entra ID) no lugar do cadastro próprio
- Impedir que o reenvio de uma visita crie itens repetidos
- Migrar para Expo, TypeScript e Supabase

## Estrutura do repositório

```
docs/automate/     fluxos do Power Automate e Office Scripts
docs/powerfx/      fórmulas e telas dos aplicativos
docs/screens/      protótipos de tela
docs/mcpse/        regras do setor elétrico
docs/bases/        mapeamento das bases importadas
rules/             convenções do projeto
scripts/           apoio em PowerShell e Python
```

Os aplicativos rodam no Microsoft 365 da empresa. Este repositório reúne as especificações, as fórmulas e os scripts.
