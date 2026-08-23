/**
 * api.js — Camada de comunicação com a API do StudyFlow
 *
 * Este arquivo gerencia toda a comunicação HTTP entre o frontend e o backend Django.
 * Ele implementa autenticação JWT (JSON Web Token) com refresh automático.
 *
 * Fluxo de autenticação:
 * 1. O usuário faz login → recebe access token + refresh token
 * 2. O access token é enviado em cada requisição (Header: Bearer <token>)
 * 3. Quando o access token expira (401), o refresh token é usado para obter um novo
 * 4. Se o refresh também falhar, o usuário é redirecionado para o login
 *
 * Tokens são armazenados no localStorage do navegador:
 * - "access": token de acesso (curta duração)
 * - "refresh": token de renovação (longa duração)
 * - "user": dados do usuário logado (objeto JSON)
 */

// URL base da API — pode ser configurada pelo usuário (localStorage "apiBase")
// Padrão: "/api" (proxy reverso no mesmo domínio)
const API_BASE = localStorage.getItem("apiBase") || "/api";

// =============================================================================
// GERENCIAMENTO DE TOKENS (localStorage)
// =============================================================================

/** Retorna o access token armazenado */
function getToken() {
  return localStorage.getItem("access");
}

/** Retorna o refresh token armazenado */
function getRefreshToken() {
  return localStorage.getItem("refresh");
}

/**
 * Salva os tokens e dados do usuário no localStorage
 * @param {Object} data - Objeto com access, refresh e/ou user
 */
function setTokens(data) {
  if (data.access) localStorage.setItem("access", data.access);
  if (data.refresh) localStorage.setItem("refresh", data.refresh);
  if (data.user) localStorage.setItem("user", JSON.stringify(data.user));
}

/**
 * Retorna os dados do usuário logado
 * @returns {Object|null} Dados do usuário ou null se não estiver logado
 */
function getUser() {
  try {
    return JSON.parse(localStorage.getItem("user") || "null");
  } catch (e) {
    return null;
  }
}

/** Remove todos os dados de autenticação (logout) */
function clearAuth() {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
  localStorage.removeItem("user");
}

// =============================================================================
// COMUNICAÇÃO HTTP
// =============================================================================

/**
 * Fetch raw (sem tratamento de erro 401) — usado internamente
 * Adiciona automaticamente:
 * - Header Authorization com Bearer token
 * - Content-Type: application/json (para corpo JSON)
 * - Accept: application/json
 *
 * Suporta FormData (para upload de arquivos — não adiciona Content-Type)
 *
 * @param {string} path - Caminho relativo da API (ex: "/materias/")
 * @param {Object} options - Opções do fetch (method, body, headers, etc.)
 * @returns {Promise<Response>} Resposta do fetch
 */
async function rawFetch(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  const hasBody = options.body !== undefined;

  // Define Content-Type automaticamente (exceto para FormData)
  if (hasBody && !(options.body instanceof FormData)) {
    headers["Content-Type"] = headers["Content-Type"] || "application/json";
  }

  if (!headers.Accept) headers.Accept = "application/json";

  // Adiciona Bearer token se disponível
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  return fetch(`${API_BASE}${path}`, { ...options, headers });
}

// =============================================================================
// RENOVAÇÃO AUTOMÁTICA DO TOKEN
// =============================================================================

/**
 * Controla concorrência de refresh — evita múltiplas requisições simultâneas
 * de renovação. Se já existe um refresh em andamento, reutiliza a mesma Promise.
 */
let refreshPromise = null;

/**
 * Renova o access token usando o refresh token
 * Usa padrão singleton para evitar múltiplas chamadas simultâneas
 *
 * @returns {Promise<boolean>} true se renovou com sucesso, false caso contrário
 */
async function refreshAccessToken() {
  // Se já existe um refresh em andamento, retorna a mesma Promise
  if (refreshPromise) return refreshPromise;

  refreshPromise = (async () => {
    const refresh = getRefreshToken();
    if (!refresh) return false;

    try {
      const response = await fetch(`${API_BASE}/auth/refresh/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh }),
      });

      if (!response.ok) return false;

      // Salva os novos tokens
      setTokens(await response.json());
      return true;
    } catch (e) {
      return false;
    } finally {
      refreshPromise = null; // Libera o lock
    }
  })();

  return refreshPromise;
}

// =============================================================================
// FETCH PRINCIPAL (COM TRATAMENTO DE ERROS)
// =============================================================================

/**
 * Função principal de requisição à API
 *
 * Fluxo:
 * 1. Faz a requisição com rawFetch
 * 2. Se receber 401 (não autorizado) e tiver retry:
 *    a. Tenta renovar o token com refreshAccessToken
 *    b. Se renovou, repete a requisição original
 * 3. Se ainda receber 401 após retry:
 *    a. Limpa autenticação
 *    b. Redireciona para login.html com parâmetro ?expirada=1
 * 4. Para respostas 204 (No Content), retorna null
 * 5. Para outras respostas:
 *    a. Se for JSON, retorna o objeto parseado
 *    b. Se não for JSON (ex: imagem), retorna a Response bruta
 *    c. Se houver erro (response.ok = false), lança os dados como exceção
 *
 * @param {string} path - Caminho relativo da API (ex: "/materias/")
 * @param {Object} options - Opções do fetch
 * @param {boolean} retry - Se deve tentar renovar token em caso de 401 (default: true)
 * @returns {Promise<Object|null>} Dados da resposta ou null
 * @throws {Object} Dados do erro quando response.ok = false
 */
async function apiFetch(path, options = {}, retry = true) {
  let response = await rawFetch(path, options);

  // Se recebeu 401 e tem permissão para retry, tenta renovar o token
  if (response.status === 401 && retry && (await refreshAccessToken())) {
    response = await rawFetch(path, options);
  }

  // Se ainda está não autorizado após retry, faz logout
  if (response.status === 401) {
    clearAuth();
    window.location.href = "login.html?expirada=1";
    return null;
  }

  // 204 No Content — retorna null (usado em DELETEs)
  if (response.status === 204) return null;

  // Verifica se a resposta é JSON
  const contentType = response.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) return response;

  // Parseia o JSON e trata erros
  const data = await response.json();
  if (!response.ok) throw data; // Lança os dados do erro para o catch
  return data;
}
