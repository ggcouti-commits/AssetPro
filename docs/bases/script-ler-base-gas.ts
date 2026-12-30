// Office Script — scrLerBaseGas
// Cola no Excel Online do site AssetPro (mesmo lugar do scrLerBaseEletrica).
// Lê a aba BASE (ou a 1ª planilha) no layout Base Modelo Gás Canalizado.
// Saída JSON: { erro, qtdSEs, qtdItens, listaSEs }
// Tabelas: tblImportSEs · tblImportItens

function main(workbook: ExcelScript.Workbook): string {
    const src = acharAbaBase(workbook);
    const used = src.getUsedRange();
    if (!used) {
        return saida("Planilha vazia", 0, 0, "");
    }

    const values = used.getValues();
    const achado = acharCabecalho(values);
    if (achado.row < 0) {
        return saida("Não achei o cabeçalho (Cód C.I. / NÚMERO ASSET)", 0, 0, "");
    }

    const col = achado.col;
    if (col.codCI < 0 || col.asset < 0) {
        return saida("Falta coluna Cód C.I. ou NÚMERO ASSET", 0, 0, "");
    }

    const itens: (string | number)[][] = [];
    const seMap: { [cod: string]: SeAgg } = {};

    for (let r = achado.row + 1; r < values.length; r++) {
        const row = values[r];
        const codSE = chaveSE(celula(row, col.codCI));
        if (codSE === "") {
            continue;
        }

        const nomeSE = nomeLocal(celula(row, col.osi), celula(row, col.empreendimento));
        const patrimonio = txt(celula(row, col.patrimonio));

        itens.push([
            codSE,
            nomeSE,
            txt(celula(row, col.asset)),
            num(celula(row, col.index)),
            patrimonio,
            txt(celula(row, col.uc)),
            txt(celula(row, col.descTuc)),
            txt(celula(row, col.descBem)),
            txt(celula(row, col.descComp)),
            txt(celula(row, col.diametro)),
            txt(celula(row, col.pressao)),
            num(celula(row, col.quant)),
            txt(celula(row, col.unidade)),
            simNao(celula(row, col.elegivel)),
            simNao(celula(row, col.reserva)),
            txt(celula(row, col.fabricante)),
            txt(celula(row, col.modelo)),
            txt(celula(row, col.serie)),
            num(celula(row, col.ano)),
            txt(celula(row, col.tag)),
            txt(celula(row, col.coordX)),
            txt(celula(row, col.coordY)),
            txt(celula(row, col.obs))
        ]);

        if (!seMap[codSE]) {
            seMap[codSE] = novaSe();
        }
        seMap[codSE].qtd = seMap[codSE].qtd + 1;
        bump(seMap[codSE].nome, nomeSE);
        bump(seMap[codSE].municipio, municipioCatalogo(txt(celula(row, col.municipio))));
        bump(seMap[codSE].segmento, txt(celula(row, col.segmento)));
        bump(seMap[codSE].tramo, txt(celula(row, col.tramo)));
        bump(seMap[codSE].coordX, txt(celula(row, col.coordX)));
        bump(seMap[codSE].coordY, txt(celula(row, col.coordY)));
    }

    if (itens.length === 0) {
        return saida("Nenhum local: a coluna Cód C.I. veio vazia em todas as linhas", 0, 0, "");
    }

    const codigos = Object.keys(seMap);
    codigos.sort();
    const ses: (string | number)[][] = [];
    const nomes: string[] = [];
    for (let i = 0; i < codigos.length; i++) {
        const codSE = codigos[i];
        const agg = seMap[codSE];
        const nome = modo(agg.nome);
        nomes.push(codSE + " — " + (nome !== "" ? nome : "(sem nome)") + " (" + agg.qtd + ")");
        ses.push([
            codSE,
            nome,
            municipioCatalogo(modo(agg.municipio)),
            modo(agg.segmento),
            modo(agg.tramo),
            modo(agg.coordX),
            modo(agg.coordY),
            agg.qtd
        ]);
    }

    gravarTabela(
        workbook,
        "_ImportSEs",
        "tblImportSEs",
        ["CodSE", "NomeSE", "Municipio", "Segmento", "Tramo", "CoordX", "CoordY", "QtdItens"],
        ses
    );
    gravarTabela(
        workbook,
        "_ImportItens",
        "tblImportItens",
        [
            "CodSE", "NomeSE", "CodAsset", "IdItem", "IdUC", "CodTUC", "DescricaoTUC",
            "DescricaoBem", "DescricaoComplementar", "Diametro", "ClassePressao",
            "Quantidade", "Unidade", "Elegivel", "Reserva",
            "Fabricante", "Modelo", "NumSerie", "Ano", "Tag",
            "CoordX", "CoordY", "Observacoes"
        ],
        itens
    );

    return saida("", ses.length, itens.length, nomes.join(" · "));
}

interface Colunas {
    index: number;
    asset: number;
    municipio: number;
    osi: number;
    codCI: number;
    empreendimento: number;
    segmento: number;
    uc: number;
    descTuc: number;
    descBem: number;
    descComp: number;
    diametro: number;
    pressao: number;
    tramo: number;
    quant: number;
    unidade: number;
    elegivel: number;
    reserva: number;
    fabricante: number;
    modelo: number;
    serie: number;
    ano: number;
    tag: number;
    patrimonio: number;
    coordX: number;
    coordY: number;
    obs: number;
}

interface SeAgg {
    nome: { [k: string]: number };
    municipio: { [k: string]: number };
    segmento: { [k: string]: number };
    tramo: { [k: string]: number };
    coordX: { [k: string]: number };
    coordY: { [k: string]: number };
    qtd: number;
}

function acharAbaBase(workbook: ExcelScript.Workbook): ExcelScript.Worksheet {
    const sheets = workbook.getWorksheets();
    for (let i = 0; i < sheets.length; i++) {
        if (norm(sheets[i].getName()) === "base") {
            return sheets[i];
        }
    }
    return workbook.getFirstWorksheet();
}

function colunasVazias(): Colunas {
    return {
        index: -1,
        asset: -1,
        municipio: -1,
        osi: -1,
        codCI: -1,
        empreendimento: -1,
        segmento: -1,
        uc: -1,
        descTuc: -1,
        descBem: -1,
        descComp: -1,
        diametro: -1,
        pressao: -1,
        tramo: -1,
        quant: -1,
        unidade: -1,
        elegivel: -1,
        reserva: -1,
        fabricante: -1,
        modelo: -1,
        serie: -1,
        ano: -1,
        tag: -1,
        patrimonio: -1,
        coordX: -1,
        coordY: -1,
        obs: -1
    };
}

function novaSe(): SeAgg {
    return {
        nome: {},
        municipio: {},
        segmento: {},
        tramo: {},
        coordX: {},
        coordY: {},
        qtd: 0
    };
}

function acharCabecalho(values: (string | number | boolean)[][]): { row: number; col: Colunas } {
    const vazio: { row: number; col: Colunas } = { row: -1, col: colunasVazias() };
    const max = Math.min(values.length, 12);
    for (let r = 0; r < max; r++) {
        const col = colunasVazias();
        const row = values[r];
        for (let c = 0; c < row.length; c++) {
            const k = norm(row[c]);
            if (k === "" || k === "..") {
                continue;
            }
            if (k === "index") {
                col.index = c;
            } else if (k.indexOf("numero asset") >= 0 || k === "numero asset" || k === "asset") {
                col.asset = c;
            } else if (k.indexOf("municipio") >= 0) {
                col.municipio = c;
            } else if (k === "osi") {
                col.osi = c;
            } else if (
                k === "cod c i"
                || k === "cod ci"
                || k === "c od c i"
                || k.indexOf("cod c i") >= 0
                || k === "codigo ci"
                || k === "codigo c i"
            ) {
                col.codCI = c;
            } else if (k.indexOf("descricao do empreendimento") >= 0 || k.indexOf("empreendimento") >= 0) {
                col.empreendimento = c;
            } else if (k === "segmento") {
                col.segmento = c;
            } else if (k === "uc") {
                col.uc = c;
            } else if (k.indexOf("unidade de cadastro") >= 0 || k.indexOf("tipo unidade") >= 0) {
                col.descTuc = c;
            } else if (k.indexOf("descricao resumida") >= 0) {
                col.descBem = c;
            } else if (k.indexOf("descricao tecnica complementar") >= 0 || k.indexOf("tecnica complementar") >= 0) {
                col.descComp = c;
            } else if (k.indexOf("diametro") >= 0) {
                col.diametro = c;
            } else if (k.indexOf("classe de pressao") >= 0 || k.indexOf("pressao") >= 0) {
                col.pressao = c;
            } else if (k.indexOf("tipo de tramo") >= 0 || k === "tramo") {
                col.tramo = c;
            } else if (k === "quantidade" || k === "quant") {
                col.quant = c;
            } else if (k.indexOf("unidade de medida") >= 0 || k === "unidade") {
                col.unidade = c;
            } else if (k.indexOf("elegivel") >= 0) {
                col.elegivel = c;
            } else if (k === "reserva") {
                col.reserva = c;
            } else if (k === "fabricante") {
                col.fabricante = c;
            } else if (k === "modelo") {
                col.modelo = c;
            } else if (k.indexOf("numero de serie") >= 0 || k.indexOf("numero serie") >= 0) {
                col.serie = c;
            } else if (k === "ano") {
                col.ano = c;
            } else if (k === "tag") {
                col.tag = c;
            } else if (k.indexOf("numero de patrimonio") >= 0 || k.indexOf("patrimonio") >= 0) {
                col.patrimonio = c;
            } else if (k.indexOf("coordenada x") >= 0 || k === "coord x" || k === "coordx") {
                col.coordX = c;
            } else if (k.indexOf("coordenada y") >= 0 || k === "coord y" || k === "coordy") {
                col.coordY = c;
            } else if (k.indexOf("observacao") >= 0) {
                col.obs = c;
            }
        }
        if (col.codCI >= 0) {
            return { row: r, col: col };
        }
    }
    return vazio;
}

function nomeLocal(
    osi: string | number | boolean,
    empreendimento: string | number | boolean
): string {
    const a = txt(osi);
    if (a !== "") {
        return a;
    }
    return txt(empreendimento);
}

/** Nomes canônicos = colGasMunicipio (App). Casa sem acento / apóstrofo. */
const MUNICIPIOS_CATALOGO: string[] = [
    "JEQUIÉ",
    "POLO CAMAÇARI",
    "CANDEIAS",
    "SIMÕES FILHO",
    "CATU",
    "ALAGOINHAS",
    "SANTO AMARO",
    "SALVADOR",
    "POLO PLASTIC",
    "DIAS DÁVILA",
    "FEIRA DE SANTANA",
    "SÃO SEBASTIÃO",
    "SÃO FRANCISCO DO CONDE",
    "POJUCA",
    "CAMAÇARI",
    "ENTRE RIOS",
    "ESPLANADA",
    "LAURO DE FREITAS",
    "AMÉLIA RODRIGUES",
    "ITAPARICA",
    "NAZARÉ",
    "HUMILDES",
    "CACHOREIRA",
    "MURITIBA",
    "CAMAMU",
    "UBAITABA",
    "AURELINO LEAL",
    "ITABUNA",
    "ILHÉUS",
    "MUCURI",
    "TEIXEIRA DE FREITAS",
    "SANTO ANTONIO DE JESUS",
    "EUNÁPOLIS",
    "ITAGIBA",
    "VITORIA DA CONQUISTA",
    "BRUMADO",
    "PORTO SEGURO",
    "IPIAU",
    "MATA DE SÃO JOÃO",
    "MARACÁS",
    "CONCEICAO DO JACUIPE"
];

let munMapCache: { [chave: string]: string } | null = null;

function mapaMunicipios(): { [chave: string]: string } {
    if (munMapCache) {
        return munMapCache;
    }
    const m: { [chave: string]: string } = {};
    for (let i = 0; i < MUNICIPIOS_CATALOGO.length; i++) {
        const nome = MUNICIPIOS_CATALOGO[i];
        m[munChave(nome)] = nome;
    }
    munMapCache = m;
    return m;
}

/** Grava o Nome do catálogo quando achar; senão Upper do texto da base. */
function municipioCatalogo(bruto: string): string {
    const t = txt(bruto);
    if (t === "") {
        return "";
    }
    const hit = mapaMunicipios()[munChave(t)];
    if (hit) {
        return hit;
    }
    return t.toUpperCase();
}

/** Chave de município: sem acento, sem apóstrofo, maiúsc/minúsc irrelevante. */
function munChave(v: string | number | boolean): string {
    let s = String(v);
    s = s.trim().toLowerCase();
    s = s.replace(/[''`´]/g, "");
    s = s.replace(/[áàâãä]/g, "a");
    s = s.replace(/[éèêë]/g, "e");
    s = s.replace(/[íìîï]/g, "i");
    s = s.replace(/[óòôõö]/g, "o");
    s = s.replace(/[úùûü]/g, "u");
    s = s.replace(/ç/g, "c");
    s = s.replace(/[^a-z0-9]+/g, " ");
    s = s.replace(/\s+/g, " ");
    return s.trim();
}

function gravarTabela(
    workbook: ExcelScript.Workbook,
    sheetName: string,
    tableName: string,
    headers: string[],
    data: (string | number)[][]
): void {
    const old = workbook.getWorksheet(sheetName);
    if (old) {
        old.delete();
    }
    const ws = workbook.addWorksheet(sheetName);
    const values: (string | number)[][] = [headers];
    if (data.length === 0) {
        const vazia: (string | number)[] = [];
        for (let i = 0; i < headers.length; i++) {
            vazia.push("");
        }
        values.push(vazia);
    } else {
        for (let i = 0; i < data.length; i++) {
            values.push(data[i]);
        }
    }
    ws.getRangeByIndexes(0, 0, values.length, headers.length).setValues(values);
    const tabelas = ws.getTables();
    for (let t = 0; t < tabelas.length; t++) {
        if (tabelas[t].getName() === tableName) {
            tabelas[t].delete();
        }
    }
    const faixa = ws.getRangeByIndexes(0, 0, values.length, headers.length);
    ws.addTable(faixa.getAddress(), true).setName(tableName);
}

function saida(erro: string, qtdSEs: number, qtdItens: number, listaSEs: string): string {
    return JSON.stringify({
        erro: erro,
        qtdSEs: qtdSEs,
        qtdItens: qtdItens,
        listaSEs: listaSEs
    });
}

function celula(row: (string | number | boolean)[], idx: number): string | number | boolean {
    if (idx < 0 || idx >= row.length) {
        return "";
    }
    return row[idx];
}

function norm(v: string | number | boolean): string {
    let s = String(v);
    s = s.trim();
    s = s.toLowerCase();
    s = s.replace(/[áàâãä]/g, "a");
    s = s.replace(/[éèêë]/g, "e");
    s = s.replace(/[íìîï]/g, "i");
    s = s.replace(/[óòôõö]/g, "o");
    s = s.replace(/[úùûü]/g, "u");
    s = s.replace(/ç/g, "c");
    s = s.replace(/º/g, "");
    s = s.replace(/[^a-z0-9]+/g, " ");
    s = s.replace(/\s+/g, " ");
    return s.trim();
}

function txt(v: string | number | boolean): string {
    if (v === null || v === undefined) {
        return "";
    }
    return String(v).trim();
}

function chaveSE(v: string | number | boolean): string {
    return txt(v).replace(/\s+/g, "").toUpperCase();
}

function num(v: string | number | boolean): number | string {
    if (v === null || v === undefined || v === "") {
        return "";
    }
    if (typeof v === "number") {
        return v;
    }
    const s = String(v).trim();
    if (s === "") {
        return "";
    }
    const n = parseFloat(s.replace(/\./g, "").replace(",", "."));
    if (isNaN(n)) {
        return "";
    }
    return n;
}

function simNao(v: string | number | boolean): string {
    const s = norm(v);
    if (s === "sim" || s === "s" || s === "1") {
        return "SIM";
    }
    if (s === "nao" || s === "n" || s === "0") {
        return "NÃO";
    }
    return txt(v).toUpperCase();
}

function bump(bag: { [k: string]: number }, value: string): void {
    if (value === "") {
        return;
    }
    if (bag[value]) {
        bag[value] = bag[value] + 1;
    } else {
        bag[value] = 1;
    }
}

function modo(bag: { [k: string]: number }): string {
    let best = "";
    let n = 0;
    const keys = Object.keys(bag);
    for (let i = 0; i < keys.length; i++) {
        const k = keys[i];
        if (bag[k] > n) {
            n = bag[k];
            best = k;
        }
    }
    return best;
}
