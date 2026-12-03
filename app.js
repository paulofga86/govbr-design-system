/* GovBR Design System — documentação. Roteador por hash, dados em JSON,
   exemplos oficiais renderizados em moldura isolada. */

const $ = (s, r = document) => r.querySelector(s);
const cache = new Map();
let INDICE = null;

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
}[c]));

const PASTA = {
  componente: "componentes", fundamento: "fundamentos", padrao: "padroes",
  utilitario: "utilitarios", "utilitario-css": "utilitarios-css",
  template: "templates", "acessibilidade-geral": "acessibilidade",
};

const TIPO_DA_SECAO = {
  fundamentos: "fundamento", componentes: "componente", padroes: "padrao",
  utilitarios: "utilitario", "utilitarios-css": "utilitario-css",
  templates: "template", acessibilidade: "acessibilidade-geral",
};

const NOME_DA_SECAO = {
  fundamento: "Fundamentos visuais", componente: "Componentes",
  padrao: "Padrões e diretrizes", utilitario: "Utilitários JS",
  "utilitario-css": "Utilitários CSS", template: "Templates",
  "acessibilidade-geral": "Acessibilidade",
};

async function pegar(url) {
  if (cache.has(url)) return cache.get(url);
  const p = fetch(url).then((r) => {
    if (!r.ok) throw new Error(url + " respondeu " + r.status);
    return url.endsWith(".json") ? r.json() : r.text();
  });
  cache.set(url, p);
  return p;
}

/* ------------------------------------------------------------ moldura */

const BASE_EXEMPLO = (corpo, precisa, fundo) => `<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="ds/fonts/rawline.css">
<link rel="stylesheet" href="ds/govbr-ds/core.min.css">
${precisa.includes("fontawesome") ? '<link rel="stylesheet" href="ds/fontawesome/all.min.css">' : ""}
<style>body{margin:0;padding:20px;font-family:Rawline,sans-serif;
background:${fundo === "escuro" ? "#071d41" : "#fff"};}</style>
</head><body>
${corpo}
<script src="ds/govbr-ds/core-init.min.js"><\/script>
<script>
  const avisa = () => parent.postMessage(
    {alturaDe: window.name, altura: document.documentElement.scrollHeight}, "*");
  window.addEventListener("load", avisa);
  new ResizeObserver(avisa).observe(document.documentElement);
<\/script>
</body></html>`;

window.addEventListener("message", (e) => {
  const d = e.data || {};
  if (!d.alturaDe) return;
  const f = document.getElementsByName(d.alturaDe)[0];
  if (f) f.style.height = Math.max(90, Math.min(d.altura + 8, 1400)) + "px";
});

let nMoldura = 0;

async function montaExemplo(ex) {
  const id = "moldura-" + (++nMoldura);
  const bloco = document.createElement("div");
  bloco.className = "exemplo";
  bloco.innerHTML = `
    <div class="exemplo-topo">
      <b>${esc(ex.titulo)}</b>
      <div class="exemplo-acoes">
        <button class="bt-mini" type="button" data-acao="codigo" aria-pressed="false">Ver HTML</button>
        <button class="bt-mini" type="button" data-acao="copiar">Copiar</button>
      </div>
    </div>
    <iframe name="${id}" title="Exemplo: ${esc(ex.titulo)}" loading="lazy" style="height:120px"></iframe>
    <pre hidden><code></code></pre>`;

  const corpo = await pegar("trechos/" + ex.arquivo);
  const moldura = bloco.querySelector("iframe");
  moldura.srcdoc = BASE_EXEMPLO(corpo, ex.precisa || [], ex.fundo);
  bloco.querySelector("code").textContent = corpo.trim();

  bloco.querySelector('[data-acao="codigo"]').addEventListener("click", (e) => {
    const pre = bloco.querySelector("pre");
    const aberto = pre.hidden;
    pre.hidden = !aberto;
    e.currentTarget.setAttribute("aria-pressed", String(aberto));
    e.currentTarget.textContent = aberto ? "Esconder HTML" : "Ver HTML";
  });
  bloco.querySelector('[data-acao="copiar"]').addEventListener("click", async (e) => {
    try {
      await navigator.clipboard.writeText(corpo.trim());
      e.currentTarget.textContent = "Copiado";
      setTimeout(() => { e.currentTarget.textContent = "Copiar"; }, 1600);
    } catch { e.currentTarget.textContent = "Não deu"; }
  });
  return bloco;
}

/* -------------------------------------------------------------- peças */

function tabelaHtml(linhas) {
  if (!linhas || !linhas.length) return "";
  const [cab, ...resto] = linhas;
  const th = cab.map((c) => `<th>${esc(c)}</th>`).join("");
  const tr = resto.map((l) => "<tr>" + l.map((c) =>
    `<td>${/^--|^br-|^\.\w/.test(c) ? `<code>${esc(c)}</code>` : esc(c)}</td>`).join("") + "</tr>").join("");
  return `<table><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table>`;
}

function avisoOrigem(item) {
  const o = item.origem || {};
  const partes = [];
  if (o.conteudo === "v3") partes.push("O texto desta página veio da versão 3: a versão 4 ainda não publicou esta parte.");
  if (o.acessibilidade === "v3") partes.push("As recomendações de acessibilidade vieram da versão 3.");
  if (o.aviso) partes.push("Atenção: " + o.aviso + ".");
  if (!partes.length) return "";
  return bloco_aviso("atencao", partes.map((p) => `<p>${esc(p)}</p>`).join(""));
}

function bloco_aviso(tipo, html) {
  const icone = tipo === "perigo"
    ? '<path d="M12 9v4M12 17h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
    : '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>';
  return `<div class="aviso aviso-${tipo}">
    <svg class="aviso-icone" width="18" height="18" viewBox="0 0 24 24" fill="none"
      stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">${icone}</svg>
    <div>${html}</div></div>`;
}

function listaProps(props) {
  if (!props || !props.length) return "<p>O repositório oficial não declara propriedades para este componente.</p>";
  return tabelaHtml([["Propriedade", "Tipo", "Padrão", "O que faz"],
    ...props.map((p) => [p.nome, p.tipo, p.padrao || "—", p.descricao || "—"])]);
}

/* ------------------------------------------------------------ páginas */

async function paginaCapa() {
  const m = INDICE.meta;
  const comp = INDICE.secoes.find((s) => s.id === "componentes");
  const fund = INDICE.secoes.find((s) => s.id === "fundamentos");
  return `
  <div class="pagina">
    <section class="capa-topo">
      <h1>O Padrão Digital de Governo, documentado para quem constrói</h1>
      <p>Fundamentos, componentes e utilitários do Design System do gov.br, com os exemplos
         oficiais funcionando de verdade nesta página. Documentação de uso interno da YouX.</p>
      <div class="numeros">
        <div><b>${m.contagens.componentes}</b><span>componentes</span></div>
        <div><b>${m.totalExemplos}</b><span>exemplos que rodam</span></div>
        <div><b>${m.contagens.fundamentos}</b><span>fundamentos visuais</span></div>
        <div><b>${m.totalTokens}</b><span>variáveis de estilo</span></div>
      </div>
      <div class="capa-acoes">
        <a class="bt bt-primario" href="#/componentes">Ver componentes</a>
        <a class="bt bt-vazado" href="#/ia">Usar com IA</a>
        <a class="bt bt-vazado" href="https://www.gov.br/ds" target="_blank" rel="noopener">Site oficial</a>
      </div>
    </section>

    ${bloco_aviso("atencao", `
      <p><b>Base: versão 4, ainda em pré-lançamento.</b> O texto e as variáveis de estilo vêm da
      versão 4 do gov.br. Onde a versão 4 ainda não publicou alguma coisa, entra a versão 3 —
      e a página diz quando isso acontece.</p>
      <p>Os exemplos renderizam com o estilo da versão ${esc(m.coreQueRenderiza)}, que é a que está
      no ar nos serviços do governo: a versão 4 ainda não publicou o estilo dos componentes.</p>`)}

    <h2>Comece por aqui</h2>
    <div class="grade">
      <a href="#/fundamentos"><b>Fundamentos visuais</b>
        <small>Cor, tipografia, espaçamento, grid, superfície, elevação, ícones e movimento.</small></a>
      <a href="#/componentes"><b>Componentes</b>
        <small>${comp.itens.length} peças com exemplo rodando, HTML, React e Web Component.</small></a>
      <a href="#/tokens"><b>Variáveis de estilo</b>
        <small>${m.totalTokens} variáveis publicadas no núcleo oficial, com valor e grupo.</small></a>
      <a href="#/padroes"><b>Padrões e diretrizes</b>
        <small>Formulário, erro, tela vazia, navegação, densidade, tema e escrita de interface.</small></a>
      <a href="#/acessibilidade/acessibilidade"><b>Acessibilidade</b>
        <small>O que o governo exige de qualquer aplicação pública.</small></a>
      <a href="#/faltando"><b>O que falta</b>
        <small>Onde o padrão oficial tem buraco, e o que isso significa na hora de usar.</small></a>
    </div>

    <h2>Fundamentos</h2>
    <div class="grade">
      ${fund.itens.map((i) => `<a href="#/fundamentos/${i.id}"><b>${esc(i.titulo)}</b>
        <small>${esc((i.resumo || "").slice(0, 110))}</small></a>`).join("")}
    </div>
  </div>`;
}

async function paginaLista(secaoId) {
  const s = INDICE.secoes.find((x) => x.id === secaoId);
  const rota = secaoId;
  return `
  <div class="pagina">
    <p class="trilha">Documentação</p>
    <h1>${esc(s.titulo)}</h1>
    <p class="chamada">${s.itens.length} itens, direto do Padrão Digital de Governo.</p>
    <div class="grade">
      ${s.itens.map((i) => `<a href="#/${rota}/${i.id}">
        <b>${esc(i.titulo)}</b>
        <small>${esc((i.resumo || "").slice(0, 120))}</small>
        <span class="selos">
          ${i.nExemplos ? `<span class="selo">${i.nExemplos} exemplos</span>` : ""}
          ${i.origem === "v3" ? '<span class="selo selo-v3">texto da v3</span>' : ""}
        </span></a>`).join("")}
    </div>
  </div>`;
}

async function paginaItem(tipo, id) {
  const item = await pegar(`dados/${PASTA[tipo]}/${id}.json`);
  const temReact = item.react && (item.react.api || item.react.exemplos);
  const temWc = !!item.webcomponent;
  const temAcess = !!(item.html.acessibilidade);

  const abas = [["visao", "Visão geral"]];
  if (item.html.exemplos.length) abas.push(["exemplos", `Exemplos (${item.html.exemplos.length})`]);
  if (item.html.tabelas.length) abas.push(["props", "Propriedades"]);
  if (temReact) abas.push(["react", "React"]);
  if (temWc) abas.push(["wc", "Web Component"]);
  if (temAcess) abas.push(["acess", "Acessibilidade"]);

  const html = `
  <div class="pagina">
    <p class="trilha">${esc(NOME_DA_SECAO[tipo])}</p>
    <h1>${esc(item.titulo)}</h1>
    <p class="chamada">${esc(item.resumo)}</p>
    ${item.obsoleto ? bloco_aviso("perigo",
      `<p><b>O próprio gov.br desencoraja este componente.</b></p><p>${item.obsoleto}</p>`) : ""}
    ${avisoOrigem(item)}
    <div class="abas" role="tablist">
      ${abas.map(([k, r], n) => `<button role="tab" data-aba="${k}"
        aria-selected="${n === 0}">${esc(r)}</button>`).join("")}
    </div>
    <div class="painel" id="painel"></div>
  </div>`;

  const paineis = {
    visao: () => `<div class="prosa">${item.html.documentacao
      || "<p>A documentação oficial não traz texto para este item.</p>"}
      <p><a href="${item.urlOficial}" target="_blank" rel="noopener">Ver no site oficial do gov.br</a>
      — lá estão as imagens e os diagramas desta página.</p></div>`,
    exemplos: async () => {
      if (!item.html.exemplos.length) return "<p>Sem exemplo publicado para este item.</p>";
      const frag = document.createDocumentFragment();
      for (const ex of item.html.exemplos) frag.appendChild(await montaExemplo(ex));
      if (item.html.compartilhado.length) {
        const d = document.createElement("div");
        d.innerHTML = `<h2>Código compartilhado entre os exemplos</h2>` +
          item.html.compartilhado.map((c) =>
            `<h3>${esc(c.lang.toUpperCase())}</h3><pre><code>${esc(c.code)}</code></pre>`).join("");
        frag.appendChild(d);
      }
      return frag;
    },
    props: () => item.html.tabelas.map((t) =>
      `${t.h3 ? `<h3>${esc(t.h3)}</h3>` : t.h2 ? `<h3>${esc(t.h2)}</h3>` : ""}${tabelaHtml(t.rows)}`).join(""),
    react: () => `
      <p>Pacote oficial <code>@govbr-ds/react-components</code>, componente
         <code>${esc(item.react.componente)}</code>.</p>
      ${listaProps(item.react.api && item.react.api.props)}
      ${item.react.exemplos ? `<h3>Exemplos oficiais do repositório</h3>
        <pre><code>${esc(item.react.exemplos)}</code></pre>` : ""}`,
    wc: () => {
      const p = item.webcomponent.principal;
      const fam = item.webcomponent.familia;
      return `
      <p>Pacote oficial <code>@govbr-ds/webcomponents</code>, etiqueta <code>&lt;${esc(p.tag)}&gt;</code>.</p>
      ${p.descricao ? `<p>${esc(p.descricao)}</p>` : ""}
      <h3>Atributos</h3>
      ${tabelaHtml([["Atributo", "Tipo", "Padrão", "O que faz"],
        ...p.atributos.map((a) => [a.nome, a.tipo || "—", a.padrao || "—", a.descricao || "—"])])
        || "<p>Sem atributos declarados.</p>"}
      ${p.slots.length ? `<h3>Espaços de conteúdo</h3>${tabelaHtml([["Espaço", "O que recebe"],
        ...p.slots.map((s) => [s.nome, s.descricao || "—"])])}` : ""}
      ${p.eventos.length ? `<h3>Eventos</h3>${tabelaHtml([["Evento", "Quando dispara"],
        ...p.eventos.map((e) => [e.nome, e.descricao || "—"])])}` : ""}
      ${fam.length ? `<h3>Etiquetas que acompanham</h3><p>${fam.map((f) =>
        `<code>&lt;${esc(f.tag)}&gt;</code>`).join(" ")}</p>` : ""}`;
    },
    acess: () => `<div class="prosa">${item.html.acessibilidade}</div>`,
  };

  return { html, paineis, primeira: abas[0][0] };
}

async function paginaTokens() {
  const d = await pegar("dados/tokens.json");
  const grupos = [...new Set(d.tokens.map((t) => t.grupo))].sort();
  const versoes = d.versoes;
  return {
    html: `
    <div class="pagina">
      <p class="trilha">Fundamentos</p>
      <h1>Variáveis de estilo</h1>
      <p class="chamada">${d.tokens.length} variáveis publicadas nos núcleos oficiais.
        Use a variável, nunca o valor escrito na mão.</p>
      ${bloco_aviso("atencao", `<p><b>A versão 4 renomeou tudo.</b> As variáveis da versão 4 começam
        com <code>--br-</code>; as da ${esc(versoes[versoes.length - 1])} não. Os componentes e os
        exemplos desta documentação ainda rodam com as da
        ${esc(versoes[versoes.length - 1])} — use essas em projeto que está no ar hoje.</p>`)}
      <input class="campo" id="filtro-token" type="search" placeholder="Procurar variável ou valor">
      <div class="filtros" id="versoes-token">
        ${versoes.map((v, n) => `<button type="button" data-v="${esc(v)}"
          aria-pressed="${n === versoes.length - 1}">versão ${esc(v)}</button>`).join("")}
      </div>
      <div class="filtros" id="grupos-token">
        <button type="button" data-g="" aria-pressed="true">Todos os grupos</button>
        ${grupos.map((g) => `<button type="button" data-g="${esc(g)}" aria-pressed="false">${esc(g)}</button>`).join("")}
      </div>
      <div id="tabela-token"></div>
    </div>`,
    depois: () => {
      const alvo = $("#tabela-token");
      let grupo = "", texto = "", versao = versoes[versoes.length - 1];
      const desenha = () => {
        const lista = d.tokens.filter((t) =>
          t.versao === versao &&
          (!grupo || t.grupo === grupo) &&
          (!texto || (t.nome + t.valor).toLowerCase().includes(texto)));
        alvo.innerHTML = lista.length
          ? `<p>${lista.length} variáveis na versão ${esc(versao)}.</p>` +
            tabelaHtml([["Variável", "Valor", "Grupo"],
              ...lista.map((t) => [t.nome, t.valor, t.grupo])])
          : "<p>Nada com esse nome nesta versão.</p>";
        alvo.querySelectorAll("tbody tr").forEach((tr, i) => {
          const v = lista[i].valor;
          if (/^#|^rgb|^hsl/.test(v)) {
            tr.children[1].insertAdjacentHTML("afterbegin",
              `<span class="amostra" style="background:${v}"></span>`);
          }
        });
      };
      $("#filtro-token").addEventListener("input", (e) => {
        texto = e.target.value.trim().toLowerCase(); desenha();
      });
      const liga = (seletor, aplica) => $(seletor).addEventListener("click", (e) => {
        const b = e.target.closest("button"); if (!b) return;
        aplica(b);
        $(seletor).querySelectorAll("button").forEach((x) =>
          x.setAttribute("aria-pressed", String(x === b)));
        desenha();
      });
      liga("#grupos-token", (b) => { grupo = b.dataset.g; });
      liga("#versoes-token", (b) => { versao = b.dataset.v; });
      desenha();
    },
  };
}

async function paginaFaltando() {
  const d = await pegar("dados/faltando.json");
  const texto = (await pegar("FALTANDO.md").catch(() => "")).replace(/^#\s+.+\n/, "");
  return `
  <div class="pagina">
    <p class="trilha">Relatório</p>
    <h1>O que falta</h1>
    <p class="chamada">Buracos no próprio padrão oficial, levantados na geração desta documentação.</p>
    ${d.itens.length ? `<h2>Encontrado na geração</h2><ul>${d.itens.map((i) =>
      `<li>${esc(i)}</li>`).join("")}</ul>` : ""}
    <div class="prosa">${texto ? window.marcacaoSimples(texto) : ""}</div>
  </div>`;
}

async function paginaIa() {
  const texto = await pegar("govbr-ds.md");
  return `<div class="pagina"><p class="trilha">Para assistentes de código</p>
    <div class="prosa">${window.marcacaoSimples(texto)}</div></div>`;
}

/* marcação mínima: só para os dois arquivos .md escritos à mão */
window.marcacaoSimples = (md) => {
  const linhas = md.replace(/^---[\s\S]*?---\n/, "").split("\n");
  let fora = [], emLista = false, emCodigo = false, emTabela = false;
  const inline = (t) => esc(t)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>');
  const fecha = () => {
    if (emLista) { fora.push("</ul>"); emLista = false; }
    if (emTabela) { fora.push("</tbody></table>"); emTabela = false; }
  };
  for (const l of linhas) {
    if (l.startsWith("```")) {
      fecha();
      fora.push(emCodigo ? "</code></pre>" : "<pre><code>");
      emCodigo = !emCodigo; continue;
    }
    if (emCodigo) { fora.push(esc(l)); continue; }
    const h = l.match(/^(#{1,4})\s+(.*)/);
    if (h) { fecha(); fora.push(`<h${h[1].length}>${inline(h[2])}</h${h[1].length}>`); continue; }
    if (/^\|/.test(l)) {
      if (/^\|[\s:|-]+\|$/.test(l)) continue;
      const celulas = l.split("|").slice(1, -1).map((c) => inline(c.trim()));
      if (!emTabela) {
        fora.push("<table><thead><tr>" + celulas.map((c) => `<th>${c}</th>`).join("") +
          "</tr></thead><tbody>");
        emTabela = true;
      } else {
        fora.push("<tr>" + celulas.map((c) => `<td>${c}</td>`).join("") + "</tr>");
      }
      continue;
    }
    if (/^\s*[-*]\s+/.test(l)) {
      if (!emLista) { fora.push("<ul>"); emLista = true; }
      fora.push("<li>" + inline(l.replace(/^\s*[-*]\s+/, "")) + "</li>");
      continue;
    }
    fecha();
    if (l.trim()) fora.push("<p>" + inline(l) + "</p>");
  }
  fecha();
  return fora.join("\n");
};

/* ------------------------------------------------------------ lateral */

function montaLateral(rotaAtual) {
  const html = INDICE.secoes.map((s) => {
    const rota = s.id;
    return `<h2>${esc(s.titulo)}</h2>` + s.itens.map((i) => {
      const alvo = `#/${rota}/${i.id}`;
      return `<a href="${alvo}" ${alvo === rotaAtual ? 'aria-current="page"' : ""}>
        <span>${esc(i.titulo.replace(/\s*\(.*\)$/, ""))}</span>
        ${i.origem === "v3" ? '<span class="selo selo-v3">v3</span>'
          : i.nExemplos ? `<span class="selo">${i.nExemplos}</span>` : ""}</a>`;
    }).join("");
  }).join("");
  $("#lateral").innerHTML =
    `<h2>Geral</h2>
     <a href="#/" ${rotaAtual === "#/" ? 'aria-current="page"' : ""}><span>Capa</span></a>
     <a href="#/tokens" ${rotaAtual === "#/tokens" ? 'aria-current="page"' : ""}><span>Variáveis de estilo</span></a>
     <a href="#/ia" ${rotaAtual === "#/ia" ? 'aria-current="page"' : ""}><span>Usar com IA</span></a>
     <a href="#/faltando" ${rotaAtual === "#/faltando" ? 'aria-current="page"' : ""}><span>O que falta</span></a>`
    + html;
}

/* -------------------------------------------------------------- busca */

function montaBusca() {
  const campo = $("#busca");
  const caixa = $("#achados");
  const itens = INDICE.secoes.flatMap((s) =>
    s.itens.map((i) => ({ ...i, secao: s.titulo, rota: `#/${s.id}/${i.id}` })));

  const fecha = () => { caixa.innerHTML = ""; };
  campo.addEventListener("input", () => {
    const t = campo.value.trim().toLowerCase();
    if (t.length < 2) return fecha();
    const achados = itens.filter((i) =>
      (i.titulo + " " + i.id + " " + i.resumo).toLowerCase().includes(t)).slice(0, 12);
    caixa.innerHTML = achados.length
      ? achados.map((a) => `<a href="${a.rota}"><b>${esc(a.titulo)}</b>
          <small>${esc(a.secao)}</small></a>`).join("")
      : '<p class="vazio">Nada com esse nome.</p>';
  });
  campo.addEventListener("keydown", (e) => { if (e.key === "Escape") { campo.value = ""; fecha(); } });
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".busca")) fecha();
  });
}

/* ------------------------------------------------------------ roteador */

async function desenha() {
  const rota = location.hash || "#/";
  const alvo = $("#conteudo");
  const partes = rota.replace(/^#\/?/, "").split("/").filter(Boolean);
  const secao = partes[0] || "";
  const id = partes[1] || "";

  alvo.setAttribute("aria-busy", "true");
  try {
    let saida;
    if (!secao) saida = await paginaCapa();
    else if (secao === "tokens") saida = await paginaTokens();
    else if (secao === "faltando") saida = await paginaFaltando();
    else if (secao === "ia") saida = await paginaIa();
    else if (!id) saida = await paginaLista(secao);
    else {
      const tipo = TIPO_DA_SECAO[secao];
      if (!tipo) throw new Error("rota desconhecida");
      saida = await paginaItem(tipo, id);
    }

    if (typeof saida === "string") {
      alvo.innerHTML = saida;
    } else if (saida.paineis) {
      alvo.innerHTML = saida.html;
      ligaAbas(saida);
    } else {
      alvo.innerHTML = saida.html;
      saida.depois && saida.depois();
    }
  } catch (e) {
    alvo.innerHTML = `<div class="pagina"><h1>Página não encontrada</h1>
      <p class="chamada">${esc(e.message)}</p>
      <p><a class="bt bt-primario" href="#/">Voltar para a capa</a></p></div>`;
  }
  alvo.removeAttribute("aria-busy");

  montaLateral(rota);
  document.querySelectorAll(".topo-nav a").forEach((a) =>
    a.toggleAttribute("aria-current", rota.startsWith(a.getAttribute("href"))));
  $("#lateral").classList.remove("aberta");
  window.scrollTo({ top: 0, behavior: "instant" });
}

function ligaAbas(saida) {
  const painel = $("#painel");
  const mostra = async (chave) => {
    painel.innerHTML = "";
    const r = await saida.paineis[chave]();
    if (typeof r === "string") painel.innerHTML = r; else painel.appendChild(r);
  };
  document.querySelectorAll('[role="tab"]').forEach((b) => {
    b.addEventListener("click", () => {
      document.querySelectorAll('[role="tab"]').forEach((x) =>
        x.setAttribute("aria-selected", String(x === b)));
      mostra(b.dataset.aba);
    });
  });
  mostra(saida.primeira);
}

/* ---------------------------------------------------------------- tema */

function ligaTema() {
  const salvo = localStorage.getItem("govbr-ds-tema");
  if (salvo) document.documentElement.dataset.tema = salvo;
  else if (window.matchMedia("(prefers-color-scheme: dark)").matches)
    document.documentElement.dataset.tema = "escuro";

  $("#bt-tema").addEventListener("click", () => {
    const novo = document.documentElement.dataset.tema === "escuro" ? "claro" : "escuro";
    document.documentElement.dataset.tema = novo;
    localStorage.setItem("govbr-ds-tema", novo);
  });
}

/* --------------------------------------------------------------- liga */

(async function inicia() {
  ligaTema();
  $("#bt-menu").addEventListener("click", (e) => {
    const aberta = $("#lateral").classList.toggle("aberta");
    e.currentTarget.setAttribute("aria-expanded", String(aberta));
  });
  try {
    INDICE = await pegar("dados/indice.json");
  } catch (e) {
    $("#conteudo").innerHTML = `<div class="pagina"><h1>Os dados não carregaram</h1>
      <p class="chamada">Abra pelo servidor, não pelo arquivo: <code>python3 -m http.server 8080</code>.</p></div>`;
    return;
  }
  montaBusca();
  window.addEventListener("hashchange", desenha);
  await desenha();
})();
