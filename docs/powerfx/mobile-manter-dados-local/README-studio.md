# Mobile: Baixar dados não apaga o que foi alterado no local

**Status (28/12/2026): aplicado no Mobile, versão 344, salva às 09:27 e publicada às 09:37.** Compilou com 0 erros e 5 avisos de delegação em `btnEnviarVisitaExec`. Teste no tablet (INV02) passou às 09:43 pelo Baixar dados da Home; os itens em aberto estão na lista do fim.

## Problema

Coordenada, TI, local de instalação, arranjo, nome, município, segmento e tramo de um local que já existe no servidor ficam só em `colSubestacoes`, no tablet, até o local ser finalizado e enviado. O **Baixar dados** (Home e login) faz `Clear(colSubestacoes)` e recarrega do servidor, onde esses campos ainda estão com o valor antigo. A 341 já fazia isso.

## Regra nova

1. Alterou o local no tablet: o registro ganha a marca `EditadoLocal`.
2. Baixar dados: guarda os campos dos locais marcados, recarrega do servidor e devolve os campos guardados. A ligação é pelo `ID`, que não muda na correção de Cód. C.I.; o `CodSE` vem sempre do servidor.
3. O status "Em campo" ou "Finalizada" também é mantido enquanto houver item, foto ou dado do local por enviar.
4. A marca só sai quando o envio daquele local grava sem erro.

`EditadoLocal` existe só no tablet. Não há coluna nova no SharePoint.

## 1. App → OnStart

No bloco `6. DADOS OPERACIONAIS`, no `ClearCollect(colSubestacoes; …)`, trocar a última linha do registro:

```
PendenteCriacao: false;
EditadoLocal: false
```

## 2. Tela_ItensVisita: marcar quando altera

Nos quatro botões, só entra o campo `EditadoLocal: true` no `UpdateIf(colSubestacoes; …)`.

**2a. `btnColetarCoord` e 2b. `btnColetarCoordGas`** (mesmo trecho nos dois):

```
{CoordX: x; CoordY: y; EditadoLocal: true}
```

**2c. `btnSalvarLocal` (TI, local e arranjo):**

```
{TI: ti; LocalInstalacao: li; ArranjoFisico: arr; EditadoLocal: true}
```

**2d. `btnSalvarLocalGas`:**

```
{
    NomeSE: nome;
    Municipio: mun;
    Segmento: seg;
    Tramo: tramo;
    CoordX: x;
    CoordY: y;
    EditadoLocal: true
}
```

## 3. Baixar dados (Tela_Home e `btnBaixarDadosLogin` na Tela_Login)

As mesmas trocas nos dois botões (`btnBaixarDados` e `btnBaixarDadosLogin`).

**3a. No começo, substituir o `ClearCollect(colCciFin; …)` inteiro por:**

```
// status deste aparelho, enquanto houver algo do local por enviar
ClearCollect(
    colCciFin;
    ForAll(
        Filter(
            colSubestacoes As loc;
            (loc.Status = "Finalizada" || loc.Status = "Em campo")
            && Coalesce(loc.ID; 0) > 0
            && (
                Coalesce(loc.EditadoLocal; false)
                || CountRows(Filter(colCampoOffline As it; !it.Sincronizada && it.CodInventario = loc.CodInventario && it.CodSE = loc.CodSE)) > 0
                || CountRows(Filter(colFotosCampo As ft; !ft.Sincronizada && ft.CodInventario = loc.CodInventario && ft.CodSE = loc.CodSE)) > 0
            )
        ) As f;
        {cciId: f.ID; cciStatus: f.Status}
    )
);;
// dados do local alterados neste aparelho e ainda não enviados
ClearCollect(
    colLocEdit;
    ForAll(
        Filter(
            colSubestacoes As loc;
            Coalesce(loc.EditadoLocal; false) && Coalesce(loc.ID; 0) > 0
        ) As e;
        {
            leId: e.ID;
            leNome: e.NomeSE;
            leMun: e.Municipio;
            leSeg: e.Segmento;
            leTramo: e.Tramo;
            leX: e.CoordX;
            leY: e.CoordY;
            leTI: e.TI;
            leLI: e.LocalInstalacao;
            leArr: e.ArranjoFisico
        }
    )
);;
```

**3b. Depois de recarregar os locais, substituir o `ForAll(colCciFin As f; …)` por:**

```
ForAll(
    colCciFin As f;
    UpdateIf(colSubestacoes; ID = f.cciId; {Status: f.cciStatus})
);;
// devolve o que foi alterado neste aparelho; o CodSE continua o do servidor
ForAll(
    colLocEdit As e;
    UpdateIf(
        colSubestacoes;
        ID = e.leId;
        {
            NomeSE: e.leNome;
            Municipio: e.leMun;
            Segmento: e.leSeg;
            Tramo: e.leTramo;
            CoordX: e.leX;
            CoordY: e.leY;
            TI: e.leTI;
            LocalInstalacao: e.leLI;
            ArranjoFisico: e.leArr;
            EditadoLocal: true
        }
    )
);;
```

O `SaveData(colSubestacoes; "cache_Subestacoes")` que já existe logo depois grava o resultado no tablet.

**3c. Sem internet, não baixar.** Hoje nenhum dos dois botões confere a conexão antes de limpar as listas. Envolver a fórmula inteira do `OnSelect`:

```
If(
    !Connection.Connected;
    Notify("Sem conexão. Baixe os dados quando estiver com sinal."; NotificationType.Warning);
    // fórmula atual inteira, já com 3a e 3b
    Set(varCarregando; true)
)
```

(o `Set` acima é só a primeira linha da fórmula atual; o resto continua logo depois dele, antes do parêntese final)

## 4. Tela_Home → `btnEnviarVisitaExec`: tirar a marca

**4a. Local criado no tablet**, no `UpdateIf` que recebe `gravado.ID` (a criação já envia todos os campos):

```
{
    ID: gravado.ID;
    PendenteCriacao: false;
    EditadoLocal: false
}
```

**4b. Locais finalizados.** Substituir o `IfError(Patch(Subestacoes; …); Blank())` dentro do `ForAll(… As seFin; …)`. Os campos do `Patch` são os mesmos de hoje:

```
With(
    {
        gravLocal: IfError(
            Patch(
                Subestacoes;
                If(
                    Coalesce(seFin.ID; 0) > 0;
                    LookUp(Subestacoes; ID = seFin.ID);
                    LookUp(
                        Subestacoes;
                        CodSE = seFin.CodSE
                        && CodInventario = seFin.CodInventario
                    )
                );
                {
                    Status: "Finalizada";
                    CoordX: seFin.CoordX;
                    CoordY: seFin.CoordY;
                    TI: Coalesce(seFin.TI; 0);
                    LocalInstalacao: Coalesce(seFin.LocalInstalacao; 0);
                    ArranjoFisico: Coalesce(seFin.ArranjoFisico; 0);
                    NomeSE: seFin.NomeSE;
                    Municipio: seFin.Municipio;
                    Segmento: seFin.Segmento;
                    Tramo: seFin.Tramo
                }
            );
            Blank()
        )
    };
    If(
        !IsBlank(gravLocal.ID);
        UpdateIf(colSubestacoes; ID = gravLocal.ID; {EditadoLocal: false})
    )
)
```

**4c.** Logo depois desse `ForAll`, antes do `flxPastaFotosVisita.Run`:

```
IfError(SaveData(colSubestacoes; "cache_Subestacoes"); Blank());;
```

## O que este ajuste não resolve

- **Internet que cai no meio do Baixar dados.** O passo 3c só barra quem já está sem conexão. Se a leitura falhar depois de começar, os locais podem sumir do tablet, e a marca vai junto.
- **Local só com coordenada.** O Enviar exige item ou foto pendente em local finalizado. Só com coordenada, avisa "Não há alterações pendentes" e nada sobe. O dado continua no tablet, com a marca.
- **Alterações feitas antes desta versão** não têm marca: o primeiro Baixar dados ainda as apaga.
- **Mesmo local editado no Desktop e no tablet:** vale o do tablet, em todos os campos da lista, até o envio.

## Teste (só no INV-TESTE-CCI)

- [x] Coletar coordenada no local 317, tocar em Baixar dados: coordenada, sobra e foto continuam (confirmado pelo usuário no tablet; o status "Em campo" não foi conferido).
- [ ] Repetir pelo Baixar dados da tela de login.
- [ ] Sem internet, tocar em Baixar dados: avisa e nada muda.
- [ ] Fechar e abrir o app antes de baixar: continua.
- [ ] Editar nome e município pelo popup, baixar: continuam.
- [x] Finalizar e enviar: coordenada chega em Subestacoes 535.
- [ ] Finalizar, baixar e só então enviar.
- [ ] Depois do envio, mudar o nome no Desktop e baixar: vem o nome do Desktop (a marca saiu).
