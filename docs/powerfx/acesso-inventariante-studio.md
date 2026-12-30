# Acesso ao app Inventariantes por login (toggle no Desktop)

Coluna SharePoint: lista `Inventariantes` → `AppInventariante` (Texto, uma linha).
Aplicado no Studio em 17.12.2026 nos dois apps.
Locale PT-BR: `;` nos argumentos, `;;` nas instruções.

| Valor | Resultado no app Inventariantes |
|---|---|
| `Sim` | entra |
| `Nao` | login e senha certos, mas abre o pop-up e não entra |
| vazio | entra (usuários antigos não ficam travados ao publicar) |

Vale só para o perfil INVENTARIANTE. ESCRITORIO entra sempre, sem toggle, qualquer que seja o valor da coluna.

`Ativo` continua como está: desliga o slot por completo. `AppInventariante` só afeta o app Inventariantes, não o Mobile.

---

## Parte 1. App Desktop → Tela_Usuários

### 1. Dados → Inventariantes → Atualizar

### 2. Criar o toggle

Copia `tglUsrAtivo`, cola dentro de `cUsrForm`, renomeia para `tglUsrAcesso` e arrasta para logo abaixo de `tglUsrAtivo`.

### 3. tglUsrAcesso → Default

Apaga o que está lá. Cola:

```
If(
    varUsrNovo;
    false;
    !(varUsrSel.AppInventariante in ["Nao"; "Não"])
)
```

### 4. tglUsrAcesso → OnChange

Apaga o que está lá. Cola:

```
false
```

Obrigatório: a cópia traz o `Set(varUsrAtivo; ...)` e mexeria no Ativo.

### 5. tglUsrAcesso → TrueText

Apaga o que está lá. Cola:

```
"Acesso ao Inventariantes liberado"
```

### 6. tglUsrAcesso → FalseText

Apaga o que está lá. Cola:

```
"Sem acesso ao Inventariantes"
```

### 7. tglUsrAcesso → Width

Apaga o que está lá. Cola:

```
380
```

### 7b. tglUsrAcesso → Visible

Apaga o que está lá. Cola:

```
varUsrPerfil <> "ESCRITORIO"
```

### 8. btnUsrSalvar → OnSelect

Acha esta linha dentro do `Patch`:

```
Ativo: If(varUsrAtivo; "Sim"; "Nao");
```

Troca por:

```
Ativo: If(varUsrAtivo; "Sim"; "Nao");
AppInventariante: If(varUsrPerfil = "ESCRITORIO" || tglUsrAcesso.Value; "Sim"; "Nao");
```

### 9 a 12. Reset do toggle

Sem isso, um toggle mexido e não salvo pode passar para o próximo usuário selecionado.
Em cada lugar abaixo, acha `Reset(tglUsrAtivo)` e troca por:

```
Reset(tglUsrAcesso);;
Reset(tglUsrAtivo)
```

Mantém o que vier depois do parêntese (`;;`, `;` ou nada).

- **9.** `Image6_add_sharp` (Novo slot) → OnSelect: aparece **2 vezes**, troca as duas
- **10.** `Icon5` (dentro de `galUsuarios`) → OnSelect: 1 vez
- **11.** `Image6_close_sharp_5` (X do formulário) → OnSelect: 1 vez
- **12.** `btnUsrExcluirConfirmar` → OnSelect: 1 vez

### 12b. cUsrForm → LayoutOverflowY

```
LayoutOverflow.Scroll
```

### 12c. Container67 (linha dos botões) → LayoutMinHeight

```
50
```

Sem 12b e 12c, o toggle a mais empurra o botão Confirmar para fora em janelas baixas.

Salva e publica o Desktop.

---

## Parte 2. App Inventariantes

### 13. Dados → Inventariantes → Atualizar

### 14. Tela_Home → btnEntrar → OnSelect (primeira linha)

Acha:

```
Set(varLoginErro; Blank());;
```

Troca por:

```
Set(varLoginErro; Blank());;
Refresh(Inventariantes);;
```

### 15. Tela_Home → btnEntrar → OnSelect (bloqueio)

Na mesma fórmula, acha:

```
Set(varLoginErro; "Login ou senha inválidos.");
```

Troca por:

```
Set(varLoginErro; "Login ou senha inválidos.");
u.Perfil <> "ESCRITORIO" && (u.AppInventariante in ["Nao"; "Não"]);
Set(varSemAcesso; true);;
Reset(inpSenha);
```

O `With(` que vinha logo depois continua igual. Fórmula completa: `AppInventariantes-btnEntrar.txt`.

### 16. Tela_Home → pop-up

Copia todo o conteúdo de `inv-sem-acesso-popup.yaml`. Na árvore, botão direito em `Tela_Home` → Colar. `cSemAcesso` precisa ficar direto na tela (fora do `cAll`) e na frente de tudo: botão direito → Reordenar → Trazer para a frente.

### 17. Tela_Inventarios → OnVisible

Bloqueia quem já estava dentro quando o acesso foi desligado. A verificação acontece quando a pessoa volta para esta tela. `Navigate` não é permitido no `OnVisible`, por isso ele só abre o pop-up:

```
Refresh(Inventariantes);;
With(
    {u: LookUp(Inventariantes; Login = gblUsuario.Login)};
    If(
        u.Perfil <> "ESCRITORIO" && (u.AppInventariante in ["Nao"; "Não"]);
        Set(varSemAcesso; true)
    )
)
```

### 18. Tela_Inventarios → pop-up

Cola o conteúdo de `inv-sem-acesso-popup-inventarios.yaml` na `Tela_Inventarios`, na frente de tudo. O botão Entendi faz o logout e volta para a `Tela_Home`.

Salva e publica o Inventariantes.

---

## Teste

1. Desktop: desliga o toggle de um usuário de teste → Salvar. Na lista, `AppInventariante` = `Nao`.
2. Inventariantes: entra com ele → abre o pop-up e continua no login.
3. Mesmo login com senha errada → "Login ou senha inválidos.", sem pop-up.
4. Desktop: liga o toggle → Salvar → o login entra.
5. Com ele dentro do app, desliga no Desktop. Ao voltar para a lista de inventários, o pop-up cobre a tela; Entendi leva ao login.
6. Desktop: mexe no toggle sem salvar e clica em outro usuário → o toggle mostra o valor do outro.
7. Desktop: abre um usuário ESCRITORIO → o toggle não aparece. No Inventariantes, ele entra normalmente.
