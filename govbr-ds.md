---
name: govbr-ds
description: Design System oficial do governo federal brasileiro (Padrão Digital de Governo). Use ao criar ou revisar qualquer tela de produto público.
---

# GovBR Design System — guia para assistentes de código

O Padrão Digital de Governo é o design system oficial do governo federal brasileiro.
Aplicação de governo **precisa** estar adequada a ele: não é recomendação, é padrão mínimo.

Tudo neste guia é do padrão oficial. Nada aqui é dedução ou preferência da YouX.
Quando uma regra vem da versão 3 porque a versão 4 ainda não publicou aquela parte, está dito.

**Documentação completa:** https://paulofga86.github.io/govbr-design-system/
**Norma oficial:** https://www.gov.br/ds/

## 0. Qual versão usar

| O que | Versão | Observação |
|---|---|---|
| Estilo dos componentes | 3.7.0 | é a que está em produção nos serviços do governo |
| Texto, diretrizes e padrões | 4 (pré-lançamento) | com a 3 tapando o que a 4 ainda não publicou |
| React | 2.15.1 | pacote `@govbr-ds/react-components` |
| Web Components | 2.7.0 | pacote `@govbr-ds/webcomponents` |
| UI Kit do Figma | 3.5.1 | no Figma Community |

**Não use o núcleo da versão 4 em projeto que vai para o ar.** Ele publica só os fundamentos:
as classes dos componentes ainda não existem lá. A versão 4 também renomeou todas as variáveis
para o prefixo `--br-`. Em projeto real, use as variáveis da 3.7.0.

## 1. Instalar

```html
<link rel="stylesheet" href="https://paulofga86.github.io/govbr-design-system/ds/fonts/rawline.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@govbr-ds/core@3.7.0/dist/core.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css">
<script src="https://cdn.jsdelivr.net/npm/@govbr-ds/core@3.7.0/dist/core-init.min.js"></script>
```

O núcleo não embute a fonte. A Rawline fica publicada nesta documentação, no endereço acima;
em projeto que vai para produção, copie os arquivos para o próprio projeto em vez de apontar
para cá.

Pelo gerenciador de pacotes:

```
npm install @govbr-ds/core@3.7.0
```

React: `npm install @govbr-ds/react-components`.
Web Components: `npm install @govbr-ds/webcomponents`.

A fonte do padrão é a **Rawline**. Os ícones são **Font Awesome**.

## 2. Regras que não mudam

Todas saem da documentação oficial: do padrão mínimo, das diretrizes de acessibilidade e das
páginas de cada componente.

1. **A marca do gov.br vem antes e acima da marca do produto.** O cabeçalho oficial carrega a
   assinatura do governo; o nome do sistema vem depois dela.
2. **Nenhum valor de cor, tamanho ou espaço escrito na mão.** Use as variáveis do núcleo.
3. **Cor nunca anda sozinha.** Estado e erro sempre acompanhados de texto ou ícone.
4. **Todo campo tem rótulo.** Visível, ou escondido só para leitor de tela. Placeholder não é rótulo.
5. **Rótulo de botão: uma ou duas palavras, verbo no infinitivo.** "Entrar", "Cancelar", "Anexar".
   Três palavras só quando for inevitável. Nunca truncar.
6. **Tag não usa verbo.** Substantivo ou adjetivo.
7. **Ícone decorativo leva `aria-hidden="true"`.** Ícone que carrega a informação sozinho
   (botão circular, por exemplo) precisa de `aria-label` ou `title`.
8. **Área mínima de toque de 44px** em dispositivo móvel.
9. **O estado de foco nunca é removido.** É ele que guia quem navega por teclado.
10. **Atalho de pular para o conteúdo (`skip link`) em toda página.** É componente do padrão.
11. **Marcação semântica antes de classe.** Botão é `<button>`, não `<div>` com classe.
12. **WCAG 2.1 nível AA é o piso.** Está na lei (Estatuto da Pessoa com Deficiência, art. 63).

## 3. Fundamentos

### Cores institucionais

| Variável (3.7.0) | Valor | Onde usa |
|---|---|---|
| `--blue-warm-vivid-70` | #1351B4 | cor principal do governo, ação primária, links |
| `--blue-warm-vivid-80` | #0C326F | fundo escuro, hover do primário |
| `--blue-warm-vivid-90` | #071D41 | cabeçalho escuro, faixas |
| `--green-cool-vivid-50` | #168821 | sucesso |
| `--yellow-vivid-20` | #FFCD07 | atenção, e o foco do teclado |
| `--red-vivid-50` | #E52207 | erro, perigo |
| `--blue-warm-vivid-60` | #155BCB | informação |

### Espaçamento

A escala é múltipla de 8px: `--spacing-scale-base` (8px), `2x` (16px), `3x` (24px), `4x` (32px),
`5x` (40px), e assim por diante. As classes utilitárias seguem o mesmo nome: `p-2x`, `mt-3x`,
`mx-base`.

### Grid

Quebras de tela: `sm` 576px, `md` 992px, `lg` 1280px, `xl` 1600px.
Colunas com `col`, `col-sm-4`, `col-md-6`. Container com `container-fluid` ou `container`.

### Superfície

Bordas `border-solid-sm|md|lg` e `border-dashed-*`. Cantos `rounder-none|sm|md|lg|pill`.
Opacidade `opacity-none|xs|sm|md|lg|xl|default`.

### Elevação

Sombras `shadow-sm|md|lg|xl` e as versões internas `-inset`. Camadas `layer-0` a `layer-4`.

### Movimento

Durações: muito rápido 0,10s · rápido 0,30s · moderado 0,50s · lento 0,80s · muito lento 1s.
Atenuações: `--animation-ease`, `-ease-in`, `-ease-out`, `-ease-in-out`, `-ease-linear`.

## 4. Componentes

37 componentes oficiais. Todos seguem o mesmo padrão de classe: `br-<nome>`.

```html
<button class="br-button primary" type="button">Entrar</button>
<button class="br-button secondary" type="button">Cancelar</button>
<button class="br-button circle" type="button" aria-label="Buscar">
  <i class="fas fa-search" aria-hidden="true"></i>
</button>
```

Ênfase: `primary`, `secondary`, nenhuma (terciário).
Tipo: `circle`, `block`.
Densidade: `large`, `small`.
Fundo escuro: `dark-mode`.

Lista completa: accordion, avatar, breadcrumb, button, card, carousel, checkbox, cookiebar,
datetimepicker, divider, footer, header, input, item, list, loading, magicbutton, menu, message,
modal, notification, pagination, radio, scrim, select, signin, skiplink, slider, step, switch,
tab, table, tag, textarea, tooltip, upload, wizard.

**Dois componentes o próprio gov.br desencoraja:** `accordion` (use o utilitário JS Collapse com
o padrão de design Collapse) e `tooltip` (use o utilitário JS Tooltip).

Cada componente, com exemplo rodando, propriedades, React, Web Component e acessibilidade:
https://paulofga86.github.io/govbr-design-system/#/componentes

## 5. Padrões de tela

O padrão oficial não documenta só peça solta. Documenta também como montar a tela:

- **Base** — a estrutura mínima de uma página de governo.
- **Navegação** — menu, breadcrumb, abas: quando usar cada um.
- **Formulário** — agrupamento, ordem, validação, botões.
- **Erro** — como a aplicação comunica que algo falhou.
- **Tela vazia** — o que mostrar quando não há dado.
- **Onboarding** — primeira visita.
- **Densidade** — quando apertar a interface.
- **Tema** — claro, escuro e a marca do órgão.
- **Microcopy e princípios de escrita** — o texto da interface.

https://paulofga86.github.io/govbr-design-system/#/padroes

## 6. Escrita de interface

Da página oficial de *microcopy*:

- Rótulo de ação: curto, objetivo, claro. Duas palavras no máximo.
- Nunca truncar rótulo.
- Tag não leva verbo.
- O texto guia e incentiva; não decora.

## 7. Acessibilidade

Não é etapa final, é requisito legal. WCAG 2.1, nível AA.

Os quatro princípios: perceptível, operável, compreensível, robusto.

Cada componente tem a própria página de acessibilidade na documentação, com as recomendações de
navegação por teclado, de estilo e de código. Consulte antes de entregar.

## 8. Antes de entregar

- Navegou a tela inteira só com teclado?
- Todo campo tem rótulo e toda mensagem de erro diz o que fazer?
- Nenhum valor escrito na mão no lugar da variável?
- Testou em tela estreita? Tabela e abas mudam de comportamento ali.
- A marca do gov.br está presente e na hierarquia certa?
- Conferiu a página de acessibilidade do componente que você usou?

## 9. O que esta documentação não tem

- **Imagens e diagramas dos componentes.** Ficam no site oficial; cada página tem o link.
- **Os arquivos de design.** O governo publica em Adobe XD, e o UI Kit no Figma Community.
- **A versão 4 dos componentes.** Ainda não existe: o núcleo 4 publica só fundamentos.

Relatório completo do que falta:
https://paulofga86.github.io/govbr-design-system/#/faltando
