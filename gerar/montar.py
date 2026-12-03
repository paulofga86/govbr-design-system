#!/usr/bin/env python3
"""Monta os dados do site a partir das fontes oficiais do gov.br.

Entrada (pasta definida em FONTE, padrao ./fonte):
  docs-v4/ds/...                 documentacao oficial, branch main (versao 4)
  docs-v3/ds/...                 documentacao oficial, branch v3 (fallback)
  scrape/c*.json                 exemplos HTML e tabelas extraidos do site oficial
  react/src/components/...       componentes React oficiais
  npm/webcomponents-*/cem/...    manifesto dos Web Components oficiais
  npm/tokens-*/...               tokens oficiais

Saida:
  dados/indice.json
  dados/componentes/<id>.json
  dados/fundamentos/<id>.json
  dados/tokens.json
  trechos/<id>-<n>.html

Tudo em dados/ e trechos/ e gerado. Nao edite a mao: a proxima geracao apaga.
"""
import json
import os
import re
import sys
import glob
import shutil
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.environ.get("FONTE", os.path.join(RAIZ, "fonte"))
DADOS = os.path.join(RAIZ, "dados")
TRECHOS = os.path.join(RAIZ, "trechos")

try:
    import markdown as md_lib
except ImportError:
    sys.exit("falta a biblioteca markdown: python3 -m pip install --user markdown")

# ---------------------------------------------------------------- utilidades

PASTA_TIPO = {
    "componente": "componentes",
    "fundamento": "fundamentos",
    "padrao": "padroes",
    "utilitario": "utilitarios",
    "utilitario-css": "utilitarios-css",
    "template": "templates",
    "acessibilidade-geral": "acessibilidade",
}

EXCECOES_WC = {
    "datetimepicker": "br-datetime-picker",
    "magicbutton": "br-magic-button",
    "skiplink": "br-skip-link",
    "signin": "br-sign-in",
}

EXCECOES_REACT = {
    "datetimepicker": "BrDateTimePicker",
    "magicbutton": "BrMagicButton",
    "skiplink": "BrSkipLink",
    "signin": None,  # nao existe em React
    "scrim": "BrScrim",
    "breadcrumb": "BrBreadcrumbs",
}


def ler(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


def escrever(caminho, conteudo):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)


def escrever_json(caminho, dados):
    escrever(caminho, json.dumps(dados, ensure_ascii=False, indent=1))


def markdown_para_html(texto, tira_titulo=False, tira_resumo=""):
    """Converte markdown em HTML e remove as imagens, que ficam no site oficial."""
    if tira_titulo:
        texto = re.sub(r"^#\s+.+$", "", texto, count=1, flags=re.M)
    if tira_resumo:
        alvo = re.escape(tira_resumo[:60])
        texto = re.sub(r"^[*_`]*" + alvo + r".*$", "", texto, count=1, flags=re.M)
    # tira imagens e a legenda em italico logo abaixo
    texto = re.sub(r"!\[[^\]]*\]\([^)]*\)\s*\n\*[^\n]*\*", "", texto)
    texto = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", texto)
    # links internos do site oficial viram links absolutos
    texto = re.sub(r"\]\(/ds/", "](https://www.gov.br/ds/", texto)
    html = md_lib.markdown(texto, extensions=["tables", "fenced_code", "attr_list"])
    return re.sub(r"^\s*<hr\s*/?>\s*", "", html)


def titulo_do_markdown(texto):
    m = re.search(r"^#\s+(.+)$", texto, re.M)
    if not m:
        return None
    t = m.group(1).replace("*", "").strip()
    return t


def resumo_do_markdown(texto):
    corpo = re.sub(r"^#\s+.+$", "", texto, count=1, flags=re.M).strip()
    corpo = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", corpo)
    for linha in corpo.split("\n"):
        linha = linha.strip()
        if linha and not linha.startswith(("#", "-", "|", "*", ">")):
            return re.sub(r"[*_`]", "", linha)
    return ""


# ------------------------------------------------------------ fonte: markdown

def achar_doc(componente, versao):
    base = os.path.join(FONTE, f"docs-{versao}", "ds", "componentes", componente)
    principal = os.path.join(base, f"{componente}.md")
    acesso = os.path.join(base, f"{componente}-access.md")
    return (principal if os.path.exists(principal) else None,
            acesso if os.path.exists(acesso) else None)


def achar_md(relativo, nome, versao, sufixo=""):
    """Primeiro .md de uma pasta da documentacao oficial."""
    base = os.path.join(FONTE, f"docs-{versao}", "ds", *relativo.split("/"))
    if not os.path.isdir(base):
        return None
    for cand in (f"{nome}{sufixo}.md", f"{nome}.md", "index.md"):
        caminho = os.path.join(base, cand)
        if os.path.exists(caminho):
            return caminho
    mds = sorted(glob.glob(os.path.join(base, "*.md")))
    return mds[0] if mds else None


def achar_fundamento(nome, versao):
    base = os.path.join(FONTE, f"docs-{versao}", "ds", "fundamentos-visuais", nome)
    if not os.path.isdir(base):
        return None
    for cand in (f"{nome}.md", "index.md"):
        p = os.path.join(base, cand)
        if os.path.exists(p):
            return p
    mds = sorted(glob.glob(os.path.join(base, "*.md")))
    return mds[0] if mds else None


def doc_com_fallback(componente):
    """Versao 4 primeiro; o que faltar vem da 3. Devolve (texto, acesso, origem)."""
    p4, a4 = achar_doc(componente, "v4")
    p3, a3 = achar_doc(componente, "v3")
    origem = {}
    texto = acesso = None
    if p4:
        texto, origem["conteudo"] = ler(p4), "v4"
    elif p3:
        texto, origem["conteudo"] = ler(p3), "v3"
    if a4:
        acesso, origem["acessibilidade"] = ler(a4), "v4"
    elif a3:
        acesso, origem["acessibilidade"] = ler(a3), "v3"
    # se os dois existem mas o da v4 e visivelmente menor, avisa
    if p4 and p3 and len(ler(p4)) < len(ler(p3)) * 0.6:
        origem["aviso"] = "a versao 4 traz bem menos texto que a 3"
    return texto, acesso, origem


# ------------------------------------------------------------- fonte: scrape

def carregar_config_site():
    """Rotulos dos exemplos e avisos de componente obsoleto, do site oficial."""
    caminho = os.path.join(FONTE, "site-config.json")
    if not os.path.exists(caminho):
        return {}
    dados = json.load(open(caminho, encoding="utf-8"))
    por_id = {}

    def anda(no, caminho):
        for filho in no.get("children", []):
            novo = caminho + [filho["id"]] if filho.get("id") else caminho
            if "examples" in filho:
                por_id["/ds/" + "/".join(novo)] = {
                    "rotulos": [e.get("label") for e in filho["examples"]],
                    "caminhos": [(e.get("path") or "").split("/")[-1]
                                 for e in filho["examples"]],
                    "obsoleto": filho.get("warningMessage"),
                    "tituloAviso": filho.get("warningTitle"),
                }
            anda(filho, novo)

    anda(dados, [])
    return por_id


def carregar_scrape():
    por_url = {}
    for arq in sorted(glob.glob(os.path.join(FONTE, "scrape", "c*.json"))):
        for no in json.load(open(arq, encoding="utf-8")):
            if no.get("url") and no["url"] != "__pad__":
                por_url[no["url"]] = no
    return por_url


RE_ENFEITE = re.compile(
    r"<link rel=\"stylesheet\"[^>]*>|<script src=\"[^\"]*core-init\.js\"></script>"
    r"|<style>body\{padding:1rem;\}</style>"
)


def limpar_exemplo(html):
    """Tira do exemplo as folhas de estilo que o site oficial injeta."""
    return RE_ENFEITE.sub("", html).strip()


def legivel(caminho, cid):
    """Transforma o nome do arquivo de exemplo num titulo decente."""
    if not caminho:
        return ""
    nome = re.sub(r"^" + re.escape(cid) + r"[-_]?", "", caminho)
    nome = nome.replace("-", " ").replace("_", " ").strip()
    return nome[:1].upper() + nome[1:] if nome else ""


def colher_bibliotecas(html):
    """Diz de que o exemplo precisa alem do core: font awesome, script de init."""
    precisa = []
    if "font-awesome" in html or 'class="fa' in html or "fas fa-" in html:
        precisa.append("fontawesome")
    if "core-init.js" in html:
        precisa.append("core-init")
    return precisa


# -------------------------------------------------------------- fonte: React

RE_INTERFACE = re.compile(
    r"export\s+interface\s+(Br\w+Props)\s+extends[^{]*\{(.*?)\n\}", re.S)
RE_PROP = re.compile(
    r"/\*\*(.*?)\*/\s*\n\s*(\w+)\??:\s*([^;]+);", re.S)


def props_react(nome_componente):
    base = os.path.join(FONTE, "react", "src", "components", nome_componente)
    indice = os.path.join(base, "index.tsx")
    if not os.path.exists(indice):
        return None
    texto = ler(indice)
    m = RE_INTERFACE.search(texto)
    if not m:
        return None
    props = []
    for doc, nome, tipo in RE_PROP.findall(m.group(2)):
        descricao = " ".join(
            l.strip().lstrip("*").strip() for l in doc.strip().split("\n")
        ).strip()
        padrao = ""
        md = re.search(r"@default\s+(\S+)", descricao)
        if md:
            padrao = md.group(1)
            descricao = descricao[: md.start()].strip()
        props.append({
            "nome": nome,
            "tipo": tipo.strip(),
            "padrao": padrao,
            "descricao": descricao,
        })
    return {"interface": m.group(1), "props": props}


def exemplos_react(nome_componente):
    base = os.path.join(FONTE, "react", "src", "components", nome_componente)
    historias = os.path.join(base, "stories.tsx")
    if not os.path.exists(historias):
        return None
    return ler(historias).strip()


# ------------------------------------------------- fonte: Web Components

def carregar_wc():
    pasta = glob.glob(os.path.join(FONTE, "npm", "webcomponents-*", "cem",
                                   "custom-elements.json"))
    if not pasta:
        return {}
    dados = json.load(open(pasta[0], encoding="utf-8"))
    por_tag = {}
    for modulo in dados.get("modules", []):
        for dec in modulo.get("declarations", []):
            tag = dec.get("tagName")
            if not tag:
                continue
            por_tag[tag] = {
                "tag": tag,
                "descricao": (dec.get("description") or "").strip(),
                "atributos": [
                    {"nome": a.get("name", ""),
                     "tipo": (a.get("type") or {}).get("text", ""),
                     "padrao": a.get("default", ""),
                     "descricao": (a.get("description") or "").strip()}
                    for a in dec.get("attributes", [])
                ],
                "slots": [
                    {"nome": s.get("name") or "(padrao)",
                     "descricao": (s.get("description") or "").strip()}
                    for s in dec.get("slots", [])
                ],
                "eventos": [
                    {"nome": e.get("name", ""),
                     "descricao": (e.get("description") or "").strip()}
                    for e in dec.get("events", [])
                ],
            }
    return por_tag


def wc_do_componente(cid, por_tag):
    principal = EXCECOES_WC.get(cid, "br-" + cid)
    if principal not in por_tag:
        return None
    familia = [t for t in por_tag
               if t == principal or t.startswith(principal + "-")]
    return {
        "principal": por_tag[principal],
        "familia": [por_tag[t] for t in sorted(familia) if t != principal],
    }


# ------------------------------------------------------------------ tokens

RE_VAR = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;}]+)[;}]", re.I)


def extrair_tokens():
    """Le as variaveis dos dois nucleos oficiais.

    A versao 4 renomeou tudo para o prefixo --br-. Os componentes e os exemplos
    ainda rodam com a 3.7.0, entao as duas listas convivem, cada uma marcada.
    """
    saida = []
    versoes = []
    for caminho in sorted(glob.glob(os.path.join(FONTE, "npm", "core-*", "dist", "core.css"))):
        versao = re.search(r"core-([\d.\w-]+)", caminho).group(1)
        versoes.append(versao)
        css = ler(caminho)
        vistos = {}
        for nome, valor in RE_VAR.findall(css):
            valor = valor.strip()
            if nome not in vistos and not valor.startswith("var(--undefined"):
                vistos[nome] = valor
        for nome, valor in sorted(vistos.items()):
            saida.append({"nome": nome, "valor": valor,
                          "grupo": grupo_do_token(nome), "versao": versao})
    return saida, versoes


def grupo_do_token(nome):
    corpo = nome.lstrip("-")
    if corpo.startswith("br-"):
        corpo = corpo[3:]
    cores = ("color", "blue", "green", "red", "yellow", "gray", "orange",
             "violet", "indigo", "magenta", "cyan", "pure", "gold", "mint",
             "background", "text-color")
    if corpo.startswith(cores):
        return "cor"
    if corpo.startswith(("font", "text", "typography")):
        return "tipografia"
    if corpo.startswith(("spacing", "padding", "margin", "gap")):
        return "espacamento"
    if corpo.startswith(("surface", "border", "radius", "rounder", "opacity")):
        return "superficie"
    if corpo.startswith(("shadow", "layer", "z-index", "elevation")):
        return "elevacao"
    if corpo.startswith(("animation", "duration", "easing", "motion")):
        return "movimento"
    if corpo.startswith("grid"):
        return "grid"
    if corpo.startswith(("interactive", "state", "focus", "hover")):
        return "estado"
    if corpo.startswith(("icon", "avatar", "button", "card", "input", "menu",
                         "tag", "table", "modal", "tab", "step", "list",
                         "header", "footer", "message", "upload", "wizard",
                         "loading", "tooltip", "select", "switch", "radio",
                         "checkbox", "breadcrumb", "pagination", "divider",
                         "carousel", "cookiebar", "notification", "scrim",
                         "signin", "skiplink", "textarea", "item", "magic")):
        return "componente"
    return "outros"


# -------------------------------------------------------------------- monta

COMPONENTES_ORDEM = [
    "accordion", "avatar", "breadcrumb", "button", "card", "carousel",
    "checkbox", "cookiebar", "datetimepicker", "divider", "footer", "header",
    "input", "item", "list", "loading", "magicbutton", "menu", "message",
    "modal", "notification", "pagination", "radio", "scrim", "select",
    "signin", "skiplink", "slider", "step", "switch", "tab", "table", "tag",
    "textarea", "tooltip", "upload", "wizard",
]

FUNDAMENTOS_ORDEM = [
    "cores", "tipografia", "espacamento", "grid", "superficie", "elevacao",
    "iconografia", "movimento",
]

UTILITARIOS_ORDEM = ["accordion", "checkgroup", "collapse", "dropdown", "scrim", "tooltip"]

PADROES_ORDEM = [
    ("base", "padroes/design/base"),
    ("navegacao", "padroes/design/navegacao"),
    ("formulario", "padroes/design/formulario"),
    ("erro", "padroes/design/erro"),
    ("emptystates", "padroes/design/emptystates"),
    ("onboarding", "padroes/design/onboarding"),
    ("ajuda-comunicacao", "padroes/design/ajuda-comunicacao"),
    ("densidade", "padroes/design/densidade"),
    ("collapse", "padroes/design/collapse"),
    ("dropdown", "padroes/design/dropdown"),
    ("contentoverflow", "padroes/design/contentoverflow"),
    ("grafico", "padroes/design/grafico"),
    ("tema", "padroes/tema"),
    ("principios-writing", "padroes/writing/principios-writing"),
    ("microcopy", "padroes/writing/microcopy"),
]

UTIL_CSS_ORDEM = [
    "cores", "tipografia", "textos", "espacamento", "grid", "flexbox",
    "display", "bordas", "arredondamento", "elevacao", "movimento", "overflow",
]


def nome_react(cid):
    if cid in EXCECOES_REACT:
        return EXCECOES_REACT[cid]
    return "Br" + cid.capitalize()


def montar():
    scrape = carregar_scrape()
    config_site = carregar_config_site()
    wc = carregar_wc()
    tokens, versoes_core = extrair_tokens()

    if os.path.isdir(DADOS):
        shutil.rmtree(DADOS)
    if os.path.isdir(TRECHOS):
        shutil.rmtree(TRECHOS)

    indice = {
        "meta": {
            "geradoEm": date.today().isoformat(),
            "versaoBase": "4 (pre-lancamento)",
            "versaoFallback": "3",
            "versaoCore": " e ".join(sorted(versoes_core, reverse=True)),
            "coreQueRenderiza": "3.7.0",
            "notaCore": ("os exemplos renderizam com o core 3.7.0: a versao 4 "
                          "ainda nao publicou o estilo dos componentes"),
        },
        "secoes": [],
    }

    faltas = []

    def monta_item(cid, tipo, url_site, titulo_padrao=None, pasta=None, sufixo=""):
        texto = acesso = None
        origem = {}
        if tipo == "componente":
            texto, acesso, origem = doc_com_fallback(cid)
        elif tipo == "fundamento":
            p4, p3 = achar_fundamento(cid, "v4"), achar_fundamento(cid, "v3")
            if p4:
                texto, origem["conteudo"] = ler(p4), "v4"
            elif p3:
                texto, origem["conteudo"] = ler(p3), "v3"
        elif pasta:
            p4 = achar_md(pasta, cid, "v4", sufixo)
            p3 = achar_md(pasta, cid, "v3", sufixo)
            if p4:
                texto, origem["conteudo"] = ler(p4), "v4"
            elif p3:
                texto, origem["conteudo"] = ler(p3), "v3"

        no = scrape.get(url_site, {})
        cfg = config_site.get(url_site, {})
        rotulos = cfg.get("rotulos") or []
        caminhos = cfg.get("caminhos") or []
        exemplos = []
        ultimo_rotulo = ""
        for i, ex in enumerate(no.get("ex", []), 1):
            html = limpar_exemplo(ex.get("html", ""))
            if not html:
                continue
            rotulo = rotulos[i - 1] if i - 1 < len(rotulos) else None
            caminho = caminhos[i - 1] if i - 1 < len(caminhos) else ""
            escuro = bool(re.search(r"dark-?mode|negative", caminho))
            if rotulo:
                ultimo_rotulo = rotulo
                titulo = rotulo
            elif escuro and ultimo_rotulo:
                titulo = ultimo_rotulo + " · em fundo escuro"
            elif ultimo_rotulo:
                titulo = ultimo_rotulo + " · variação"
            else:
                titulo = legivel(caminho, cid) or f"Exemplo {i}"
            arquivo = f"{cid}-{i:02d}.html"
            escrever(os.path.join(TRECHOS, arquivo), html + "\n")
            exemplos.append({
                "titulo": titulo,
                "arquivo": arquivo,
                "fundo": "escuro" if escuro else "claro",
                "precisa": colher_bibliotecas(ex.get("html", "")),
            })

        item = {
            "id": cid,
            "tipo": tipo,
            "titulo": (titulo_do_markdown(texto) if texto else None)
                      or no.get("h1") or titulo_padrao or cid,
            "resumo": resumo_do_markdown(texto) if texto else "",
            "origem": origem,
            "urlOficial": "https://www.gov.br/ds" + url_site.replace("/ds", "", 1),
            "obsoleto": cfg.get("obsoleto"),
            "html": {
                "documentacao": markdown_para_html(
                    texto, tira_titulo=True,
                    tira_resumo=resumo_do_markdown(texto)) if texto else "",
                "acessibilidade": markdown_para_html(acesso) if acesso else "",
                "tabelas": no.get("tables", []),
                "compartilhado": no.get("shared", []),
                "exemplos": exemplos,
            },
        }

        if tipo == "componente":
            rnome = nome_react(cid)
            react = {"componente": rnome} if rnome else None
            if react:
                react["api"] = props_react(rnome)
                react["exemplos"] = exemplos_react(rnome)
                if not react["api"] and not react["exemplos"]:
                    react = None
            item["react"] = react
            item["webcomponent"] = wc_do_componente(cid, wc)

            if not item["html"]["exemplos"]:
                faltas.append(f"{cid}: sem exemplo HTML")
            if not react:
                faltas.append(f"{cid}: sem versao React")
            if not item["webcomponent"]:
                faltas.append(f"{cid}: sem Web Component")
            if cfg.get("obsoleto"):
                faltas.append(f"{cid}: o proprio gov.br desencoraja o uso")
            if origem.get("conteudo") == "v3":
                faltas.append(f"{cid}: texto veio da versao 3")
            if origem.get("aviso"):
                faltas.append(f"{cid}: {origem['aviso']}")

        escrever_json(os.path.join(DADOS, PASTA_TIPO[tipo], cid + ".json"), item)
        return {"id": cid, "titulo": item["titulo"], "resumo": item["resumo"],
                "origem": origem.get("conteudo", ""),
                "nExemplos": len(exemplos)}

    indice["secoes"].append({
        "id": "fundamentos", "titulo": "Fundamentos visuais",
        "itens": [monta_item(c, "fundamento", f"/ds/fundamentos-visuais/{c}")
                  for c in FUNDAMENTOS_ORDEM]})

    indice["secoes"].append({
        "id": "componentes", "titulo": "Componentes",
        "itens": [monta_item(c, "componente", f"/ds/components/{c}")
                  for c in COMPONENTES_ORDEM]})

    indice["secoes"].append({
        "id": "padroes", "titulo": "Padrões e diretrizes",
        "itens": [monta_item(cid, "padrao", f"/ds/{pasta}", pasta=pasta)
                  for cid, pasta in PADROES_ORDEM]})

    indice["secoes"].append({
        "id": "utilitarios-css", "titulo": "Utilitários CSS",
        "itens": [monta_item(c, "utilitario-css", f"/ds/utilitarios/css/{c}",
                             pasta=f"utilitarios/css/{c}")
                  for c in UTIL_CSS_ORDEM]})

    indice["secoes"].append({
        "id": "utilitarios", "titulo": "Utilitários JS",
        "itens": [monta_item(c, "utilitario", f"/ds/utilitarios/js/{c}",
                             pasta=f"utilitarios/js/{c}", sufixo="-dev")
                  for c in UTILITARIOS_ORDEM]})

    indice["secoes"].append({
        "id": "templates", "titulo": "Templates",
        "itens": [monta_item("base", "template", "/ds/templates/base", "Template Base",
                             pasta="padroes/design/base")]})

    indice["secoes"].append({
        "id": "acessibilidade", "titulo": "Acessibilidade",
        "itens": [monta_item("acessibilidade", "acessibilidade-geral",
                             "/ds/acessibilidade", "Acessibilidade",
                             pasta="acessibilidade")]})

    indice["meta"]["contagens"] = {
        s["id"]: len(s["itens"]) for s in indice["secoes"]
    }
    indice["meta"]["totalExemplos"] = sum(
        i["nExemplos"] for s in indice["secoes"] for i in s["itens"])
    indice["meta"]["totalTokens"] = len(tokens)

    escrever_json(os.path.join(DADOS, "indice.json"), indice)
    escrever_json(os.path.join(DADOS, "tokens.json"),
                  {"versoes": sorted(set(t["versao"] for t in tokens), reverse=True),
                   "nota": ("a versao 4 renomeou as variaveis para o prefixo --br-; "
                            "os componentes ainda rodam com as da 3.7.0"),
                   "tokens": tokens})
    escrever_json(os.path.join(DADOS, "faltando.json"), {"itens": sorted(set(faltas))})

    print(f"gerado em {date.today().isoformat()}")
    for s in indice["secoes"]:
        print(f"  {s['titulo']}: {len(s['itens'])}")
    print(f"  exemplos: {indice['meta']['totalExemplos']}")
    print(f"  variaveis: {len(tokens)} (cores {', '.join(sorted(set(versoes_core)))})")
    print(f"  pontos de atencao: {len(set(faltas))}")


if __name__ == "__main__":
    montar()
