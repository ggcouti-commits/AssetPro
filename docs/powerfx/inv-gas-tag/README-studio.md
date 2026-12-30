# TAG automática — App Inventariantes (gás) · passo a passo no Studio

Tela: `Tela_EditarItemGasColeta`. Regra: **TAG = Família-CodSE(5 dígitos)-Posição** (ex.: `PI-03225-201`, `PCV-00036-202A`).

| Arquivo | Onde vai |
|---|---|
| [AppInventariantes-OnStart.txt](../AppInventariantes-OnStart.txt) | `colGasDescResumida` ganhou 10 descrições + novo `colGasFamiliaTag` (logo depois). Colar no App.OnStart. |
| [formulas-ptBR.txt](formulas-ptBR.txt) | OnVisible da tela, `cmbGcDesc.OnChange`, `btnGcDuplicar.OnSelect`, `btnGcSalvar.OnSelect` |
| [cGcFTag.yaml](cGcFTag.yaml) | substitui o `cGcFTag` (campo TAG + botão **Posição**) dentro de `cGcRowE` |
| [cGcTagPosOut.yaml](cGcTagPosOut.yaml) | popup de posição, no nível da tela (como `cGcDesmembrarOut`) |

## Ordem
1. **App.OnStart**: trocar o bloco `colGasDescResumida` pelo novo e colar `colGasFamiliaTag` logo depois. Rodar o OnStart.
2. **OnVisible / cmbGcDesc / Duplicar / Salvar**: seguir `formulas-ptBR.txt` (cada trecho diz depois de qual linha colar ou o que trocar).
3. **Campo TAG**: apagar o `cGcFTag` atual e colar `cGcFTag.yaml` dentro de `cGcRowE`. Arrastar para a **primeira** posição (antes de `cGcFPat`). As fórmulas que usam `inpGcTag` voltam a funcionar porque o nome é o mesmo.
4. **Popup**: selecionar a tela e colar `cGcTagPosOut.yaml`. Deixar acima de tudo (Trazer para frente).
5. Salvar e testar (lista abaixo) antes de publicar.

## Como se comporta
- Item com TAG na base → mantém a TAG.
- Sem TAG e descrição com família → campo abre com `PI-03225-`.
- Descrição sem família (ABRIGO, CLP, TRANSMISSOR DE PRESSÃO…) → TAG vazia, sem botão Posição.
- Trocar a descrição troca o prefixo, só se a TAG ainda não tem posição.
- Popup: mostra as posições já usadas na SE para aquela família, sugere a próxima (maior + 1, ou 201), deixa digitar.
  - Tramo SIMPLES: sem letra; tocar na sugestão já aplica.
  - Tramo DUPLO: letra A/B obrigatória. TRIPLO: A/B/C.
  - TAG repetida na SE → aviso vermelho e Aplicar bloqueado.
- Salvar com só o prefixo (`PI-03225-`) grava TAG vazia. TAG repetida digitada à mão só gera aviso.

## Testes
- [ ] MANÔMETRO sem TAG, SE 3225 → `PI-03225-`
- [ ] Tramo SIMPLES: Posição → sugestão 201 → `PI-03225-201`
- [ ] Tramo DUPLO: letras A/B, Aplicar só com letra → `PI-03225-201A`; TRIPLO mostra C
- [ ] ERPM → `ERPM-03225-`; PROTEÇÃO CATÓDICA → `PTE-03225-`; VÁLVULA REGULADORA C/ SHUT-OFF → `PCV/XV-03225-`
- [ ] Item com TAG na base mantém a TAG
- [ ] Salvar só com prefixo → `Tag` vazia na lista `Inventario`
- [ ] Posição já usada por outro item → aviso e Aplicar bloqueado

## Depois
Mobile: aplicado em 28/12/2026 (versão 345, publicada), ver [mobile-gas-tag](../mobile-gas-tag/README-studio.md).
Descrição `ESTAÇÃO DE REDUÇÃO DE PRESSÃO` (sem código de TAG) incluída em 28/12/2026 no `colGasDescResumida`: versão 120, publicada em 28/12/2026. O Desktop fica como está: o módulo de inventário vai sair de lá e o inventário fica só no app Inventariantes (decisão de 28/12/2026).
