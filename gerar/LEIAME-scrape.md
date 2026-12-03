# Por que fonte/scrape/ fica versionada

Os 195 exemplos de código do gov.br não estão em nenhum repositório aberto. O site oficial
monta cada exemplo dentro de uma moldura isolada, pelo próprio JavaScript da página, e o
conteúdo não é servido como arquivo. Nenhum download resolve: só um navegador de verdade,
rodando a página, consegue ler.

Por isso esses arquivos são colhidos uma vez e guardados aqui, em vez de baixados a cada geração.

## Como refazer, quando o gov.br publicar mudança

Abra https://www.gov.br/ds num navegador controlado por automação e, para cada endereço da
lista abaixo, espere a página montar e leia:

- o `srcdoc` de cada `iframe` dentro de `.br-code-iframe` — é o exemplo;
- os blocos `pre.language-css` e `pre.language-javascript` — é o código compartilhado;
- cada `table`, junto com o `h2`/`h3` acima dela — são as propriedades.

Grave um arquivo `cXX.json` por lote, no formato:

```json
[{"url": "/ds/components/button", "h1": "Button (Botão)",
  "ex": [{"label": "", "html": "..."}],
  "shared": [{"lang": "css", "code": "..."}],
  "tables": [{"h2": "Como usar", "h3": "", "rows": [["Atributo", "Tipo"]]}]}]
```

Os endereços estão em `fonte/site-config.json`, que `gerar/baixar.py` traz: todo nó com a chave
`examples` tem página com exemplo. Hoje são 51 páginas.

Os rótulos dos exemplos **não** precisam ser lidos da tela: `montar.py` pega do
`site-config.json`.
