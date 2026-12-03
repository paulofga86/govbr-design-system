# O que falta no padrão oficial

Levantado em 03/12/2026, ao gerar esta documentação a partir das fontes oficiais do gov.br.
Não é crítica: é o mapa dos buracos que você vai encontrar ao usar o padrão hoje.

## O maior: a versão 4 ainda não tem componentes

O núcleo da versão 4 (`@govbr-ds/core@4.0.0-next.11`) publica **só os fundamentos**. Nenhuma
classe de componente existe lá. Quem instalar a versão 4 esperando `br-button` não encontra.

Efeito prático: a base desta documentação é a versão 4, mas tudo que renderiza usa o núcleo
3.7.0. Projeto que vai para o ar continua na 3.7.0.

## A versão 4 renomeou todas as variáveis, sem mapa de migração

A versão 3 usa `--blue-warm-vivid-70`. A versão 4 usa o prefixo `--br-`. Não há tabela oficial
dizendo qual virou qual. Quem migrar vai ter que comparar na mão.

As duas listas estão publicadas aqui, lado a lado, com um botão para trocar de versão.

## Os arquivos de design são Adobe XD

O repositório de componentes do governo guarda cada peça como `.xd`. O UI Kit no Figma existe,
mas é uma publicação separada (versão 3.5.1 no Figma Community) e não acompanha o repositório.
Quem trabalha em Figma não tem fonte da verdade versionada.

## O código do núcleo é fechado

O repositório da biblioteca não é público. O que é aberto é a documentação e os artefatos
publicados. Por isso as propriedades de cada componente vêm da documentação e do manifesto dos
Web Components, não do código-fonte.

## Dois componentes foram desencorajados sem substituto direto

- **Accordion** — o gov.br recomenda o utilitário JS Collapse com o padrão de design Collapse.
- **Tooltip** — o gov.br recomenda o utilitário JS Tooltip.

Nos dois casos, quem já usava o componente precisa reescrever a marcação, e a documentação do
componente antigo continua no ar.

## Buracos por tecnologia

| Componente | HTML | React | Web Component |
|---|---|---|---|
| cookiebar | sim | **não** | sim |
| scrim | sim | **não** | sim |
| signin | sim | **não** | sim |
| step | sim | **não** | sim |
| accordion | sim | sim | **não** |
| slider | **sem exemplo publicado** | sim | sim |

O React é a biblioteca mais atrás: quatro componentes do padrão não existem lá.

## O que a documentação oficial não publica

- **Variável de raio de canto por componente.** Existem as variáveis gerais de superfície
  (`--surface-rounder-*`), mas vários componentes trazem o valor escrito na folha de estilo.
- **Modo escuro como tema completo.** Existe a classe `dark-mode` em componentes isolados e um
  padrão de tema, mas não um conjunto de variáveis de tema escuro pronto.
- **Imagens em formato aberto.** As ilustrações e diagramas das páginas estão no repositório,
  mas presos à estrutura do site oficial.

## O que esta documentação deixou de fora de propósito

- **As imagens e diagramas das páginas oficiais.** São 1.924 arquivos, 66 MB. Cada página daqui
  leva ao original no gov.br, onde elas estão.
- **A camada GOV.BR YouX.** Esta documentação é do padrão oficial puro, sem mistura. A camada
  da YouX é outro documento.
