#!/usr/bin/env python3
"""Baixa as fontes oficiais do gov.br para a pasta fonte/.

Tudo que este script traz vem de repositorio ou pacote publico do governo.
Depois dele, rode gerar/montar.py.

O que NAO e baixado aqui: fonte/scrape/, os exemplos lidos da parte interativa
do site oficial. Aquilo so sai de um navegador de verdade, entao fica versionado
no repositorio. Veja gerar/LEIAME-scrape.md.
"""
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "fonte")

REPO_DOCS = "https://gitlab.com/govbr-ds/govbr-ds.git"
REPO_REACT = "https://gitlab.com/govbr-ds/bibliotecas/react-components.git"
RAMO_V4 = "main"
RAMO_V3 = "feat/docs-multiversao-v3"

PACOTES = [
    ("core", "3.7.0"),
    ("core", "4.0.0-next.11"),
    ("webcomponents", "2.7.0"),
]

CONFIG_SITE = "https://www.gov.br/ds/assets/config.json"


def roda(*args, **kw):
    print("  $", " ".join(args))
    subprocess.run(args, check=True, **kw)


def clona_docs(ramo, destino):
    """Traz so os .md: as imagens oficiais somam 66 MB e ficam no site do governo."""
    alvo = os.path.join(FONTE, destino)
    if os.path.isdir(alvo):
        shutil.rmtree(alvo)
    with tempfile.TemporaryDirectory() as tmp:
        roda("git", "clone", "--quiet", "--depth", "1", "--filter=blob:none",
             "--branch", ramo, REPO_DOCS, tmp)
        for pasta, _, arquivos in os.walk(os.path.join(tmp, "ds")):
            for arq in arquivos:
                if not arq.endswith(".md"):
                    continue
                origem = os.path.join(pasta, arq)
                relativo = os.path.relpath(origem, tmp)
                final = os.path.join(alvo, relativo)
                os.makedirs(os.path.dirname(final), exist_ok=True)
                shutil.copy2(origem, final)
    print(f"  {destino}: {soma_md(alvo)} arquivos de texto")


def soma_md(pasta):
    return sum(1 for _, _, a in os.walk(pasta) for x in a if x.endswith(".md"))


def clona_react():
    alvo = os.path.join(FONTE, "react")
    if os.path.isdir(alvo):
        shutil.rmtree(alvo)
    with tempfile.TemporaryDirectory() as tmp:
        roda("git", "clone", "--quiet", "--depth", "1", REPO_REACT, tmp)
        os.makedirs(os.path.join(alvo, "src"), exist_ok=True)
        shutil.copytree(os.path.join(tmp, "src", "components"),
                        os.path.join(alvo, "src", "components"))
    print("  react: componentes copiados")


def baixa_pacote(nome, versao):
    url = f"https://registry.npmjs.org/@govbr-ds/{nome}/-/{nome}-{versao}.tgz"
    alvo = os.path.join(FONTE, "npm", f"{nome}-{versao}")
    if os.path.isdir(alvo):
        shutil.rmtree(alvo)
    os.makedirs(alvo, exist_ok=True)
    print(f"  {nome}@{versao}")
    with tempfile.NamedTemporaryFile(suffix=".tgz", delete=False) as tmp:
        with urllib.request.urlopen(url, timeout=120) as r:
            shutil.copyfileobj(r, tmp)
        caminho = tmp.name
    with tarfile.open(caminho) as tar:
        for membro in tar.getmembers():
            partes = membro.name.split("/", 1)
            if len(partes) < 2:
                continue
            membro.name = partes[1]
            if not guarda(nome, membro.name):
                continue
            tar.extract(membro, alvo, filter="data")
    os.unlink(caminho)


def guarda(pacote, caminho):
    """So o que o gerador le: o CSS do nucleo e o manifesto dos Web Components."""
    if pacote == "core":
        return caminho in ("dist/core.css", "dist/core.min.css",
                           "dist/core-init.min.js", "package.json")
    if pacote == "webcomponents":
        return caminho.startswith("cem/") or caminho == "package.json"
    return True


def baixa_config_site():
    destino = os.path.join(FONTE, "site-config.json")
    with urllib.request.urlopen(CONFIG_SITE, timeout=60) as r:
        dados = r.read()
    with open(destino, "wb") as f:
        f.write(dados)
    print(f"  site-config.json: {len(dados) // 1024} KB")


def principal():
    os.makedirs(FONTE, exist_ok=True)
    print("documentacao oficial (versao 4, ramo main)")
    clona_docs(RAMO_V4, "docs-v4")
    print("documentacao oficial (versao 3)")
    clona_docs(RAMO_V3, "docs-v3")
    print("componentes React oficiais")
    clona_react()
    print("pacotes publicados")
    for nome, versao in PACOTES:
        baixa_pacote(nome, versao)
    print("indice do site oficial")
    baixa_config_site()

    if not os.path.isdir(os.path.join(FONTE, "scrape")):
        print("\nATENCAO: fonte/scrape/ nao existe. Os exemplos nao serao gerados.")
        print("Ela e versionada no repositorio; veja gerar/LEIAME-scrape.md.")
        return 1
    print("\npronto. agora: python3 gerar/montar.py")
    return 0


if __name__ == "__main__":
    sys.exit(principal())
