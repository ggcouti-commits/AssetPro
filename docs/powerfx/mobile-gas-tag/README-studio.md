# TAG automática no Mobile (gás)

**Status (28/12/2026): aplicado no Asset Pro Mobile, versão 345, salva às 14:00 e publicada às 14:50.** Compilou com 0 erros e os mesmos 5 avisos de delegação de antes, em `btnEnviarVisitaExec`.

Mesma regra do Inventariantes ([inv-gas-tag](../inv-gas-tag/README-studio.md)): **TAG = Família-Cód. do local (mínimo 5 dígitos)-Posição**, com letra só em tramo DUPLO (A/B) e TRIPLO (A/B/C). FQIT nunca leva letra.

## O que mudou

| Onde | Mudança |
|---|---|
| `App.OnStart` | `colGasDescResumida` com 99 descrições (16 novas) e novo `colGasFamiliaTag` (37 famílias). Fórmulas em [AppMobile-OnStart-offline.txt](../AppMobile-OnStart-offline.txt) |
| `Tela_EditarItemGas` | OnVisible, `cmbEdiGasDesc.OnChange`, `btnEdiGasSalvar.OnSelect`, botão `btnEdiGasTagPos` ("Posição") e popup `cEdiGasTagPosOut` |
| `Tela_ItensVisita` | Texto do popup Duplicar: a TAG entra só com o início |

Fórmulas das telas, antes e depois (sintaxe do código-fonte, com vírgula): [mudancas-telas.diff](mudancas-telas.diff).

## Comportamento

- `ESTAÇÃO DE REDUÇÃO DE PRESSÃO` não tem código: TAG vazia e sem botão Posição.
- TAG que já existe é mantida, mesmo trocando a descrição.
- Só o início (`PI-00317-`) grava TAG vazia.
- Posições usadas: junta `colCampoOffline` e `colInventarioBase` do mesmo local, sem precisar de rede. Item ainda não enviado vale mais que a base.
- TAG repetida: bloqueada no popup; digitada à mão só gera aviso.

## Testes

Prévia do Studio, com dados fictícios em memória; nada foi gravado no SharePoint.

- [x] Tramo simples, local 317: `PI-00317-`, posições usadas, sugestão e bloqueio de repetida
- [x] Tramo duplo: letra obrigatória; duplicata abre com o início
- [x] Tramo triplo: mostra A/B/C; TAG existente mantida
- [x] COMPUTADOR DE VAZÃO em tramo duplo: `FQIT-03225-`, sem letra
- [x] ESTAÇÃO DE REDUÇÃO DE PRESSÃO: TAG vazia
- [x] Só o início: grava vazia; repetida à mão: avisa e grava
- [ ] Tablet real, sem internet
- [ ] Botão Duplicar de ponta a ponta (na prévia foi simulado pela mesma marca que ele usa)
- [ ] Envio da visita com a TAG nova chegando na lista `Inventario`

## Depois

`ESTAÇÃO DE REDUÇÃO DE PRESSÃO` já está no Inventariantes (versão 120, publicada). O Desktop fica como está: o módulo de inventário vai sair de lá e o inventário fica só no app Inventariantes (decisão de 28/12/2026).
