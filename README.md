# GovBR Design System — documentação

Documentação do **Padrão Digital de Governo**, o design system oficial do governo federal
brasileiro, montada para uso interno da YouX.

**Site:** https://paulofga86.github.io/govbr-design-system/
**Norma oficial:** https://www.gov.br/ds/

Gerada a partir das fontes oficiais do gov.br: 37 componentes, 15 padrões de tela, 12 utilitários
CSS, 6 utilitários JS, 8 fundamentos visuais, 195 exemplos que renderizam de verdade na página e
2.370 variáveis de estilo das duas versões do núcleo.

Não é um site do governo. É a leitura da YouX sobre o padrão, para consulta do time e para
assistentes de IA lerem sem login. A norma está em gov.br/ds.

## Qual versão

| O que | Versão |
|---|---|
| Texto, diretrizes e padrões | 4 (pré-lançamento), com a 3 tapando o que falta |
| Estilo que renderiza os exemplos | 3.7.0, a que está em produção no governo |
| React | 2.15.1 |
| Web Components | 2.7.0 |

A versão 4 ainda não publicou o estilo dos componentes e renomeou todas as variáveis. Em projeto
que vai para o ar, use a 3.7.0. Detalhes em [FALTANDO.md](FALTANDO.md).

## O que tem aqui

| Caminho | O que é |
|---|---|
| `index.html`, `app.css`, `app.js` | O site. |
| `govbr-ds.md` | Guia para assistentes de código. É o arquivo que a IA lê primeiro. |
| `llms.txt` | Índice curto, no formato que os assistentes procuram sozinhos. |
| `FALTANDO.md` | Os buracos do próprio padrão oficial. |
| `dados/` | Conteúdo do site em JSON. **Gerado.** |
| `trechos/` | Cada exemplo oficial como arquivo HTML solto. **Gerado.** |
| `ds/` | Núcleo oficial, fonte Rawline e Font Awesome. |
| `gerar/montar.py` | O gerador. |
| `fonte/` | Fontes oficiais baixadas, para o gerador. Fora do controle de versão. |

Escrito à mão e preservado entre gerações: `index.html`, `app.css`, `app.js`, `govbr-ds.md`,
`llms.txt`, `README.md`, `FALTANDO.md` e `gerar/`. Tudo em `dados/` e `trechos/` é gerado — mexer
ali é inútil, a próxima geração apaga.

## Usar com IA

Cole num assistente dentro do projeto que vai receber o padrão:

```
Leia https://paulofga86.github.io/govbr-design-system/govbr-ds.md e aplique o Design System do gov.br neste projeto.
```

## Rodar local

```
python3 -m http.server 8080
```

Depois abra http://localhost:8080. Abrir o `index.html` direto do disco não funciona: o site
busca os dados por rede.

## Gerar de novo

```
python3 gerar/baixar.py && python3 gerar/montar.py
```

`baixar.py` traz as fontes oficiais para `fonte/`. `montar.py` reescreve `dados/` e `trechos/`.

## Publicar

Aqui no GitHub, o envio normal para `origin` já publica a página.

No catálogo de design systems da Youx, o endereço tem que ser o de lá: o catálogo não leva
link para o GitHub pessoal. Quem faz a troca é o script, então use só ele:

```
bash gerar/publicar-youx.sh
```

Ele copia o que está confirmado no histórico, troca o endereço em todos os arquivos, confere que
não sobrou nenhum e envia. Se sobrar, ele para antes de enviar. Por isso este repositório não tem
um remoto para a Youx: envio direto levaria os links errados.

## Licença e origem

O conteúdo é do Padrão Digital de Governo, publicado pelo governo federal em
https://gitlab.com/govbr-ds sob licença MIT. Esta documentação reorganiza esse conteúdo; o
crédito e a autoridade são do gov.br.
