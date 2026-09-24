/**
 * app.js — Lógica principal do frontend do StudyFlow
 *
 * Este arquivo é o coração da aplicação frontend. Ele gerencia:
 * - Navegação e layout da aplicação (sidebar, navbar)
 * - Renderização de todas as páginas (dashboard, matérias, aulas, exercícios, etc.)
 * - Estado da aplicação para exercícios e revisões
 * - Comunicação com a API (via api.js)
 *
 * A aplicação funciona como um SPA (Single Page Application) leve:
 * Cada página HTML carrega este arquivo e chama sua função de load correspondente.
 *
 * Estrutura do arquivo:
 * 1. Configuração de navegação (NAV_ITENS)
 * 2. Funções utilitárias (escapeHtml, formatData, etc.)
 * 3. Layout e sidebar
 * 4. Dashboard
 * 5. Matérias e trilha de aprendizado
 * 6. Aulas (conteúdo, favoritos, anotações)
 * 7. Exercícios (quiz com vidas e XP)
 * 8. Revisões (sistema de repetição espaçada)
 * 9. Vestibular ENEM (simulados com questões reais via api.enem.dev)
 * 10. Conquistas (badges/insignias)
 * 11. Favoritos
 * 12. Perfil do usuário
 */

// =============================================================================
// CONFIGURAÇÃO DE NAVEGAÇÃO
// =============================================================================
// Cada item: [chave_interna, label_exibicao, arquivo_html, icone_bootstrap]
// A chave_interna é usada para identificar a página ativa na sidebar

const NAV_ITENS = [
  ["dashboard", "Dashboard", "dashboard.html", "bi-house"],
  ["materias", "Matérias", "materias.html", "bi-book"],
  ["exercicios", "Exercícios", "exercicios.html", "bi-list-check"],
  ["enem", "Vestibular", "enem.html", "bi-mortarboard"],
  ["revisoes", "Revisões", "revisao.html", "bi-arrow-repeat"],
  ["conquistas", "Conquistas", "conquistas.html", "bi-trophy"],
  ["favoritos", "Favoritos", "favoritos.html", "bi-heart"],
  ["curriculo", "Currículo", "curriculo.html", "bi-diagram-3"],
  ["perfil", "Perfil", "perfil.html", "bi-person"],
];

/** Dados de navegação carregados do dashboard (cache para sidebar) */
let navData = null;

// =============================================================================
// FUNÇÕES UTILITÁRIAS
// =============================================================================

/**
 * Escapa caracteres especiais HTML para prevenir XSS
 * Converte: & < > " ' para suas entidades HTML
 * @param {string} str - String a ser escapada
 * @returns {string} String segura para inserção em HTML
 */
function escapeHtml(str) {
  return String(str ?? "").replace(/[&<>"']/g, (m) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[m]));
}

/**
 * Formata uma data ISO para o formato brasileiro (pt-BR)
 * Suporta tanto formato completo quanto apenas data (YYYY-MM-DD)
 * @param {string} iso - Data em formato ISO
 * @returns {string} Data formatada (ex: "20/08/2026 12:00")
 */
function formatData(iso) {
  try {
    const d = new Date(iso.length === 10 ? iso + "T12:00:00" : iso);
    return d.toLocaleString("pt-BR");
  } catch (e) {
    return iso;
  }
}

/**
 * Retorna o nome do arquivo da página atual
 * Ex: "/materias.html" → "materias.html"
 * @returns {string} Nome do arquivo HTML
 */
function paginaAtual() {
  return location.pathname.split("/").pop() || "dashboard.html";
}

/**
 * Retorna a chave do item de navegação ativo com base na página atual
 * Mapeia arquivos HTML para chaves de navegação
 * Ex: "materia.html" → "materias" (página de detalhe usa a mesma chave da listagem)
 * @returns {string|null} Chave do item ativo ou null se não mapeada
 */
function itemAtivo() {
  const p = paginaAtual();
  const map = {
    "dashboard.html": "dashboard",
    "materias.html": "materias",
    "materia.html": "materias",
    "exercicios.html": "exercicios",
    "enem.html": "enem",
    "revisao.html": "revisoes",
    "conquistas.html": "conquistas",
    "favoritos.html": "favoritos",
    "curriculo.html": "curriculo",
    "perfil.html": "perfil",
  };
  return map[p] || null;
}

/**
 * Retorna uma saudação de acordo com o horário do dia
 * @returns {string} "Bom dia", "Boa tarde" ou "Boa noite"
 */
function saudacao() {
  const h = new Date().getHours();
  if (h < 12) return "Bom dia";
  if (h < 18) return "Boa tarde";
  return "Boa noite";
}

/**
 * Gera o HTML de um indicador de carregamento (spinner)
 * @returns {string} HTML do loader
 */
function loaderHTML() {
  return `<div class="loader"><div class="spinner"></div></div>`;
}

/**
 * Gera o HTML de um estado de erro com botão de tentar de novo
 * @param {string} mensagem - Texto explicativo do erro
 * @param {string} refazer - Expressão JS do botão "Tentar de novo" (ex: "loadMaterias()")
 * @returns {string} HTML do estado de erro
 */
function erroPaginaHTML(mensagem, refazer) {
  return `<div class="revisao-vazio">
    <i class="bi bi-exclamation-triangle"></i>
    <h1>Algo deu errado</h1>
    <p>${escapeHtml(mensagem)}</p>
    <button class="btn" onclick="${refazer}">Tentar de novo</button>
  </div>`;
}

// =============================================================================
// LAYOUT E SIDEBAR
// =============================================================================

/**
 * Gera o HTML da sidebar de navegação
 * Marca o item ativo com a classe "active"
 * @returns {string} HTML da sidebar
 */
function sidebarHTML() {
  const ativo = itemAtivo();
  const user = getUser() || {};
  const nome = user.nome || user.first_name || "Estudante";
  const iniciais = String(nome)
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0])
    .join("")
    .toUpperCase();
  const ni = (navData && navData.usuario && navData.usuario.nivel_info) || {};

  return `
    <aside class="sidebar">
      <div class="sidebar-logo">
        <!-- Logo oficial em assets/img/studyflow-logo.png (o monograma "S" é o fallback) -->
        <div class="logo-box"><img class="logo-img" src="assets/img/studyflow-logo.png" alt="StudyFlow" onerror="this.remove()"><span class="logo-mono" aria-hidden="true">S</span></div>
        <div class="logo-text">StudyFlow<small>estude +</small></div>
      </div>
      <nav>
        ${NAV_ITENS.map(
          ([key, label, href, icon]) =>
            `<a class="sidebar-link ${ativo === key ? "active" : ""}" href="${href}"><i class="bi ${icon}"></i><span>${label}</span></a>`
        ).join("")}
      </nav>
      <div class="sidebar-footer">
        <div class="sidebar-user">
          <div class="avatar-mini">${escapeHtml(iniciais)}</div>
          <div>
            <strong>${escapeHtml(nome)}</strong>
            <small>${ni.nivel ? `Nível ${ni.nivel} · ${ni.titulo}` : "Estudante"}</small>
          </div>
        </div>
      </div>
    </aside>`;
}

/**
 * Monta o layout completo da aplicação (sidebar + navbar + conteúdo)
 * Redireciona para login se não estiver autenticado
 * Busca dados do dashboard se não fornecidos
 *
 * @param {Object} [data] - Dados pré-carregados do dashboard (opcional)
 * @returns {Promise<void>}
 */
async function layout(data) {
  // Verificação de autenticação
  if (!getToken()) {
    window.location.href = "login.html";
    return;
  }

  // Usa dados fornecidos ou busca da API
  navData = data || (await apiFetch("/dashboard/").catch(() => null));
  const user = getUser() || {};
  const nome = user.nome || user.first_name || "estudante";
  const u = (navData && navData.usuario) || {};
  const ni = u.nivel_info || {};

  // Monta o layout completo
  document.body.innerHTML = `
    <div class="layout">
      ${sidebarHTML()}
      <main class="main">
        <header class="navbar">
          <h2>${saudacao()}, ${escapeHtml(nome)} 👋</h2>
          <div class="pills">
            ${u.streak !== undefined ? `<span class="pill fire"><i class="bi bi-fire"></i> ${u.streak} ${u.streak === 1 ? "dia" : "dias"}</span>` : ""}
            ${u.xp_hoje !== undefined ? `<span class="pill xp"><i class="bi bi-star"></i> ${u.xp_hoje}/${u.meta_diaria_xp} XP hoje</span>` : ""}
            ${ni.nivel ? `<span class="pill nivel" title="${ni.xp_faltando} XP para o nível ${ni.nivel + 1}"><i class="bi bi-bar-chart"></i> Nv. ${ni.nivel} · ${ni.titulo}<span class="pill-bar"><i style="width:${Math.max(2, ni.progresso)}%"></i></span></span>` : ""}
            <button class="btn-logout" title="Sair" onclick="logout()"><i class="bi bi-box-arrow-right"></i></button>
          </div>
        </header>
        <section class="page" id="page-content"></section>
      </main>
    </div>`;
}

/**
 * Realiza o logout do usuário
 * Envia requisição de logout para o backend e limpa tokens locais
 */
async function logout() {
  await apiFetch("/auth/logout/", {
    method: "POST",
    body: JSON.stringify({ refresh: getRefreshToken() }),
  }).catch(() => null);
  clearAuth();
  window.location.href = "login.html";
}

// =============================================================================
// COMPONENTE: STAT CARD (Cartão de Estatística)
// =============================================================================

/**
 * Gera o HTML de um cartão de estatística reutilizável
 * Usado no dashboard e perfil para mostrar métricas
 *
 * @param {string} icon - Classe do ícone Bootstrap (ex: "bi-fire")
 * @param {string} titulo - Título da estatística
 * @param {string|number} Valor - Valor a ser exibido
 * @param {string} [desc] - Descrição opcional
 * @returns {string} HTML do cartão
 */
function statCard(icon, titulo, valor, desc) {
  return `<div class="stat-card">
    <div class="stat-icon"><i class="bi ${icon}"></i></div>
    <div>
      <h3>${titulo}</h3>
      <h2>${valor}</h2>
      ${desc ? `<p>${desc}</p>` : ""}
    </div>
  </div>`;
}

// =============================================================================
// DASHBOARD
// =============================================================================

/**
 * Gera o HTML de um cartão de matéria para o dashboard
 * Mostra progresso e botão para continuar estudando
 * @param {Object} m - Objeto matéria com id, icone, nome, descricao, progresso
 * @returns {string} HTML do cartão
 */
function cardMateria(m) {
  return `<div class="card" style="--card-color:${m.cor}">
    <h2>${m.icone} ${escapeHtml(m.nome)}</h2>
    <p>${escapeHtml(m.descricao)}</p>
    <div class="progress-container"><div class="progress" style="width:${m.progresso}%"></div></div>
    <p class="porcentagem">${m.progresso}% concluído</p>
    <button class="btn" onclick="window.location.href='materia.html?id=${m.id}'">Continuar estudando</button>
  </div>`;
}

/**
 * Carrega e renderiza a página de Dashboard
 *
 * O Dashboard é a primeira página que o usuário vê após o login.
 * Ele exibe:
 * - Estatísticas (streak, XP diário, nível)
 * - Matérias com progresso (para continuar estudando)
 * - Recomendação (revisões pendentes ou sugestão de matéria)
 *
 * @returns {Promise<void>}
 */
async function loadDashboard() {
  await layout();
  const el = document.getElementById("page-content");
  if (!navData) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar seus dados. Verifique sua conexão.",
      "loadDashboard()",
    );
    return;
  }

  const u = navData.usuario;
  const ni = u.nivel_info;

  // Lógica de recomendação: mostra revisões pendentes ou sugere matérias
  const recomendacao =
    navData.revisoes_pendentes > 0
      ? `<h3><i class="bi bi-arrow-repeat"></i> Hora de revisar</h3>
         <p>Você tem ${navData.revisoes_pendentes} ${navData.revisoes_pendentes === 1 ? "questão" : "questões"} para revisar hoje. Revisar agora ajuda a fixar o conteúdo.</p>
         <button class="btn" onclick="window.location.href='revisao.html'">Ir para revisões</button>`
      : `<h3><i class="bi bi-book-open"></i> Continue praticando</h3>
         <p>Você tem ${u.aulas_concluidas} aulas concluídas. Escolha uma matéria para avançar no seu ritmo.</p>
         <button class="btn" onclick="window.location.href='materias.html'">Ver matérias</button>`;

  el.innerHTML = `
    <section class="hero">
      <div class="hero-left" style="position:relative;z-index:1">
        <div class="hero-chip"><i class="bi bi-mortarboard"></i> Sequência de ${u.streak} ${u.streak === 1 ? "dia" : "dias"}</div>
        <h1>Continue evoluindo, ${escapeHtml(u.nome)}!</h1>
        <p class="hero-sub">Você dominou <strong>${u.aulas_concluidas} aulas</strong> até agora. Que tal manter o ritmo hoje?</p>
        <div class="hero-level">
          <small><i class="bi bi-bar-chart"></i> Nível ${ni.nivel} · ${escapeHtml(ni.titulo)}</small>
          <div class="progress-container"><div class="progress" style="width:${ni.progresso}%"></div></div>
          <small>${escapeHtml(ni.xp_faltando)} XP para o nível ${ni.nivel + 1}</small>
        </div>
      </div>
      <div class="hero-xp">
        <div class="hero-xp-num">${u.xp_hoje}</div>
        <span>XP hoje</span>
        <small>meta: ${u.meta_diaria_xp} XP</small>
      </div>
    </section>

    <section class="stats">
      ${statCard("bi-fire", "Sequência", `${u.streak} ${u.streak === 1 ? "dia" : "dias"}`, "Continue estudando")}
      ${statCard("bi-bullseye", "Meta diária", `${u.xp_hoje}/${u.meta_diaria_xp} XP`, "XP acumulado")}
      ${statCard("bi-star", "Nível", `${ni.nivel} · ${escapeHtml(ni.titulo)}`, `${u.xp} XP totais`)}
    </section>

    <div class="section-title"><i class="bi bi-book-open"></i><h2>Continue estudando</h2></div>
    <div class="cards-grid">${navData.materias.map(cardMateria).join("")}</div>
    <div class="section-title"><i class="bi bi-lightbulb"></i><h2>Recomendação</h2></div>
    <div class="recommendation-card">${recomendacao}</div>`;
}

// =============================================================================
// MATÉRIAS (LISTAGEM)
// =============================================================================

/**
 * Gera o HTML de um cartão de matéria para a listagem
 * Similar ao cardMateria do dashboard, mas com informações extras (aulas, exercícios)
 * @param {Object} m - Objeto matéria
 * @returns {string} HTML do cartão
 */
function materiaCard(m) {
  return `<div class="materia-card" style="--card-color:${m.cor};--card-color-soft:${m.cor}22">
    <div class="materia-header">
      <div class="materia-icon">${m.icone}</div>
      <h2>${escapeHtml(m.nome)}</h2>
    </div>
    <div class="materia-info"><span><i class="bi bi-book"></i>${m.aulas} aulas</span><span><i class="bi bi-list-check"></i>${m.exercicios} exercícios</span></div>
    <div class="progress-container"><div class="progress" style="width:${m.progresso}%"></div></div>
    <p class="porcentagem">${m.progresso}% concluído</p>
    <button class="btn" onclick="window.location.href='materia.html?id=${m.id}'">Continuar estudando</button>
  </div>`;
}

/**
 * Carrega e renderiza a listagem de todas as matérias
 * Busca a lista completa de matérias da API e renderiza os cartões
 */
async function loadMaterias() {
  await layout();
  const el = document.getElementById("page-content");
  el.innerHTML = `
    <h1>Matérias</h1>
    <p class="subtitulo">Escolha uma matéria para continuar seus estudos.</p>
    <div class="materias-grid" id="grid">${loaderHTML()}</div>`;
  try {
    const materias = await apiFetch("/materias/");
    document.getElementById("grid").innerHTML = materias.map(materiaCard).join("");
  } catch (e) {
    document.getElementById("grid").innerHTML =
      `<div class="col-span-3">${erroPaginaHTML(
        "Não foi possível carregar as matérias. Verifique sua conexão.",
        "loadMaterias()",
      )}</div>`;
  }
}

// =============================================================================
// MATÉRIA / TRILHA DE APRENDIZADO
// =============================================================================

/**
 * Gera o HTML de um item na trilha de aprendizado
 * Mostra status: concluída (✓), atual (▶) ou bloqueada (🔒)
 *
 * @param {Object} a - Objeto aula com id, titulo, descricao, concluida, atual, xp_recompensa
 * @returns {string} HTML do item
 */
function aulaItem(a) {
  const status = a.concluida ? "✓" : a.atual ? "▶" : "🔒";
  const cls = a.concluida ? "concluida" : a.atual ? "atual" : "";
  const bloqueada = a.bloqueada && !a.concluida && !a.atual;
  return `<button class="aula-item ${cls}" ${bloqueada ? "disabled title='Conclua a aula anterior para desbloquear'" : ""}
    onclick="window.location.href='aula.html?id=${a.id}'">
    <span class="aula-status">${status}</span>
    <span>
      <h3>${escapeHtml(a.titulo)}</h3>
      <p>${escapeHtml(a.descricao)}</p>
    </span>
    <span class="aula-xp">+${a.xp_recompensa} XP</span>
  </button>`;
}

/**
 * Carrega e renderiza a página de detalhe de uma matéria
 * Mostra header da matéria, barra de progresso e trilha de aulas
 * ID da matéria é obtido via query string (?id=1)
 */
async function loadMateria() {
  await layout();
  const el = document.getElementById("page-content");
  const id = new URLSearchParams(location.search).get("id");

  if (!id) {
    el.innerHTML = "<h1>Matéria não encontrada</h1><p>Essa matéria não existe ou foi desativada.</p>";
    return;
  }

  try {
    const m = await apiFetch(`/materias/${id}/`);
    renderMateria(m);
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      (e && e.detail) || "Não foi possível carregar esta matéria.",
      "loadMateria()",
    );
  }
}

/** Renderiza o conteúdo da página de detalhe de uma matéria */
function renderMateria(m) {
  const el = document.getElementById("page-content");
  const concluidas = m.aulas.filter((a) => a.concluida).length;

  el.innerHTML = `
    <div class="materia-header-card" style="border-left-color:${m.cor}">
      <div class="materia-icone-g" style="background:${m.cor}">${m.icone}</div>
      <div>
        <h1>${escapeHtml(m.nome)}</h1>
        <p>${escapeHtml(m.descricao)}</p>
      </div>
    </div>
    <div class="nivel-card">
      <h3>${m.progresso}% concluído</h3>
      <div class="progress-container"><div class="progress" style="width:${m.progresso}%"></div></div>
      <p>${concluidas} de ${m.aulas.length} aulas concluídas</p>
    </div>
    <div class="section-title"><h2>Trilha de aprendizado</h2></div>
    <div class="trilha">${m.aulas.map(aulaItem).join("")}</div>`;
}

// =============================================================================
// AULA (CONTEÚDO)
// =============================================================================

/** Estado global da aula atual (usado para favoritar, concluir, anotar) */
let aulaState = null;

/**
 * Carrega os dados de uma aula e renderiza seu conteúdo
 * ID da aula é obtido via query string (?id=101)
 */
async function loadAula() {
  await layout();
  const el = document.getElementById("page-content");
  const id = new URLSearchParams(location.search).get("id");

  if (!id) {
    el.innerHTML = "<h1>Aula não encontrada</h1><p>Essa aula não existe ou foi desativada.</p>";
    return;
  }

  try {
    aulaState = await apiFetch(`/aulas/${id}/`);
    aulaState.concluindo = false;
  } catch (e) {
    el.innerHTML = `<div class="revisao-vazio">
      <i class="bi bi-lock"></i>
      <h1>Aula bloqueada</h1>
      <p>${escapeHtml((e && e.detail) || "Conclua as aulas anteriores para desbloquear esta aula.")}</p>
      <a class="btn" href="materias.html">Voltar para as matérias</a>
    </div>`;
    return;
  }

  if (aulaState.bloqueada) {
    el.innerHTML = `<div class="revisao-vazio">
      <i class="bi bi-lock"></i>
      <h1>Aula bloqueada</h1>
      <p>Conclua a aula anterior da trilha para desbloquear esta aula.</p>
      <a class="btn" href="materias.html">Voltar para as matérias</a>
    </div>`;
    return;
  }

  renderAula();
}

/**
 * Renderiza o conteúdo completo da aula atual
 * Inclui: título, badges (XP, dificuldade, tempo), conteúdo, botões de ação e anotações
 */
function renderAula() {
  const el = document.getElementById("page-content");
  const aula = aulaState;

  el.innerHTML = `
    <div class="aula-header">
      <div>
        <h1>${escapeHtml(aula.titulo)}</h1>
        <p class="subtitulo">${escapeHtml(aula.descricao)}</p>
      </div>
      <button class="favoritar ${aula.favoritada ? "ativa" : ""}"
        title="${aula.favoritada ? "Remover dos favoritos" : "Favoritar aula"}"
        onclick="toggleFavorito()">
        <i class="bi ${aula.favoritada ? "bi-heart-fill" : "bi-heart"}"></i>
      </button>
    </div>
    <div class="mensagens" id="mensagens"></div>
    <div class="badges">
      <span class="badge">+${aula.xp_recompensa} XP</span>
      <span class="badge">${aula.dificuldade}</span>
      <span class="badge">~${aula.tempo} min</span>
    </div>
    <div class="conteudo-aula">
      ${aula.conteudo
        .split("\n")
        .map((l) => (l.trim() ? `<p class="conteudo-linha">${escapeHtml(l)}</p>` : "<br>"))
        .join("")}
    </div>
    <div class="acoes">
      <button class="concluir ${aula.concluida ? "concluida" : ""}" onclick="concluirAula()">
        <i class="bi bi-check-circle"></i> ${aula.concluida ? "Aula concluída" : "Marcar como concluída"}
      </button>
      <button class="exercicios" onclick="window.location.href='exercicios.html?aula=${aula.id}'">
        Fazer exercícios (${aula.exercicios}) <i class="bi bi-arrow-right"></i>
      </button>
    </div>
    <div class="anotacoes">
      <h2><i class="bi bi-sticky"></i> Minhas anotações</h2>
      <textarea id="anotacao" rows="5" placeholder="Escreva aqui suas anotações sobre esta aula...">${escapeHtml(aula.anotacao)}</textarea>
      <button class="btn" onclick="salvarAnotacao()"><i class="bi bi-star"></i> Salvar anotação</button>
    </div>`;
}

/**
 * Exibe uma mensagem temporária (sucesso, erro, info)
 * A mensagem desaparece após 3.5 segundos
 *
 * @param {string} tipo - Tipo da mensagem (sucesso, erro, info)
 * @param {string} texto - Texto a ser exibido
 */
function mostrarMensagem(tipo, texto) {
  // O container #mensagens só existe na página de aula; nas outras páginas
  // criamos um contêiner temporário no topo do conteúdo.
  let box = document.getElementById("mensagens");
  if (!box) {
    const el = document.getElementById("page-content");
    if (!el) return;
    const div = document.createElement("div");
    div.className = "mensagens";
    div.id = "mensagens";
    el.prepend(div);
    box = div;
  }
  box.innerHTML = `<div class="mensagem ${tipo}">${texto}</div>`;
  setTimeout(() => (box.innerHTML = ""), 3500);
}

/**
 * Alterna o status de favorito da aula atual
 * Envia requisição POST para a API e atualiza o estado
 */
async function toggleFavorito() {
  try {
    const data = await apiFetch(`/aulas/${aulaState.id}/favoritar/`, { method: "POST" });
    aulaState.favoritada = data.favoritada;
    renderAula();
  } catch (e) {
    mostrarMensagem("erro", (e && e.detail) || "Não foi possível atualizar os favoritos.");
  }
}

/**
 * Marca a aula atual como concluída
 * Envia requisição POST e exibe mensagem com XP ganho
 * O guard `concluindo` evita que cliques duplos gerem requisições repetidas
 */
async function concluirAula() {
  if (aulaState.concluindo) return;
  aulaState.concluindo = true;
  try {
    const data = await apiFetch(`/aulas/${aulaState.id}/concluir/`, { method: "POST" });
    if (data.ja_concluida) {
      mostrarMensagem("info", "Essa aula já foi concluída.");
      return;
    }
    mostrarMensagem("sucesso", `+${data.xp_ganho} XP conquistados!`);
    aulaState.concluida = true;
    aulaState.atual = false;
    renderAula();
  } catch (e) {
    mostrarMensagem("erro", (e && e.detail) || "Não foi possível concluir esta aula.");
  } finally {
    aulaState.concluindo = false;
  }
}

/**
 * Salva a anotação do usuário para a aula atual
 * Envia o texto do textarea para a API
 */
async function salvarAnotacao() {
  try {
    const texto = document.getElementById("anotacao").value;
    await apiFetch(`/aulas/${aulaState.id}/anotacao/`, {
      method: "POST",
      body: JSON.stringify({ texto }),
    });
    mostrarMensagem("sucesso", "Anotação salva!");
  } catch (e) {
    mostrarMensagem("erro", (e && e.detail) || "Não foi possível salvar a anotação.");
  }
}

// =============================================================================
// EXERCÍCIOS (QUIZ COM VIDAS)
// =============================================================================

/**
 * Estado global dos exercícios
 * Controla a progressão do quiz, acertos, erros, XP e vidas
 */
const exState = {
  lista: [],          // Lista de exercícios a responder
  atual: 0,           // Índice do exercício atual
  acertos: 0,         // Contagem de acertos
  erros: 0,           // Contagem de erros
  xp: 0,              // XP acumulado na sessão
  vidas: 3,           // Vidas restantes (máximo 3)
  selecionada: null,  // Índice da alternativa selecionada
  respondido: false,  // Se já respondeu a questão atual
  resultado: null,    // Resultado da última resposta da API
  desbloqueadas: [],  // Conquistas desbloqueadas nesta sessão
  enviando: false,    // Se há uma resposta em andamento (anti duplo-clique)
  fim: false,         // Se chegou ao fim dos exercícios
};

/**
 * Carrega e inicializa os exercícios
 * Pode filtrar por aula específica via query string (?aula=101)
 * Se não houver exercícios, mostra mensagem e link para matérias
 */
/**
 * Carrega e inicializa os exercícios
 * Fluxo:
 *   - Sem query string: página inicial (escolha da matéria)
 *   - ?materia=ID: seletor de aulas da matéria
 *   - ?aula=ID: inicia o quiz direto da aula
 */
async function loadExercicios() {
  await layout();
  const params = new URLSearchParams(location.search);
  const aula = params.get("aula");
  const materia = params.get("materia");

  if (aula) {
    iniciarQuizExercicios({ aula });
    return;
  }
  if (materia) {
    renderAulaPicker(materia);
    return;
  }

  const el = document.getElementById("page-content");
  el.innerHTML = `
    <h1>Exercícios</h1>
    <p class="subtitulo">Pratique resolvendo questões. Escolha uma matéria para começar.</p>
    <div class="section-title"><h2>Escolha uma matéria</h2></div>
    <div class="materias-grid" id="grid">${loaderHTML()}</div>`;

  try {
    const materias = await apiFetch(`/materias/`);
    document.getElementById("grid").innerHTML = materias.map(exercicioMateriaCard).join("");
  } catch (e) {
    document.getElementById("grid").innerHTML =
      `<div class="col-span-full">${erroPaginaHTML(
        "Não foi possível carregar as matérias. Verifique sua conexão.",
        "loadExercicios()",
      )}</div>`;
  }
}

/**
 * Cartão de matéria para a página inicial de exercícios
 * Abre o seletor de aulas da matéria (exercicios.html?materia=ID)
 */
function exercicioMateriaCard(m) {
  return `<div class="materia-card" style="--card-color:${m.cor};--card-color-soft:${m.cor}22">
    <div class="materia-header">
      <div class="materia-icon">${m.icone}</div>
      <h2>${escapeHtml(m.nome)}</h2>
    </div>
    <div class="materia-info"><span><i class="bi bi-list-check"></i>${m.exercicios} exercícios</span></div>
    <button class="btn" onclick="window.location.href='exercicios.html?materia=${m.id}'">Treinar exercícios</button>
  </div>`;
}

/**
 * Item de aula no seletor de exercícios
 * Aulas bloqueadas ou sem exercícios ficam desabilitadas
 */
function aulaExercicioItem(a) {
  const indisponivel = a.bloqueada || a.exercicios === 0;
  const motivo = a.bloqueada ? "Conclua a aula anterior para desbloquear" : "Nenhum exercício para esta aula";
  const status = a.concluida ? "✓" : a.atual ? "▶" : "";
  return `<button class="aula-item ${a.concluida ? "concluida" : ""} ${a.atual ? "atual" : ""}"
    ${indisponivel ? `disabled title='${motivo}'` : `onclick="iniciarQuizExercicios({ aula: ${a.id} })"`}>
    <span class="aula-status">${status}</span>
    <span>
      <h3>${escapeHtml(a.titulo)}</h3>
      <p>${indisponivel ? motivo : `${a.exercicios} exercícios`}</p>
    </span>
    ${indisponivel ? "" : '<span class="aula-xp"><i class="bi bi-list-check"></i></span>'}
  </button>`;
}

/**
 * Renderiza o seletor de aulas de uma matéria para treinar exercícios
 */
async function renderAulaPicker(materiaId) {
  const el = document.getElementById("page-content");
  el.innerHTML = `
    <h1>Exercícios</h1>
    <p class="subtitulo">Carregando as aulas da matéria...</p>
    <div class="materias-grid" id="grid">${loaderHTML()}</div>`;

  try {
    const m = await apiFetch(`/materias/${materiaId}/`);
    renderAulaPickerConteudo(m);
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar as aulas desta matéria.",
      `renderAulaPicker(${materiaId})`,
    );
  }
}

/** Renderiza o conteúdo do seletor de aulas de uma matéria */
function renderAulaPickerConteudo(m) {
  const el = document.getElementById("page-content");

  if (m.exercicios === 0) {
    el.innerHTML = `<div class="revisao-vazio">
      <i class="bi bi-list-check"></i>
      <h1>Nenhum exercício disponível</h1>
      <p>Essa matéria ainda não tem exercícios cadastrados.</p>
      <a class="btn" href="exercicios.html">Escolher outra matéria</a>
    </div>`;
    return;
  }

  el.innerHTML = `
    <div class="materia-header-card" style="border-left-color:${m.cor}">
      <div class="materia-icone-g" style="background:${m.cor}">${m.icone}</div>
      <div>
        <h1>Exercícios de ${escapeHtml(m.nome)}</h1>
        <p>Escolha uma aula ou treine todas as questões da matéria.</p>
      </div>
    </div>
    <div class="section-title"><h2>Aulas</h2></div>
    <div class="trilha">${m.aulas.map(aulaExercicioItem).join("")}</div>
    <div class="section-title"><h2>Todos os exercícios</h2></div>
    <button class="proxima" onclick="iniciarQuizExercicios({ materia: ${m.id} })">
      Todas as questões da matéria (${m.exercicios}) <i class="bi bi-arrow-right"></i>
    </button>`;
}

/**
 * Inicia o quiz de exercícios filtrando por aula ou matéria
 * Carrega a lista de questões e renderiza a primeira
 *
 * @param {Object} opcoes - { aula: id } ou { materia: id }
 */
async function iniciarQuizExercicios({ aula, materia } = {}) {
  const el = document.getElementById("page-content");
  el.innerHTML = `
    <h1>Exercícios</h1>
    <p class="subtitulo">Carregando questões...</p>
    <div class="materias-grid">${loaderHTML()}</div>`;

  const params = new URLSearchParams();
  if (aula) params.set("aula", aula);
  if (materia) params.set("materia", materia);
  const query = params.toString() ? `?${params}` : "";

  let lista;
  try {
    lista = await apiFetch(`/exercicios/${query}`);
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar as questões. Verifique sua conexão e tente novamente.",
      `iniciarQuizExercicios({ ${aula ? `aula: ${aula}` : `materia: ${materia}`} })`,
    );
    return;
  }

  if (!lista.length) {
    el.innerHTML = `
      <h1>Exercícios</h1>
      <p class="subtitulo">Nenhum exercício disponível por aqui.</p>
      <a class="btn" href="exercicios.html">Escolher outra matéria</a>`;
    return;
  }

  // Inicializa o estado com os exercícios carregados
  Object.assign(exState, {
    lista,
    atual: 0,
    acertos: 0,
    erros: 0,
    xp: 0,
    vidas: 3,
    selecionada: null,
    respondido: false,
    resultado: null,
    desbloqueadas: [],
    enviando: false,
    fim: false,
  });
  renderQuestao();
}

/**
 * Renderiza a questão atual do quiz
 * Mostra: número da questão, barra de progresso, alternativas e resultado
 * Se chegou ao fim, redireciona para renderFimExercicios()
 */
function renderQuestao() {
  const el = document.getElementById("page-content");

  // Se chegou ao fim, mostra tela de resultado
  if (exState.fim) {
    renderFimExercicios();
    return;
  }

  const q = exState.lista[exState.atual];
  const total = exState.lista.length;
  const res = exState.resultado;

  // Marca a alternativa correta e a errada (após responder)
  const altCls = (i) => {
    if (!exState.respondido) return exState.selecionada === i ? "selecionada" : "";
    if (i === res.alternativa_correta_index) return "correta";
    if (i === exState.selecionada && !res.acertou) return "errada";
    return "";
  };

  // HTML do resultado (após responder)
  const resultadoHtml = res
    ? `<div class="resultado ${res.acertou ? "correto" : "errado"}">
        <h3>${res.acertou ? "<i class='bi bi-check-lg'></i> Resposta correta!" : "<i class='bi bi-x-lg'></i> Resposta incorreta"}</h3>
        <p>${escapeHtml(res.explicacao)}</p>
        <p class="xp-ganho">+${res.acertou ? res.xp_ganho : 0} XP</p>
      </div>
      <button class="proxima" onclick="${exState.atual < total - 1 && exState.vidas > 0 ? "proximaQuestao()" : "finalizarExercicios()"}">
        ${exState.atual < total - 1 && exState.vidas > 0 ? "Próxima" : "Ver resultado"} <i class="bi bi-arrow-right"></i>
      </button>`
    : "";

  el.innerHTML = `
    <div class="topo-exercicio">
      <div>
        <h1>Exercícios</h1>
        <p class="subtitulo">Questão ${exState.atual + 1} de ${total}</p>
      </div>
      <div class="status">
        <span class="dificuldade">${q.dificuldade}</span>
        <span class="xp"><i class="bi bi-star"></i> ${exState.xp}</span>
        <span class="vidas"><i class="bi bi-heart"></i> ${exState.vidas}</span>
      </div>
    </div>
    <div class="barra"><div class="barra-fill" style="width:${((exState.atual + 1) / total) * 100}%"></div></div>
    <div class="questao-card">
      <h2>${escapeHtml(q.pergunta)}</h2>
      <div class="alternativas">
        ${q.alternativas
          .map(
            (a, i) => `<button class="alternativa ${altCls(i)}"
              ${exState.respondido ? "disabled" : ""} onclick="selecionarAlternativa(${i})">
              ${escapeHtml(a.texto)}
            </button>`
          )
          .join("")}
      </div>
      ${exState.respondido ? resultadoHtml : '<button class="responder" onclick="responderQuestao()">Responder</button>'}
    </div>`;
}

/**
 * Seleciona uma alternativa (índice i) sem enviar para a API
 * Apenas atualiza o estado visual
 * @param {number} i - Índice da alternativa selecionada
 */
function selecionarAlternativa(i) {
  if (exState.respondido) return;
  exState.selecionada = i;
  renderQuestao();
}

/**
 * Envia a resposta da questão atual para a API
 * Atualiza estado: acertos/erros, XP, vidas e conquistas desbloqueadas
 * Se o usuário errou, perde 1 vida
 */
async function responderQuestao() {
  if (exState.selecionada === null || exState.enviando) return;
  const q = exState.lista[exState.atual];
  exState.enviando = true;
  let erroMsg = null;

  try {
    const data = await apiFetch(`/exercicios/${q.id}/responder/`, {
      method: "POST",
      body: JSON.stringify({ alternativa_index: exState.selecionada }),
    });

    exState.respondido = true;
    exState.resultado = data;

    if (data.acertou) {
      exState.acertos++;
      exState.xp += data.xp_ganho;
    } else {
      exState.erros++;
      exState.vidas--;
    }

    // Registra conquistas desbloqueadas
    if (data.desbloqueadas && data.desbloqueadas.length) {
      exState.desbloqueadas.push(...data.desbloqueadas);
    }
  } catch (e) {
    erroMsg = (e && e.detail) || "Não foi possível enviar a resposta. Tente novamente.";
  } finally {
    exState.enviando = false;
    renderQuestao();
    if (erroMsg) mostrarMensagem("erro", erroMsg);
  }
}

/**
 * Avança para a próxima questão
 * Reseta seleção e estado de resposta
 */
function proximaQuestao() {
  exState.atual++;
  exState.selecionada = null;
  exState.respondido = false;
  exState.resultado = null;
  renderQuestao();
}

/** Finaliza os exercícios e mostra tela de resultado */
function finalizarExercicios() {
  exState.fim = true;
  renderQuestao();
}

/**
 * Renderiza a tela final dos exercícios
 * Mostra: resumo de acertos/erros, XP ganho e conquistas desbloqueadas
 */
function renderFimExercicios() {
  const el = document.getElementById("page-content");
  const novas = exState.desbloqueadas;

  el.innerHTML = `
    <div class="resultado-final">
      <h1>Resultado</h1>
      ${novas.length ? `<div class="novas-conquistas">
        <h3><i class="bi bi-trophy"></i> Conquistas desbloqueadas!</h3>
        ${novas.map((c) => `<p>${escapeHtml(c.nome)} (+${c.xp_recompensa} XP)</p>`).join("")}
      </div>` : ""}
      <div class="resultado-xp"><i class="bi bi-star"></i> ${exState.xp} XP</div>
      <h2>${exState.acertos}/${exState.lista.length}</h2>
      <p>Você acertou ${exState.acertos} ${exState.acertos === 1 ? "questão" : "questões"}.</p>
      <div class="resultado-resumo">
        <span>✅ ${exState.acertos} acertos</span>
        <span>❌ ${exState.erros} erros</span>
        <span>💪 ${exState.xp} XP ganhos</span>
      </div>
      <button class="proxima" onclick="window.location.href='dashboard.html'">Voltar ao início <i class="bi bi-arrow-right"></i></button>
    </div>`;
}

// =============================================================================
// REVISÕES (REPETIÇÃO ESPAÇADA)
// =============================================================================

/**
 * Estado global das revisões
 * Similar ao exState, mas sem sistema de vidas
 * Revisões são questões que o usuário errou anteriormente
 */
const revState = {
  lista: [],
  atual: 0,
  selecionada: null,
  respondido: false,
  resultado: null,
  desbloqueadas: [],
  enviando: false,
  fim: false,
};

/**
 * Carrega as revisões pendentes para o dia
 * Se não houver revisões, mostra mensagem orientativa
 */
async function loadRevisoes() {
  await layout();
  const el = document.getElementById("page-content");

  let lista;
  try {
    lista = await apiFetch("/revisoes/");
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar suas revisões. Verifique sua conexão.",
      "loadRevisoes()",
    );
    return;
  }

  if (!lista.length) {
    el.innerHTML = `
      <div class="revisao-vazio">
        <i class="bi bi-arrow-repeat"></i>
        <h1>Revisões 🧠</h1>
        <p>Nenhuma revisão pendente hoje. Questões erradas voltam amanhã e, conforme você acerta, o intervalo de revisão aumenta até você dominar o conteúdo.</p>
        <a class="btn" href="materias.html">Ir para as matérias</a>
      </div>`;
    return;
  }

  Object.assign(revState, {
    lista,
    atual: 0,
    selecionada: null,
    respondido: false,
    resultado: null,
    desbloqueadas: [],
    enviando: false,
    fim: false,
  });
  renderRevisao();
}

/**
 * Renderiza a questão de revisão atual
 * Estrutura similar ao renderQuestao dos exercícios, mas sem vidas
 */
function renderRevisao() {
  const el = document.getElementById("page-content");
  if (revState.fim) {
    renderFimRevisao();
    return;
  }

  const q = revState.lista[revState.atual];
  const total = revState.lista.length;
  const res = revState.resultado;

  // Marca a alternativa correta e a errada (após responder)
  const altCls = (i) => {
    if (!revState.respondido) return revState.selecionada === i ? "selecionada" : "";
    if (i === res.alternativa_correta_index) return "correta";
    if (i === revState.selecionada && !res.acertou) return "errada";
    return "";
  };

  const resultadoHtml = res
    ? `<div class="resultado ${res.acertou ? "correto" : "errado"}">
        <h3>${res.acertou ? "<i class='bi bi-check-lg'></i> Resposta correta!" : "<i class='bi bi-x-lg'></i> Resposta incorreta"}</h3>
        <p>${escapeHtml(res.explicacao)}</p>
        <p class="xp-ganho">+${res.acertou ? res.xp_ganho : 0} XP</p>
      </div>
      <button class="proxima" onclick="${revState.atual < total - 1 ? "proximaRevisao()" : "finalizarRevisao()"}">
        ${revState.atual < total - 1 ? "Próxima" : "Ver resultado"} <i class="bi bi-arrow-right"></i>
      </button>`
    : "";

  el.innerHTML = `
    <div class="topo-exercicio">
      <div>
        <h1>Revisões</h1>
        <p class="subtitulo">Questão ${revState.atual + 1} de ${total}</p>
      </div>
      <div class="status"><span class="xp"><i class="bi bi-star"></i> ${q.xp_recompensa} XP</span></div>
    </div>
    <div class="barra"><div class="barra-fill" style="width:${((revState.atual + 1) / total) * 100}%"></div></div>
    <div class="questao-card">
      <h2>${escapeHtml(q.pergunta)}</h2>
      <div class="alternativas">
        ${q.alternativas
          .map(
            (a, i) => `<button class="alternativa ${altCls(i)}"
              ${revState.respondido ? "disabled" : ""} onclick="selecionarRevisao(${i})">
              ${escapeHtml(a.texto)}
            </button>`
          )
          .join("")}
      </div>
      ${revState.respondido ? resultadoHtml : '<button class="responder" onclick="responderRevisao()">Responder</button>'}
    </div>`;
}

/** Seleciona uma alternativa na revisão (atualiza estado visual) */
function selecionarRevisao(i) {
  if (revState.respondido) return;
  revState.selecionada = i;
  renderRevisao();
}

/** Envia a resposta da revisão para a API e atualiza estado */
async function responderRevisao() {
  if (revState.selecionada === null || revState.enviando) return;
  const q = revState.lista[revState.atual];
  revState.enviando = true;
  let erroMsg = null;

  try {
    const data = await apiFetch(`/exercicios/${q.id}/responder/`, {
      method: "POST",
      body: JSON.stringify({ alternativa_index: revState.selecionada }),
    });

    revState.respondido = true;
    revState.resultado = data;
    if (data.desbloqueadas && data.desbloqueadas.length) {
      revState.desbloqueadas.push(...data.desbloqueadas);
    }
  } catch (e) {
    erroMsg = (e && e.detail) || "Não foi possível enviar a resposta. Tente novamente.";
  } finally {
    revState.enviando = false;
    renderRevisao();
    if (erroMsg) mostrarMensagem("erro", erroMsg);
  }
}

/** Avança para a próxima questão de revisão */
function proximaRevisao() {
  revState.atual++;
  revState.selecionada = null;
  revState.respondido = false;
  revState.resultado = null;
  renderRevisao();
}

/** Finaliza a revisão e mostra tela de resultado */
function finalizarRevisao() {
  revState.fim = true;
  renderRevisao();
}

/** Renderiza a tela final da revisão com resumo */
function renderFimRevisao() {
  const el = document.getElementById("page-content");
  const novas = revState.desbloqueadas;

  el.innerHTML = `
    <div class="resultado-final">
      <h1>Revisão concluída</h1>
      ${novas.length ? `<div class="novas-conquistas">
        <h3><i class="bi bi-trophy"></i> Conquistas desbloqueadas!</h3>
        ${novas.map((c) => `<p>${escapeHtml(c.nome)} (+${c.xp_recompensa} XP)</p>`).join("")}
      </div>` : ""}
      <div class="resultado-xp"><i class="bi bi-star"></i> ${revState.lista.length} ${revState.lista.length === 1 ? "questão" : "questões"} revisada(s)</div>
      <button class="proxima" onclick="window.location.href='dashboard.html'">Voltar ao início <i class="bi bi-arrow-right"></i></button>
    </div>`;
}

// =============================================================================
// ENEM / VESTIBULAR (QUESTÕES REAIS VIA api.enem.dev)
// =============================================================================

/** Estado global do treino do ENEM */
const enemState = {
  provas: [],          // Provas disponíveis retornadas pela API
  status: null,        // Estatísticas do usuário no ENEM
  ano: null,           // Ano da prova selecionada
  disciplina: null,    // Disciplina selecionada
  questoes: [],        // Questões carregadas da prova escolhida
  atuais: [],          // Lote atual do treino (sequência embaralhada)
  atual: 0,            // Índice da questão atual no lote
  selecionada: null,   // Letra selecionada pelo usuário
  respondido: false,   // Se a questão atual já foi respondida
  resultado: null,     // Dados retornados pelo backend
  acertos: 0,
  erros: 0,
  enviando: false,     // Se há uma resposta em andamento (anti duplo-clique)
};

/**
 * Converte o contexto (markdown simples) de uma questão do ENEM em HTML.
 * - Escapa HTML para prevenir XSS
 * - Converte imagens "![](url)" em <img>
 * - Converte quebras de linha em <br>
 *
 * @param {string} contexto - Texto do contexto da questão
 * @returns {string} HTML seguro para renderização
 */
function contextoEnemHtml(contexto) {
  return escapeHtml(contexto || "")
    .replace(/\r\n/g, "\n")
    // Remove o placeholder quebrado que a API usa no lugar da figura real
    .replace(/!\[[^\]]*\]\(https?:\/\/enem\.dev\/broken-image\.svg\)/g, "")
    // Converte imagens "![](url)" em <img>
    .replace(/!\[[^\]]*\]\((https?:\/\/[^)\s]+)\)/g, `<img class="questao-fig" src="$1" alt="Imagem da questão">`)
    // Negrito simples (**texto**) da API em <strong>
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\n/g, "<br>");
}

/**
 * Monta o HTML completo do enunciado de uma questão do ENEM:
 * texto de contexto, figuras reais (files) e o título quando significativo.
 * Evita exibir o rótulo genérico "Questão N - ENEM YYYY" como enunciado.
 *
 * @param {Object} q - Questão completa (context, files, title, alternativas)
 * @returns {string} HTML do enunciado
 */
function enunciadoEnemHtml(q) {
  const partes = [];
  const contexto = (q.context || "").trim();
  if (contexto) partes.push(`<p class="enunciado-texto">${contextoEnemHtml(contexto)}</p>`);

  (q.files || []).forEach((f) => {
    const src = typeof f === "string" ? f : (f && (f.url || f.src)) || "";
    if (src) partes.push(`<img class="questao-fig" src="${escapeHtml(src)}" alt="Figura da questão">`);
  });

  const titulo = (q.title || "").trim();
  if (titulo && !/^Quest[aã]o\s+\d+(\s*-\s*ENEM\s*\d+)?$/i.test(titulo)) {
    partes.push(`<p class="enunciado-titulo">${escapeHtml(titulo)}</p>`);
  }
  return partes.join("");
}

/** Embaralha um array (Fisher–Yates) e retorna uma cópia */
function embaralhar(lista) {
  const a = [...lista];
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/**
 * Primeira função chamada pela página enem.html.
 * Monta o layout e carrega a tela de configuração do simulado.
 */
async function loadEnem() {
  await layout();
  await carregarSetupEnem();
}

/**
 * Carrega e renderiza a tela de setup do simulado do ENEM.
 * Mostra as estatísticas do usuário, o seletor de ano/prova e de disciplina.
 */
async function carregarSetupEnem() {
  const el = document.getElementById("page-content");
  el.innerHTML = `
    <h1>Vestibular</h1>
    <p class="subtitulo">Treine com questões reais do ENEM.</p>
    ${loaderHTML()}`;

  const [provas, status] = await Promise.all([
    apiFetch("/enem/provas/"),
    apiFetch("/enem/status/"),
  ]).catch(() => [null, null]);

  if (!provas) {
    el.innerHTML = `
      <h1>Vestibular</h1>
      <p class="subtitulo">Não foi possível carregar as provas agora. Tente novamente em instantes.</p>
      <button class="btn" onclick="carregarSetupEnem()">Tentar de novo</button>`;
    return;
  }

  // Ordena provas da mais recente para a mais antiga
  enemState.provas = [...provas].sort((a, b) => b.year - a.year);
  enemState.status = status || enemState.status || null;
  enemState.ano = null;
  enemState.disciplina = null;

  const st = enemState.status || { total: 0, acertos: 0, erros: 0, precisao: 0 };

  el.innerHTML = `
    <h1>Vestibular</h1>
    <p class="subtitulo">Treine com questões reais do ENEM. Cada acerto vale +10 XP!</p>
    <section class="enem-stats">
      ${statCard("bi-collection", "Questões respondidas", st.total, `${st.total === 1 ? "questão" : "questões"} até aqui`)}
      ${statCard("bi-check-circle", "Acertos", st.acertos, `${st.erros} erros`)}
      ${statCard("bi-bullseye", "Precisão", `${st.precisao}%`, "no vestibular")}
    </section>
    <div class="enem-setup">
      <div class="step-label"><span class="step-num">1</span> Escolha o ano da prova</div>
      <div class="enem-years" id="enem-anos">
        ${enemState.provas.map((p) => `<button class="chip-select" onclick="escolherAnoEnem(${p.year})">ENEM ${p.year}</button>`).join("")}
      </div>
      <div class="step-label"><span class="step-num">2</span> Escolha a disciplina</div>
      <div class="enem-disciplinas" id="enem-disciplinas">
        <button class="chip-select" disabled>Selecione o ano primeiro</button>
      </div>
      <button class="btn primary btn-lg" id="btn-iniciar-enem" onclick="iniciarEnem()" disabled>Começar simulado <i class="bi bi-play-fill"></i></button>
      <p class="enem-dica"><i class="bi bi-info-circle"></i> Você responderá até 10 questões por simulado. Questões já acertadas não dão XP novamente.</p>
    </div>`;
}

/**
 * Seleciona o ano da prova no setup e carrega as disciplinas disponíveis.
 * Cada disciplina é um objeto {value, label} retornado pela API.
 * @param {number} ano - Ano da prova (ex: 2023)
 */
function escolherAnoEnem(ano) {
  enemState.ano = ano;
  enemState.disciplina = null;

  const prova = enemState.provas.find((p) => p.year === ano);
  const disciplinas = (prova && prova.disciplines) || [];

  // Marca o chip selecionado
  document.querySelectorAll("#enem-anos .chip-select").forEach((c) => {
    c.classList.toggle("selecionado", parseInt(c.textContent.replace(/\D/g, ""), 10) === ano);
  });

  // Renderiza as disciplinas da prova escolhida
  const cont = document.getElementById("enem-disciplinas");
  cont.innerHTML = disciplinas.length
    ? disciplinas
        .map((d) => {
          const val = d.value || String(d);
          const lbl = d.label || val;
          return `<button class="chip-select" onclick="escolherDisciplinaEnem('${escapeHtml(val).replace(/'/g, "&#39;")}')">${escapeHtml(lbl)}</button>`;
        })
        .join("")
    : '<button class="chip-select" disabled>Todas as disciplinas</button>';

  atualizarBotaoIniciar();
}

/**
 * Seleciona a disciplina no setup e habilita o botão de iniciar.
 * @param {string} valor - Value/slug da disciplina (ex: "matematica")
 */
function escolherDisciplinaEnem(valor) {
  enemState.disciplina = valor;
  document.querySelectorAll("#enem-disciplinas .chip-select").forEach((c) => {
    c.classList.toggle("selecionado", c.getAttribute("onclick").includes(`'${valor}'`));
  });
  atualizarBotaoIniciar();
}

/** Habilita/desabilita o botão de iniciar com base nas seleções */
function atualizarBotaoIniciar() {
  const botao = document.getElementById("btn-iniciar-enem");
  if (botao) botao.disabled = !enemState.ano || !enemState.disciplina;
}

/**
 * Inicia o simulado: busca as questões da prova selecionada na API,
 * embaralha e separa um lote de até 10 questões.
 */
async function iniciarEnem() {
  if (!enemState.ano || !enemState.disciplina) return;
  const el = document.getElementById("page-content");
  el.innerHTML = `<h1>Vestibular</h1><p class="subtitulo">Carregando questões...</p>${loaderHTML()}`;

  try {
    const query = new URLSearchParams({ limit: 200, disciplina: enemState.disciplina }).toString();
    const dados = await apiFetch(`/enem/provas/${enemState.ano}/questoes/?${query}`);

    enemState.questoes = (dados && dados.questions) || [];
    if (!enemState.questoes.length) {
      el.innerHTML = `
        <h1>Vestibular</h1>
        <p class="subtitulo">Não encontramos questões para essa combinação.</p>
        <button class="btn" onclick="carregarSetupEnem()">Voltar ao setup</button>`;
      return;
    }
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar as questões. Verifique se a API do ENEM está disponível.",
      "iniciarEnem()",
    );
    return;
  }

  // Lote embaralhado de até 10 questões
  enemState.atuais = embaralhar(enemState.questoes).slice(0, 10);
  enemState.atual = 0;
  enemState.selecionada = null;
  enemState.respondido = false;
  enemState.resultado = null;
  enemState.acertos = 0;
  enemState.erros = 0;
  enemState.enviando = false;

  renderEnemQuestao();
}

/**
 * Renderiza a questão atual do treino do ENEM.
 * Mostra o contexto (com imagens), as alternativas e o resultado após responder.
 */
function renderEnemQuestao() {
  const el = document.getElementById("page-content");
  const q = enemState.atuais[enemState.atual];
  const total = enemState.atuais.length;
  const res = enemState.resultado;

  const altCls = (letra) => {
    if (!enemState.respondido) return enemState.selecionada === letra ? "selecionada" : "";
    if (letra === res.alternativa_correta) return "correta";
    if (letra === enemState.selecionada && !res.acertou) return "errada";
    return "";
  };

  const textoAlternativas = (alternativas) =>
    alternativas
      .map(
        (a) => `<button class="alternativa enem-alt ${altCls(a.letter)}"
           ${enemState.respondido ? "disabled" : ""} onclick="selecionarEnemAlternativa('${a.letter}')">
           <span class="enem-letra">${a.letter}</span>
           <span class="enem-texto">${escapeHtml(a.text)}</span>
         </button>`
      )
      .join("");

  const resultadoHtml = res
    ? `<div class="resultado ${res.acertou ? "correto" : "errado"}">
        <h3>${res.acertou ? "<i class='bi bi-check-lg'></i> Resposta correta!" : "<i class='bi bi-x-lg'></i> Resposta incorreta"}</h3>
        ${res.ja_respondida ? "<p>Você já tinha respondido esta questão — sem XP desta vez.</p>" : ""}
        ${enemState.atual < total - 1
          ? `<button class="proxima" onclick="proximaEnemQuestao()">Próxima questão <i class="bi bi-arrow-right"></i></button>`
          : `<button class="proxima" onclick="finalizarEnem()">Ver resultado <i class="bi bi-arrow-right"></i></button>`}
      </div>
      ${res.desbloqueadas && res.desbloqueadas.length ? `<div class="novas-conquistas">
        <h3><i class="bi bi-trophy"></i> Conquistas desbloqueadas!</h3>
        ${res.desbloqueadas.map((c) => `<p>${escapeHtml(c.nome)} (+${c.xp_recompensa} XP)</p>`).join("")}
      </div>` : ""}`
    : "";

  // Estado dos erros/acertos para leitura na tela final
  enemState.acertos = enemState.acertos || 0;
  enemState.erros = enemState.erros || 0;

  el.innerHTML = `
    <div class="topo-exercicio">
      <div>
        <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
          <h1 style="margin:0">Vestibular</h1>
          <span class="enem-badge-ano"><i class="bi bi-mortarboard"></i> ENEM ${enemState.ano}</span>
        </div>
        <p class="subtitulo">Questão ${enemState.atual + 1} de ${total}</p>
      </div>
      <div class="status">
        <span class="dificuldade">${escapeHtml(enemState.disciplina)}</span>
        <span class="xp"><i class="bi bi-star"></i> ${enemState.acertos * 10}</span>
      </div>
    </div>
    <div class="barra"><div class="barra-fill" style="width:${((enemState.atual + 1) / total) * 100}%"></div></div>
    <div class="questao-card">
      <div class="enem-badge-ano" style="margin-bottom:14px"><i class="bi bi-question-lg"></i> Questão ${q.index}</div>
      <div class="enunciado">${enunciadoEnemHtml(q)}</div>
      ${q.alternativesIntroduction ? `<p class="enem-intro">${escapeHtml(q.alternativesIntroduction)}</p>` : ""}
      <div class="alternativas enem-alt-group">
        ${textoAlternativas(q.alternatives || [])}
      </div>
      ${enemState.respondido ? resultadoHtml : '<button class="responder" onclick="responderEnemQuestao()">Responder</button>'}
    </div>`;
}

/** Seleciona uma alternativa do ENEM (apenas visual, antes de enviar) */
function selecionarEnemAlternativa(letra) {
  if (enemState.respondido) return;
  enemState.selecionada = letra;
  renderEnemQuestao();
}

/**
 * Envia a resposta da questão atual para o backend, que verifica a questão
 * na API do ENEM e distribui XP (10 por acerto — apenas na primeira vez).
 */
async function responderEnemQuestao() {
  if (!enemState.selecionada || enemState.enviando) return;
  const q = enemState.atuais[enemState.atual];
  enemState.enviando = true;

  try {
    const data = await apiFetch("/enem/responder/", {
      method: "POST",
      body: JSON.stringify({
        ano: enemState.ano,
        indice: q.index,
        alternativa: enemState.selecionada,
      }),
    });

    enemState.respondido = true;
    enemState.resultado = data;
    if (data && data.acertou && !data.ja_respondida) enemState.acertos++;
    if (data && !data.acertou) enemState.erros++;
    renderEnemQuestao();
  } catch (e) {
    mostrarMensagem("erro", (e && e.detail) || (e && e.erro) || "Não foi possível enviar a resposta. Verifique se a API do ENEM está disponível.");
  } finally {
    enemState.enviando = false;
  }
}

/** Avança para a próxima questão do lote */
function proximaEnemQuestao() {
  enemState.atual++;
  enemState.selecionada = null;
  enemState.respondido = false;
  enemState.resultado = null;
  renderEnemQuestao();
}

/** Finaliza o simulado e mostra o resumo (reutiliza estilo de resultado-final) */
function finalizarEnem() {
  const el = document.getElementById("page-content");
  const total = enemState.atuais.length;
  el.innerHTML = `
    <div class="resultado-final">
      <h1>Simulado concluído</h1>
      <div class="resultado-xp"><i class="bi bi-mortarboard"></i> ENEM ${enemState.ano} · ${escapeHtml(enemState.disciplina)}</div>
      <h2>${enemState.acertos}/${total}</h2>
      <div class="resultado-resumo">
        <span><i class="bi bi-check-circle"></i> ${enemState.acertos} acertos</span>
        <span><i class="bi bi-x-circle"></i> ${enemState.erros} erros</span>
        <span><i class="bi bi-star"></i> ${enemState.acertos * 10} XP ganhos</span>
      </div>
      <button class="proxima" onclick="carregarSetupEnem()">Fazer outro simulado <i class="bi bi-arrow-repeat"></i></button>
    </div>`;
}

// =============================================================================
// CONQUISTAS (BADGES / INSÍGNIAS)
// =============================================================================

/**
 * Gera o HTML de um cartão de conquista
 * Mostra ícone de troféu (desbloqueada) ou cadeado (bloqueada)
 *
 * @param {Object} c - Objeto conquista
 * @returns {string} HTML do cartão
 */
function conquistaCard(c) {
  return `<div class="conquista-card ${c.desbloqueada ? "desbloqueada" : "bloqueada"}">
    <div class="conquista-icone"><i class="bi ${c.desbloqueada ? "bi-trophy" : "bi-lock"}"></i></div>
    <h3>${escapeHtml(c.nome)}</h3>
    <p>${escapeHtml(c.descricao)}</p>
    ${c.xp_recompensa > 0 ? `<span class="conquista-xp">+${c.xp_recompensa} XP</span>` : ""}
  </div>`;
}

/**
 * Carrega e renderiza a página de conquistas
 * Mostra total desbloqueadas e grade com todas as conquistas
 */
async function loadConquistas() {
  await layout();
  const el = document.getElementById("page-content");
  try {
    const lista = await apiFetch("/conquistas/");
    const desbloqueadas = lista.filter((c) => c.desbloqueada).length;
    el.innerHTML = `
      <h1>Conquistas</h1>
      <p class="subtitulo">${desbloqueadas} de ${lista.length} desbloqueadas</p>
      <div class="conquistas-grade">${lista.map(conquistaCard).join("")}</div>`;
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar suas conquistas.",
      "loadConquistas()",
    );
  }
}

// =============================================================================
// FAVORITOS
// =============================================================================

/**
 * Gera o HTML de um item de aula favoritada
 * Mostra informações da aula com botão para remover favorito e abrir aula
 *
 * @param {Object} a - Objeto aula
 * @returns {string} HTML do item
 */
function favoritoItem(a) {
  return `<div class="favorito-item">
    <div class="favorito-icone">${a.concluida ? "✓" : "📖"}</div>
    <div class="favorito-info">
      <h3>${escapeHtml(a.titulo)}</h3>
      <p>${escapeHtml(a.descricao)}</p>
      <span class="favorito-meta">+${a.xp_recompensa} XP · ${a.dificuldade}</span>
    </div>
    <div class="favorito-acoes">
      <button class="remover" title="Remover dos favoritos" onclick="desfavoritar(${a.id})"><i class="bi bi-heart-fill"></i></button>
      <button class="abrir" onclick="window.location.href='aula.html?id=${a.id}'">Abrir <i class="bi bi-arrow-right"></i></button>
    </div>
  </div>`;
}

/**
 * Carrega e renderiza a lista de aulas favoritas
 * Se não houver favoritos, mostra mensagem e link para matérias
 */
async function loadFavoritos() {
  await layout();
  const el = document.getElementById("page-content");
  let lista;
  try {
    lista = await apiFetch("/favoritos/");
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar seus favoritos.",
      "loadFavoritos()",
    );
    return;
  }

  if (!lista.length) {
    el.innerHTML = `
      <div class="favoritos-vazio">
        <i class="bi bi-heart"></i>
        <p>Você ainda não favoritou nenhuma aula.</p>
        <a class="btn" href="materias.html">Explorar matérias</a>
      </div>`;
    return;
  }

  el.innerHTML = `
    <h1>Favoritos</h1>
    <p class="subtitulo">Suas aulas salvas para estudar depois.</p>
    <div class="favoritos-lista">${lista.map(favoritoItem).join("")}</div>`;
}

/**
 * Remove uma aula dos favoritos e recarrega a lista
 * @param {number} id - ID da aula a ser desfavoritada
 */
async function desfavoritar(id) {
  try {
    await apiFetch(`/aulas/${id}/favoritar/`, { method: "POST" });
  } catch (e) {
    mostrarMensagem("erro", (e && e.detail) || "Não foi possível remover o favorito.");
  }
  loadFavoritos();
}

// =============================================================================
// PERFIL DO USUÁRIO
// =============================================================================

/**
 * Gera o HTML de um item do histórico de atividades
 *
 * @param {Object} h - Objeto histórico com tipo, descricao, xp, data
 * @returns {string} HTML do item
 */
function historicoItem(h) {
  return `<div class="historico-item">
    <span class="tipo">${h.tipo}</span>
    <p>${escapeHtml(h.descricao)}</p>
    ${h.xp ? `<span class="xp">+${h.xp} XP</span>` : ""}
    <small>${formatData(h.data)}</small>
  </div>`;
}

/**
 * Carrega e renderiza a página de perfil do usuário
 *
 * Exibe:
 * - Avatar com iniciais do nome
 * - Estatísticas (XP, streak, conquistas)
 * - Meta diária de XP (editável)
 * - Progresso por matéria
 * - Resumo de estudos (aulas, favoritos, anotações, precisão)
 * - Conquistas recentes e próximas
 * - Histórico de atividades
 * - Botão de logout
 */
async function loadPerfil() {
  await layout();
  const el = document.getElementById("page-content");
  let data;
  try {
    data = await apiFetch("/perfil/");
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      "Não foi possível carregar seu perfil.",
      "loadPerfil()",
    );
    return;
  }
  const u = data.usuario;
  const ni = u.nivel_info;

  // Gera iniciais do nome para o avatar (máximo 2 letras)
  const iniciais = (u.nome || "?")
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p[0])
    .join("")
    .toUpperCase();

  // Separa conquistas desbloqueadas e próximas
  const recentes = data.conquistas.filter((c) => c.desbloqueada).slice(0, 6);
  const proximas = data.conquistas.filter((c) => !c.desbloqueada).slice(0, 6);
  const historico = data.historico.slice(-10).reverse(); // Últimos 10, em ordem decrescente
  const conquistadas = data.conquistas.filter((c) => c.desbloqueada).length;

  el.innerHTML = `
    <div class="perfil-header">
      <div class="avatar">${escapeHtml(iniciais)}</div>
      <div>
        <h1>${escapeHtml(u.nome)}</h1>
        <p>Nível ${ni.nivel} · ${ni.titulo}</p>
      </div>
    </div>
    <div class="status-cards">
      ${statCard("bi-star", "XP", u.xp, "")}
      ${statCard("bi-fire", "Dias seguidos", u.streak, "")}
      ${statCard("bi-trophy", "Conquistas", conquistadas, "")}
    </div>
    <div class="meta-diaria">
      <div class="meta-header">
        <h2><i class="bi bi-bullseye"></i> Meta diária</h2>
        <span>${u.xp_hoje}/${u.meta_diaria_xp} XP</span>
      </div>
      <div class="barra"><div class="barra-fill" style="width:${Math.min(100, Math.round((u.xp_hoje / u.meta_diaria_xp) * 100))}%"></div></div>
      <label for="meta-select">Meta diária (XP):</label>
      <select id="meta-select" onchange="atualizarMeta(this.value)">
        ${[25, 50, 75, 100, 150, 200]
          .map((v) => `<option value="${v}" ${v === u.meta_diaria_xp ? "selected" : ""}>${v}</option>`)
          .join("")}
      </select>
    </div>
    <h2 class="secao">Progresso</h2>
    ${data.materias
      .map(
        (m) => `<div class="materia-progresso">
          <div class="linha"><span>${m.icone} ${escapeHtml(m.nome)}</span><span>${m.progresso}%</span></div>
          <div class="progress-container"><div class="progress" style="width:${m.progresso}%"></div></div>
        </div>`
      )
      .join("")}
    <h2 class="secao">Resumo de estudos</h2>
    <div class="resumo">
      ${statCard("bi-check-circle", "Aulas concluídas", data.aulas_concluidas, "")}
      ${statCard("bi-book", "Aulas favoritas", data.favoritos, "")}
      ${statCard("bi-clock", "Anotações", data.anotacoes, "")}
      ${statCard("bi-bullseye", "Precisão em exercícios", `${u.precisao}%`, "")}
    </div>
    <h2 class="secao">Conquistas recentes</h2>
    <div>
      ${recentes.length
        ? recentes.map((c) => `<span class="conquista-chip"><i class="bi bi-trophy"></i> ${escapeHtml(c.nome)}</span>`).join("")
        : '<p class="vazio">Nenhuma conquista ainda. Estude para desbloquear a primeira!</p>'}
    </div>
    <h2 class="secao">Histórico recente</h2>
    ${historico.length ? historico.map(historicoItem).join("") : '<p class="vazio">Seu histórico aparecerá aqui.</p>'}
    <h2 class="secao">Próximas conquistas</h2>
    <div>
      ${proximas.map((c) => `<span class="conquista-chip bloqueada"><i class="bi bi-star"></i> ${escapeHtml(c.nome)}</span>`).join("")}
    </div>
    <div class="sair"><button class="logout" onclick="logout()">Sair da conta</button></div>`;
}

/**
 * Atualiza a meta diária de XP do usuário
 * Envia requisição PUT para o perfil
 * @param {string} valor - Novo valor da meta (string do select)
 */
async function atualizarMeta(valor) {
  try {
    await apiFetch("/perfil/", {
      method: "PUT",
      body: JSON.stringify({ meta_diaria_xp: parseInt(valor, 10) }),
    });
    mostrarMensagem("sucesso", "Meta diária atualizada!");
  } catch (e) {
    mostrarMensagem("erro", (e && e.detail) || "Não foi possível atualizar a meta.");
  }
}

// =============================================================================
// CURRÍCULO — WIZARD DE SELEÇÃO PROGRESSIVA
// =============================================================================

/** Estado do wizard de currículo */
let curriculoState = {
  nivel: null,        // codigo do nivel (fundamental, medio, superior)
  curriculos: [],     // lista de curriculos filtrados por nivel
  curriculo: null,    // curriculo selecionado
  etapas: [],         // etapas do curriculo selecionado
  etapa: null,        // etapa selecionada
  instituicoes: [],   // para superior
  instituicao: null,  // para superior
  cursos: [],         // para superior
  curso: null,        // para superior
};

/**
 * Carrega e renderiza a página de seleção de currículo
 */
async function loadCurriculo() {
  await layout();
  const el = document.getElementById("page-content");

  const user = getUser() || {};
  const nivelAtual = user.nivel || "Ensino Médio";

  el.innerHTML = `
    <h1>Currículo</h1>
    <p class="subtitulo">Selecione o currículo que você estuda. Isso ajuda a personalizar seu conteúdo.</p>
    <div id="curriculo-wizard">${loaderHTML()}</div>`;

  try {
    const curriculos = await apiFetch("/curricula/");
    curriculoState.curriculos = curriculos;
    renderCurriculoNiveis(nivelAtual);
  } catch (e) {
    document.getElementById("curriculo-wizard").innerHTML = erroPaginaHTML(
      "Não foi possível carregar os currículos. Verifique sua conexão.",
      "loadCurriculo()",
    );
  }
}

/**
 * Renderiza o passo 1: seleção de nível
 */
function renderCurriculoNiveis(nivelAtual) {
  const el = document.getElementById("curriculo-wizard");
  const niveis = [
    { codigo: "fundamental", nome: "Ensino Fundamental", icon: "bi-journal-richtext", desc: "1º ao 9º ano" },
    { codigo: "medio", nome: "Ensino Médio", icon: "bi-mortarboard", desc: "1ª à 3ª série" },
    { codigo: "superior", nome: "Ensino Superior", icon: "bi-building", desc: "Graduação e pós-graduação" },
  ];

  el.innerHTML = `
    <div class="wizard-steps">
      <span class="wizard-step active">1. Nível</span>
      <span class="wizard-step">2. Currículo</span>
      <span class="wizard-step">3. Etapa</span>
    </div>
    <div class="curriculo-niveis">
      ${niveis.map(n => `
        <button class="card curriculo-nivel" onclick="curriculoSelecionarNivel('${n.codigo}')">
          <div class="curriculo-nivel-icon"><i class="bi ${n.icon}"></i></div>
          <h3>${n.nome}</h3>
          <p>${n.desc}</p>
        </button>
      `).join("")}
    </div>`;
}

/**
 * Passo 1 → 2: Usuário selecionou o nível
 */
async function curriculoSelecionarNivel(codigo) {
  curriculoState.nivel = codigo;
  const el = document.getElementById("curriculo-wizard");

  if (codigo === "superior") {
    el.innerHTML = loaderHTML();
    try {
      const [insts, curriculos] = await Promise.all([
        apiFetch("/institutions/"),
        apiFetch(`/curricula/?nivel=${codigo}`),
      ]);
      curriculoState.instituicoes = insts;
      curriculoState.curriculos = curriculos;
      renderCurriculoInstituicoes();
    } catch (e) {
      el.innerHTML = erroPaginaHTML("Erro ao carregar instituições.", "loadCurriculo()");
    }
    return;
  }

  const filtrados = curriculoState.curriculos.filter(c => c.nivel && c.nivel.codigo === codigo);
  curriculoState.curriculos = filtrados;

  if (filtrados.length === 1) {
    curriculoState.curriculo = filtrados[0];
    await curriculoCarregarEtapas();
    return;
  }

  renderCurriculoLista(filtrados);
}

/**
 * Renderiza seleção de instituição (Superior)
 */
function renderCurriculoInstituicoes() {
  const el = document.getElementById("curriculo-wizard");
  const insts = curriculoState.instituicoes;

  el.innerHTML = `
    <div class="wizard-steps">
      <span class="wizard-step done">1. Nível</span>
      <span class="wizard-step active">2. Instituição</span>
      <span class="wizard-step">3. Curso</span>
    </div>
    <p class="subtitulo">Escolha a instituição de ensino:</p>
    <div class="curriculo-niveis">
      ${insts.map(i => `
        <button class="card curriculo-nivel" onclick="curriculoSelecionarInstituicao(${i.id})">
          <h3>${escapeHtml(i.sigla || i.nome)}</h3>
          <p>${escapeHtml(i.nome)}</p>
        </button>
      `).join("")}
    </div>`;
}

/**
 * Passo instituição → curso
 */
async function curriculoSelecionarInstituicao(id) {
  curriculoState.instituicao = curriculoState.instituicoes.find(i => i.id === id);
  const el = document.getElementById("curriculo-wizard");
  el.innerHTML = loaderHTML();

  try {
    const cursos = await apiFetch(`/courses/?institution=${id}`);
    curriculoState.cursos = cursos;
    renderCurriculoCursos();
  } catch (e) {
    el.innerHTML = erroPaginaHTML("Erro ao carregar cursos.", "loadCurriculo()");
  }
}

/**
 * Renderiza seleção de curso (Superior)
 */
function renderCurriculoCursos() {
  const el = document.getElementById("curriculo-wizard");
  const cursos = curriculoState.cursos;

  el.innerHTML = `
    <div class="wizard-steps">
      <span class="wizard-step done">1. Nível</span>
      <span class="wizard-step done">2. Instituição</span>
      <span class="wizard-step active">3. Curso</span>
    </div>
    <p class="subtitulo">Escolha o curso na <strong>${escapeHtml(curriculoState.instituicao.sigla)}</strong>:</p>
    <div class="curriculo-niveis">
      ${cursos.map(c => `
        <button class="card curriculo-nivel" onclick="curriculoSelecionarCurso(${c.id})">
          <h3>${escapeHtml(c.nome)}</h3>
          <p>${escapeHtml(c.grau)} · ${c.duracao_semestres} semestres</p>
        </button>
      `).join("")}
    </div>`;
}

/**
 * Passo curso → curriculo associado
 */
async function curriculoSelecionarCurso(cursoId) {
  curriculoState.curso = curriculoState.cursos.find(c => c.id === cursoId);
  const el = document.getElementById("curriculo-wizard");
  el.innerHTML = loaderHTML();

  try {
    const curriculos = await apiFetch(`/curricula/?curso=${cursoId}`);
    if (curriculos.length === 1) {
      curriculoState.curriculo = curriculos[0];
      await curriculoCarregarEtapas();
    } else if (curriculos.length > 1) {
      renderCurriculoLista(curriculos);
    } else {
      el.innerHTML = erroPaginaHTML("Nenhum currículo encontrado para este curso.", "loadCurriculo()");
    }
  } catch (e) {
    el.innerHTML = erroPaginaHTML("Erro ao carregar currículos.", "loadCurriculo()");
  }
}

/**
 * Renderiza lista de currículos (quando há mais de um)
 */
function renderCurriculoLista(curriculos) {
  const el = document.getElementById("curriculo-wizard");
  el.innerHTML = `
    <div class="wizard-steps">
      <span class="wizard-step done">1. Nível</span>
      <span class="wizard-step active">2. Currículo</span>
      <span class="wizard-step">3. Etapa</span>
    </div>
    <p class="subtitulo">Escolha o currículo:</p>
    <div class="curriculo-niveis">
      ${curriculos.map(c => `
        <button class="card curriculo-nivel" onclick="curriculoSelecionarCurriculo(${c.id})">
          <h3>${escapeHtml(c.nome)}</h3>
          <p>${escapeHtml(c.descricao || c.versao || "")}</p>
        </button>
      `).join("")}
    </div>`;
}

/**
 * Passo currículo → etapas
 */
async function curriculoSelecionarCurriculo(id) {
  curriculoState.curriculo = curriculoState.curriculos.find(c => c.id === id);
  await curriculoCarregarEtapas();
}

/**
 * Carrega etapas do currículo selecionado e renderiza o passo 3
 */
async function curriculoCarregarEtapas() {
  const el = document.getElementById("curriculo-wizard");
  el.innerHTML = loaderHTML();

  try {
    const detalhe = await apiFetch(`/curricula/${curriculoState.curriculo.id}/`);
    curriculoState.etapas = detalhe.etapas || [];

    if (curriculoState.etapas.length === 0) {
      await curriculoSalvar(null);
      return;
    }

    renderCurriculoEtapas();
  } catch (e) {
    el.innerHTML = erroPaginaHTML("Erro ao carregar etapas do currículo.", "loadCurriculo()");
  }
}

/**
 * Renderiza seleção de etapa (ano/série ou semestre)
 */
function renderCurriculoEtapas() {
  const el = document.getElementById("curriculo-wizard");
  const etapas = curriculoState.etapas;

  el.innerHTML = `
    <div class="wizard-steps">
      <span class="wizard-step done">1. Nível</span>
      <span class="wizard-step done">2. Currículo</span>
      <span class="wizard-step active">3. Etapa</span>
    </div>
    <p class="subtitulo">Em qual etapa do <strong>${escapeHtml(curriculoState.curriculo.nome)}</strong> você está?</p>
    <div class="curriculo-niveis">
      ${etapas.map(e => `
        <button class="card curriculo-nivel" onclick="curriculoSalvar(${e.id})">
          <h3>${escapeHtml(e.nome)}</h3>
          <p>${escapeHtml(e.tipo)}</p>
        </button>
      `).join("")}
    </div>`;
}

/**
 * Salva a seleção de currículo no perfil (PUT /api/perfil/)
 */
async function curriculoSalvar(etapaId) {
  const el = document.getElementById("curriculo-wizard");
  el.innerHTML = loaderHTML();

  try {
    await apiFetch("/perfil/", {
      method: "PUT",
      body: JSON.stringify({
        curriculum_id: curriculoState.curriculo.id,
        etapa_academica_id: etapaId,
      }),
    });

    el.innerHTML = `
      <div class="revisao-vazio">
        <i class="bi bi-check-circle" style="color:var(--green);font-size:3rem"></i>
        <h1>Currículo salvo!</h1>
        <p>${escapeHtml(curriculoState.curriculo.nome)}${etapaId ? " — " + escapeHtml(curriculoState.etapas.find(e => e.id === etapaId)?.nome || "") : ""}</p>
        <button class="btn" onclick="window.location.href='dashboard.html'">Ir para o Dashboard</button>
      </div>`;
  } catch (e) {
    el.innerHTML = erroPaginaHTML(
      (e && e.detail) || "Não foi possível salvar o currículo. Tente novamente.",
      "curriculoSalvar(" + etapaId + ")",
    );
  }
}
