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
 * 9. Conquistas (badges/insignias)
 * 10. Favoritos
 * 11. Perfil do usuário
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
  ["revisoes", "Revisões", "revisao.html", "bi-arrow-repeat"],
  ["conquistas", "Conquistas", "conquistas.html", "bi-trophy"],
  ["favoritos", "Favoritos", "favoritos.html", "bi-heart"],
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
    "materia.html": "materias",    // Detalhe usa mesma chave da listagem
    "exercicios.html": "exercicios",
    "revisao.html": "revisoes",
    "conquistas.html": "conquistas",
    "favoritos.html": "favoritos",
    "perfil.html": "perfil",
  };
  return map[p] || null;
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
  return `
    <aside class="sidebar">
      <div class="sidebar-logo"><i class="bi bi-book-open"></i><span>StudyFlow</span></div>
      <nav>
        ${NAV_ITENS.map(
          ([key, label, href, icon]) =>
            `<a class="sidebar-link ${ativo === key ? "active" : ""}" href="${href}"><i class="bi ${icon}"></i><span>${label}</span></a>`
        ).join("")}
      </nav>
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
          <h2>Boa tarde, ${escapeHtml(nome)} 👋</h2>
          <div class="pills">
            ${u.streak !== undefined ? `<span class="pill"><i class="bi bi-fire"></i> ${u.streak} dia(s)</span>` : ""}
            ${u.xp_hoje !== undefined ? `<span class="pill"><i class="bi bi-star"></i> ${u.xp_hoje}/${u.meta_diaria_xp} XP hoje</span>` : ""}
            ${ni.nivel ? `<span class="pill nivel"><i class="bi bi-bar-chart"></i> Nv. ${ni.nivel} · ${ni.titulo}</span>` : ""}
            <span class="chip-user"><i class="bi bi-person"></i> ${escapeHtml(nome)}</span>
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
  return `<div class="card">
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
  if (!navData) return;

  const u = navData.usuario;
  const ni = u.nivel_info;

  // Lógica de recomendação: mostra revisões pendentes ou sugere matérias
  const recomendacao =
    navData.revisoes_pendentes > 0
      ? `<h3>Hora de revisar</h3>
         <p>Você tem ${navData.revisoes_pendentes} ${navData.revisoes_pendentes === 1 ? "questão" : "questões"} para revisar hoje. Revisar agora ajuda a fixar o conteúdo.</p>
         <button class="btn" onclick="window.location.href='revisao.html'">Ir para revisões</button>`
      : `<h3>Continue praticando</h3>
         <p>Você tem ${u.aulas_concluidas} aulas concluídas. Escolha uma matéria para avançar no seu ritmo.</p>
         <button class="btn" onclick="window.location.href='materias.html'">Ver matérias</button>`;

  el.innerHTML = `
    <h1>Olá, ${escapeHtml(u.nome)}</h1>
    <p class="subtitulo">Continue evoluindo nos seus estudos.</p>
    <section class="stats">
      ${statCard("bi-fire", "Sequência", `${u.streak} ${u.streak === 1 ? "dia" : "dias"}`, "Continue estudando")}
      ${statCard("bi-bullseye", "Meta diária", `${u.xp_hoje}/${u.meta_diaria_xp} XP`, "XP de hoje")}
      ${statCard("bi-star", "Nível", `${ni.nivel} · ${ni.titulo}`, `${u.xp} XP acumulados`)}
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
  return `<div class="materia-card">
    <div class="materia-header">
      <div class="materia-icon">${m.icone}</div>
      <h2>${escapeHtml(m.nome)}</h2>
    </div>
    <div class="materia-info"><span>📚 ${m.aulas} aulas</span><span>📝 ${m.exercicios} exercícios</span></div>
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
    <h1>Matérias 📚</h1>
    <p class="subtitulo">Escolha uma matéria para continuar seus estudos.</p>
    <div class="materias-grid" id="grid"></div>`;
  const materias = await apiFetch("/materias/");
  document.getElementById("grid").innerHTML = materias.map(materiaCard).join("");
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
  return `<button class="aula-item ${cls}" onclick="window.location.href='aula.html?id=${a.id}'">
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

  const m = await apiFetch(`/materias/${id}/`);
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

  aulaState = await apiFetch(`/aulas/${id}/`);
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
  const box = document.getElementById("mensagens");
  box.innerHTML = `<div class="mensagem ${tipo}">${texto}</div>`;
  setTimeout(() => (box.innerHTML = ""), 3500);
}

/**
 * Alterna o status de favorito da aula atual
 * Envia requisição POST para a API e atualiza o estado
 */
async function toggleFavorito() {
  const data = await apiFetch(`/aulas/${aulaState.id}/favoritar/`, { method: "POST" });
  aulaState.favoritada = data.favoritada;
  renderAula();
}

/**
 * Marca a aula atual como concluída
 * Envia requisição POST e exibe mensagem com XP ganho
 */
async function concluirAula() {
  const data = await apiFetch(`/aulas/${aulaState.id}/concluir/`, { method: "POST" });
  if (data.ja_concluida) {
    mostrarMensagem("info", "Essa aula já foi concluída.");
    return;
  }
  mostrarMensagem("sucesso", `+${data.xp_ganho} XP conquistados!`);
  aulaState.concluida = true;
  renderAula();
}

/**
 * Salva a anotação do usuário para a aula atual
 * Envia o texto do textarea para a API
 */
async function salvarAnotacao() {
  const texto = document.getElementById("anotacao").value;
  await apiFetch(`/aulas/${aulaState.id}/anotacao/`, {
    method: "POST",
    body: JSON.stringify({ texto }),
  });
  mostrarMensagem("sucesso", "Anotação salva!");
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
  fim: false,         // Se chegou ao fim dos exercícios
};

/**
 * Carrega e inicializa os exercícios
 * Pode filtrar por aula específica via query string (?aula=101)
 * Se não houver exercícios, mostra mensagem e link para matérias
 */
async function loadExercicios() {
  await layout();
  const el = document.getElementById("page-content");
  const aula = new URLSearchParams(location.search).get("aula");
  const lista = await apiFetch(`/exercicios/${aula ? `?aula=${aula}` : ""}`);

  if (!lista.length) {
    el.innerHTML = `
      <h1>Exercícios</h1>
      <p class="subtitulo">Nenhum exercício disponível por aqui.</p>
      <a class="btn" href="materias.html">Voltar para as matérias</a>`;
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
            (a, i) => `<button class="alternativa ${exState.selecionada === i ? "selecionada" : ""}"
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
  if (exState.selecionada === null) return;
  const q = exState.lista[exState.atual];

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
  renderQuestao();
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
  fim: false,
};

/**
 * Carrega as revisões pendentes para o dia
 * Se não houver revisões, mostra mensagem orientativa
 */
async function loadRevisoes() {
  await layout();
  const el = document.getElementById("page-content");
  const lista = await apiFetch("/revisoes/");

  if (!lista.length) {
    el.innerHTML = `
      <div class="revisao-vazio">
        <i class="bi bi-arrow-repeat"></i>
        <h1>Revisões 🧠</h1>
        <p>Nenhuma revisão pendente hoje. As questões que você errar serão agendadas para revisão.</p>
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
            (a, i) => `<button class="alternativa ${revState.selecionada === i ? "selecionada" : ""}"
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
  if (revState.selecionada === null) return;
  const q = revState.lista[revState.atual];

  const data = await apiFetch(`/exercicios/${q.id}/responder/`, {
    method: "POST",
    body: JSON.stringify({ alternativa_index: revState.selecionada }),
  });

  revState.respondido = true;
  revState.resultado = data;
  if (data.desbloqueadas && data.desbloqueadas.length) {
    revState.desbloqueadas.push(...data.desbloqueadas);
  }
  renderRevisao();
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
  const lista = await apiFetch("/conquistas/");
  const desbloqueadas = lista.filter((c) => c.desbloqueada).length;

  el.innerHTML = `
    <h1>Conquistas 🏆</h1>
    <p class="subtitulo">${desbloqueadas} de ${lista.length} desbloqueadas</p>
    <div class="conquistas-grade">${lista.map(conquistaCard).join("")}</div>`;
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
  const lista = await apiFetch("/favoritos/");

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
    <h1>Favoritos ❤️</h1>
    <p class="subtitulo">Suas aulas salvas para estudar depois.</p>
    <div class="favoritos-lista">${lista.map(favoritoItem).join("")}</div>`;
}

/**
 * Remove uma aula dos favoritos e recarrega a lista
 * @param {number} id - ID da aula a ser desfavoritada
 */
async function desfavoritar(id) {
  await apiFetch(`/aulas/${id}/favoritar/`, { method: "POST" });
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
  const data = await apiFetch("/perfil/");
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
  await apiFetch("/perfil/", {
    method: "PUT",
    body: JSON.stringify({ meta_diaria_xp: parseInt(valor, 10) }),
  });
}
