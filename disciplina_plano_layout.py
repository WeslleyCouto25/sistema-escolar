"""Modelo exclusivo do catálogo: duas páginas A4, cabeçalho/rodapé institucionais."""
import re
from html import escape
from documentos_institucionais import _base_css, _header, _footer, _auth, _refs

CSS = """
body {font-size:8pt;line-height:1.19}
.sheet {height:auto;min-height:297mm;overflow:visible;padding:9mm 11.5mm 14mm;}
.doc-header {margin-bottom:2mm;padding-bottom:2.5mm}
.title {margin:1.5mm 0 2.5mm}
.title h1 {font-size:15pt}
.title h2 {font-size:10.3pt}
.section-title {margin:1.7mm 0 .9mm;padding:.65mm 1.5mm;font-size:8.2pt}
.info-table {margin:0 0 1.2mm;font-size:7.7pt}
.info-table th,.info-table td {padding:.6mm 1.4mm}
.info-table th {width:23%}
.catalog-text {font-size:7.9pt;line-height:1.23;text-align:justify;margin:0 0 .8mm}
.catalog-text b {font-weight:700}
.unit-pair {table-layout:fixed;border-spacing:0;border-collapse:separate;margin:0}
.unit-pair td {width:50%;vertical-align:top;padding:0 1.2mm 1.5mm 0}
.unit-pair td+td {padding:0 0 1.5mm 1.2mm}
.catalog-unit {border:1px solid #c7c7c7;padding:1.4mm 1.6mm;background:rgba(255,255,255,.88);break-inside:avoid}
.catalog-unit h3 {margin:0 0 .7mm;font-size:8.0pt;line-height:1.16}
.catalog-unit ul {display:block;margin:0;padding-left:3.4mm;font-size:7.35pt;line-height:1.17}
.catalog-unit li {margin:0 0 .2mm;padding:0}
.catalog-refs {font-size:7.1pt;line-height:1.14}
.catalog-refs div {margin:0 0 .45mm}
.validation-row {margin-top:1.4mm;padding-top:1.2mm;gap:3mm}
.signature strong {font-size:8.1pt}
.signature .electronic {font-size:6.5pt}
.auth-block {font-size:6.4pt}
.auth-block img {width:13mm;height:13mm;flex-basis:13mm}
.auth-block a {overflow-wrap:anywhere;color:#111}
.hash {font-size:5.6pt}
"""

def build_catalog_plan(row,codigo,digest,qr,agora,base,finalidade):
    c=row["conteudo"]
    def t(k):
        return escape(str(c[k])).replace("\n","<br>")
    def section(title,body):
        return f'<div class="section-title">{escape(title)}</div>{body}'
    def para(body):
        return f'<div class="catalog-text">{body}</div>'
    def unit(u):
        if not u:
            return ""
        items="".join(f"<li>{escape(x)}</li>" for x in u["topicos"])
        return f'<div class="catalog-unit"><h3>{escape(u["titulo"])}</h3><ul>{items}</ul></div>'
    def grid(unidades):
        rows=[]
        for i in range(0,len(unidades),2):
            a=unit(unidades[i]);b=unit(unidades[i+1]) if i+1<len(unidades) else ""
            rows.append(f"<tr><td>{a}</td><td>{b}</td></tr>")
        return '<table class="unit-pair">'+''.join(rows)+'</table>'
    def page(n,body):
        return f'<section class="sheet"><div class="content">{_header("PLANO DE ENSINO",row["nome"])}{body}</div>{_footer(codigo,n,2)}</section>'
    dados = [
        ("Instituição","Instituto SIGEduc / Grupo Educacional Unificado"),
        ("Identificação curricular",row["nome"]),
        ("Núcleo",c["enquadramento_curricular"]),
        ("Carga horária / Modalidade",f'{row["carga_horaria"]} horas / EaD'),
        ("Pré-requisitos",c["pre_requisitos"]),
        ("Docente",row["docente"] or "A designar pela coordenação acadêmica"),
    ]
    table='<table class="info-table">'+''.join(f'<tr><th>{escape(k)}</th><td>{escape(v)}</td></tr>' for k,v in dados)+'</table>'
    p1=table+section("Ementa",para(t("ementa")))+section("Objetivos",para("<b>Geral:</b> "+t("objetivo_geral")+"<br><b>Específicos:</b> "+t("objetivos_especificos")))+section("Habilidades e competências",para(t("habilidades")))+section("Conteúdo programático",grid(c["unidades"][:4]))
    def refs(k):
        return '<div class="catalog-refs">'+''.join(f'<div>{escape(x)}</div>' for x in _refs(c[k]))+'</div>'
    p2=section("Conteúdo programático — continuação",grid(c["unidades"][4:]))+section("Metodologia",para(t("metodologia")))+section("Avaliação da aprendizagem",para(t("avaliacao")))+section("Referências básicas",refs("bibliografia_basica"))+section("Referências complementares",refs("bibliografia_complementar"))
    link=f"{base}/planos-de-ensino/{codigo}/validar"
    auth=_auth(codigo,qr,digest)
    auth=re.sub(r'Emissão: \d{2}/\d{2}/\d{4} \d{2}:\d{2}', "Emissão: "+agora.strftime("%d/%m/%Y %H:%M"),auth,count=1)
    auth=auth.replace('<div class="hash">SHA-256:',f'<div>Validação: <a href="{link}">{link}</a></div><div class="hash">SHA-256:',1)
    assinatura='<div class="signature"><strong>Secretaria do Instituto de Educação Integrada SIGEU</strong><span class="electronic">Documento emitido e autenticado eletronicamente pelo SIGEU Educacional.</span></div>'
    p2+=section("Validação institucional",para(escape(finalidade)))+f'<div class="validation-row">{assinatura}{auth}</div>'
    return '<!doctype html><html lang="pt-br"><head><meta charset="utf-8"><style>'+_base_css(codigo)+CSS+'</style></head><body>'+page(1,p1)+page(2,p2)+'</body></html>'
