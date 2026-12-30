"""Gera o pacote de importação do flxCorrigirCodCI a partir das expressões do guia.
Uso: python docs/automate/gerar-pacote-flxCorrigirCodCI.py <pasta-de-saida>
NÃO reimportar: o fluxo já está na solução Infralytics, e este pacote criaria outra solução. Alterações: editar o fluxo lá."""
import json, re, sys, uuid, zipfile, pathlib
AQUI = pathlib.Path(__file__).parent
doc = (AQUI / 'flxCorrigirCodCI.md').read_text(encoding='utf-8')
B = [b.strip() for b in re.findall(r'^```(?:json)?\n(.*?)^```', doc, re.S | re.M)]
assert len(B) == 27, len(B)
SITE = 'https://assetexpertsdados.sharepoint.com/sites/AssetPro493'
LISTAS = dict(Subestacoes='f8e7fa98-00e4-4b96-b546-553291eb9b9a', Campanhas='3f096807-49cb-408a-bd80-338e3cc0fadc',
              Fotos='df3a92ac-907d-40c4-935c-86834cc7f136', Alocacoes='480fa118-6448-485c-9666-ab2f4598b2bb',
              Inventariantes='77862965-74d2-4046-b8dd-cb31a29e149c', Inventario='751a6449-0206-4be4-99a6-9a92c286ace4')
API = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
NS = uuid.UUID('6f1f0a52-0c1e-4f0e-9a51-3b6f7c1d2e90')
g = lambda s: str(uuid.uuid5(NS, s))
e = lambda s: '@' + s
OK = ['Succeeded']
LER = {'Accept': 'application/json;odata=nometadata'}
GRAVAR = {**LER, 'Content-Type': 'application/json;odata=nometadata', 'IF-MATCH': '*'}

def conn(op, params, pag=False):
    a = {'type': 'OpenApiConnection', 'inputs': {'host': {'apiId': API, 'connectionName': 'shared_sharepointonline', 'operationId': op},
         'parameters': params, 'authentication': "@parameters('$authentication')"}}
    if pag: a['runtimeConfiguration'] = {'paginationPolicy': {'minimumItemCount': 5000}}
    return a
def http(metodo, uri, corpo=None, site=SITE):
    p = {'dataset': site, 'parameters/method': metodo, 'parameters/uri': e(uri), 'parameters/headers': GRAVAR if metodo == 'PATCH' else LER}
    if corpo: p['parameters/body'] = e(corpo)
    return conn('HttpRequest', p)
def itens(lista, filtro, top=5000):
    return conn('GetItems', {'dataset': SITE, 'table': LISTAS[lista], '$filter': e(filtro), '$top': top}, top == 5000)
comp = lambda x: {'type': 'Compose', 'inputs': x}
filtrar = lambda de, onde: {'type': 'Query', 'inputs': {'from': e(de), 'where': onde}}
def cond(esq, op, dir_, sim): return {'type': 'If', 'expression': {'and': [{op: [e(esq), dir_]}]}, 'actions': seq(sim), 'else': {'actions': {}}}
def cada(de, acoes, grau): return {'type': 'Foreach', 'foreach': e(de), 'actions': seq(acoes), 'runtimeConfiguration': {'concurrency': {'repetitions': grau}}}
escopo = lambda acoes: {'type': 'Scope', 'actions': seq(acoes)}
def seq(acoes):
    out, ant = {}, None
    for nome, a in acoes:
        a = dict(a); a.setdefault('runAfter', {ant: OK} if ant else {})
        a['metadata'] = {'operationMetadataId': g(nome)}
        out[nome] = a; ant = nome
    return out
def resp(ok, erro):
    pr = {k: {'title': k, 'x-ms-dynamically-added': True, 'type': 'string'} for k in ('ok', 'erro')}
    return {'type': 'Response', 'kind': 'PowerApp', 'inputs': {'schema': {'type': 'object', 'properties': pr, 'additionalProperties': {}},
            'statusCode': 200, 'body': {'ok': ok, 'erro': erro}}}
item = lambda lista, id_: f"concat('_api/web/lists/getbytitle(''{lista}'')/items(', {id_}, ')')"
do = lambda laco: f"string(items('{laco}')?['ID'])"
def faixas(lista, ultimo, laco, obter, aplicar, gravar, corpo):
    """Lê a lista de 5.000 em 5.000 IDs: um local pode ter mais de 5.000 itens."""
    return [(ultimo, http('GET', f"concat('_api/web/lists/getbytitle(''{lista}'')/items?$select=ID&$orderby=ID%20desc&$top=1')")),
        (laco, cada(B[12].replace('Ultimo_Item', ultimo), [
            (obter, itens(lista, B[13].replace("'Aplicar_Faixas'", f"'{laco}'"))),
            (aplicar, cada(f"body('{obter}')?['value']", [(gravar, http('PATCH', item(lista, do(aplicar)), corpo))], 10))], 1))]
U_LOCAL = item('Subestacoes', "outputs('IdLimpo')")
SITE_RAIZ = "@items('Aplicar_Raizes')?['site']"

subir = http('PATCH', item('Inventariantes', "string(first(body('Obter_Usuario')?['value'])?['ID'])"),
    "string(setProperty(json('{}'), 'SessaoVersao', add(coalesce(first(body('Obter_Usuario')?['value'])?['SessaoVersao'], 0), 1)))")
locais = cada("body('Listar_Local')?['value']", [
    ('Listar_Sobras', http('GET', B[21], site=SITE_RAIZ)),
    ('Aplicar_Sobras', cada("body('Listar_Sobras')?['value']", [('Renomear_Sobra', http('POST', B[22], site=SITE_RAIZ))], 5)),
    ('Renomear_Local', http('POST', B[23], site=SITE_RAIZ))], 1)
raizes = cada("outputs('Raizes')", [
    ('Ver_Projeto', http('GET', B[19], site=SITE_RAIZ)),
    ('Projeto_Existe', cond("body('Ver_Projeto')?['Exists']", 'equals', '@true', [
        ('Listar_Local', http('GET', B[20], site=SITE_RAIZ)), ('Aplicar_Locais', locais)]))], 1)

acoes = seq([
    ('IdLimpo', comp(e(B[0]))), ('Novo', comp(e(B[1]))),
    ('Obter_Local', http('GET', B[2])),
    ('Antigo', comp(e(B[3]))), ('Inv', comp(e(B[4]))), ('TagAntigo', comp(e(B[5]))), ('TagNovo', comp(e(B[6]))),
    ('Obter_Locais', itens('Subestacoes', "concat('CodInventario eq ''', outputs('Inv'), '''')")),
    ('Repetidos', filtrar("body('Obter_Locais')?['value']", B[7])),
    ('Recusa', comp(e(B[8]))),
    ('Foi_Recusado', cond("empty(outputs('Recusa'))", 'equals', '@false', [
        ('Responder_Recusa', resp('false', "@{outputs('Recusa')}")),
        ('Parar_Recusa', {'type': 'Terminate', 'inputs': {'runStatus': 'Cancelled'}})])),
    ('Marcar_Inicio', http('PATCH', U_LOCAL, B[9])),
    ('Responder_OK', resp('true', '-')),
    ('Esc_Espera', {**escopo([('Ate_Copia', {'type': 'Until', 'expression': "@equals(length(body('Copiando')), 0)", 'limit': {'count': 40, 'timeout': 'PT1H'},
        'actions': seq([('Fotos_Recentes', itens('Fotos', B[10])),
            ('Copiando', filtrar("body('Fotos_Recentes')?['value']", B[11])),
            ('Ainda_Copiando', cond("length(body('Copiando'))", 'greater', 0, [('Aguardar', {'type': 'Wait', 'inputs': {'interval': {'count': 1, 'unit': 'Minute'}}})]))])})]),
        'runAfter': {'Marcar_Inicio': OK, 'Responder_OK': ['Succeeded', 'Skipped', 'Failed', 'TimedOut']}}),
    ('Esc_Inventario', escopo(faixas('Inventario', 'Ultimo_Item', 'Aplicar_Faixas', 'Obter_Itens', 'Aplicar_Itens', 'Gravar_Item', B[14]))),
    ('Esc_Fotos', escopo(faixas('Fotos', 'Ultima_Foto', 'Aplicar_Faixas_Fotos', 'Obter_Fotos', 'Aplicar_Fotos', 'Gravar_Foto', B[15]))),
    ('Esc_Alocacoes', escopo([('Obter_Alocacoes', itens('Alocacoes', B[16])),
        ('Aplicar_Alocacoes', cada("body('Obter_Alocacoes')?['value']", [
            ('Obter_Usuario', itens('Inventariantes', "concat('Login eq ''', items('Aplicar_Alocacoes')?['Login'], '''')", 1)),
            ('Avisar_Tablet', cond(B[17], 'equals', '@true', [('Subir_Sessao', subir)])),
            ('Gravar_Alocacao', http('PATCH', item('Alocacoes', do('Aplicar_Alocacoes')),
                "string(setProperty(setProperty(json('{}'), 'CodSE', outputs('Novo')), 'Title', concat(items('Aplicar_Alocacoes')?['Login'], '-', outputs('Novo'))))"))], 1))])),
    ('Esc_Pastas', escopo([('Obter_Campanha', itens('Campanhas', "concat('CodInventario eq ''', outputs('Inv'), '''')", 1)),
        ('PastaProjeto', comp("@trim(coalesce(first(body('Obter_Campanha')?['value'])?['PastaProjeto'], ''))")),
        ('Raizes', comp(json.loads(B[18]))),
        ('Tem_PastaProjeto', cond("empty(outputs('PastaProjeto'))", 'equals', '@false', [('Aplicar_Raizes', raizes)]))])),
    ('Esc_Local', escopo([('Trocar_Codigo', http('PATCH', U_LOCAL, B[24]))])),
    ('Falha', {**comp(e(B[25])), 'runAfter': {'Esc_Local': ['Failed', 'Skipped', 'TimedOut']}}),
    ('Registrar_Falha', http('PATCH', U_LOCAL, B[26])),
    ('Marcar_Run_Com_Falha', {'type': 'Terminate', 'inputs': {'runStatus': 'Failed', 'runError': {'message': "@{outputs('Falha')}"}}}),
])
ent = lambda t: {'description': 'Insira sua entrada', 'title': t, 'type': 'string', 'x-ms-content-hint': 'TEXT', 'x-ms-dynamically-added': True}
definicao = {'$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
    'contentVersion': '1.0.0.0',
    'parameters': {'$authentication': {'defaultValue': {}, 'type': 'SecureObject'}, '$connections': {'defaultValue': {}, 'type': 'Object'}},
    'triggers': {'manual': {'metadata': {'operationMetadataId': g('manual')}, 'type': 'Request', 'kind': 'PowerAppV2',
        'inputs': {'schema': {'type': 'object', 'properties': {'text': ent('IdLocal'), 'text_1': ent('CodNovo')}, 'required': ['text', 'text_1']}}}},
    'actions': acoes}
NOME = 'flxCorrigirCodCI'; F = g('fluxo'); REF = 'dfs_flxcorrigircodci_sharepoint'
# Solução não gerenciada: a importação de pacote solto está desativada neste ambiente
fluxo = {'properties': {'connectionReferences': {'shared_sharepointonline': {'runtimeSource': 'embedded',
    'connection': {'connectionReferenceLogicalName': REF}, 'api': {'name': 'shared_sharepointonline'}}}, 'definition': definicao}, 'schemaVersion': '1.0.0.0'}
CAB = '<ImportExportXml version="9.2.26071.157" SolutionPackageVersion="9.2" languagecode="1046" generatedBy="CrmLive" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
loc = lambda s: f'<LocalizedNames><LocalizedName description="{s}" languagecode="1046" /></LocalizedNames>'
solucao = f"""{CAB}<SolutionManifest><UniqueName>{NOME}</UniqueName>{loc('AssetPro - ' + NOME)}<Descriptions /><Version>1.0.0.1</Version><Managed>0</Managed>
<Publisher><UniqueName>DigiFlowStudios</UniqueName>{loc('DigiFlowStudios')}<Descriptions /><EMailAddress xsi:nil="true"></EMailAddress><SupportingWebsiteUrl xsi:nil="true"></SupportingWebsiteUrl>
<CustomizationPrefix>dfs</CustomizationPrefix><CustomizationOptionValuePrefix>77601</CustomizationOptionValuePrefix><Addresses /></Publisher>
<RootComponents><RootComponent type="29" id="{{{F}}}" behavior="0" /></RootComponents><MissingDependencies /></SolutionManifest></ImportExportXml>"""
ARQ = f'Workflows/{NOME}-{F.upper()}.json'
props = ''.join(f'<{k}>{v}</{k}>' for k, v in [('JsonFileName', '/' + ARQ), ('Type', 1), ('Subprocess', 0), ('Category', 5), ('Mode', 0), ('Scope', 4), ('OnDemand', 0),
    ('TriggerOnCreate', 0), ('TriggerOnDelete', 0), ('AsyncAutodelete', 0), ('SyncWorkflowLogOnFailure', 0), ('StateCode', 1), ('StatusCode', 2), ('RunAs', 1), ('IsTransacted', 1),
    ('IntroducedVersion', '1.0.0.0'), ('IsCustomizable', 1), ('BusinessProcessType', 0), ('IsCustomProcessingStepAllowedForOtherPublishers', 1), ('PrimaryEntity', 'none')])
custom = f"""<ImportExportXml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><Entities></Entities><Roles></Roles>
<Workflows><Workflow WorkflowId="{{{F}}}" Name="{NOME}">{props}{loc(NOME)}</Workflow></Workflows>
<FieldSecurityProfiles></FieldSecurityProfiles><Templates /><EntityMaps /><EntityRelationships /><OrganizationSettings /><optionsets /><CustomControls /><EntityDataProviders />
<connectionreferences><connectionreference connectionreferencelogicalname="{REF}"><connectionreferencedisplayname>{NOME} SharePoint</connectionreferencedisplayname><connectorid>{API}</connectorid><iscustomizable>1</iscustomizable><promptingbehavior>0</promptingbehavior><statecode>0</statecode><statuscode>1</statuscode></connectionreference></connectionreferences>
<Languages><Language>1046</Language></Languages></ImportExportXml>"""
tipos = '<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/octet-stream" /><Default Extension="json" ContentType="application/octet-stream" /></Types>'
import xml.dom.minidom as md
for x in (solucao, custom, tipos): md.parseString(x.encode('utf-8'))
saida = pathlib.Path(sys.argv[1]) / f'{NOME}_solucao.zip'
with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', tipos); z.writestr('solution.xml', solucao); z.writestr('customizations.xml', custom)
    z.writestr(ARQ, json.dumps(fluxo, ensure_ascii=False, indent=1))
# conferência: toda referência existe
txt = json.dumps(acoes, ensure_ascii=False)
nomes = set()
def anda(d):
    for k, v in d.items():
        nomes.add(k)
        if 'actions' in v: anda(v['actions'])
anda(acoes)
refs = set(re.findall(r"(?:outputs|body|items|actions)\('([A-Za-z_]+)'\)", txt))
assert refs <= nomes, refs - nomes
print(saida, len(nomes), 'ações')
