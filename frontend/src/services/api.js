/**
 * src/services/api.js — Camada de Serviço HTTP
 *
 * MELHORIAS:
 *   1. Interceptor de RESPOSTA adicionado: captura erros 422 (Unprocessable Entity)
 *      do Pydantic e formata a mensagem de validação de forma legível.
 *      Antes, erros 422 chegavam como objetos complexos e eram exibidos como
 *      "[object Object]" nas notificações.
 *
 *   2. Interceptor de REQUEST adicionado: loga todas as chamadas no console
 *      em desenvolvimento para facilitar debug.
 *
 *   3. Timeout adicionado: evita que requisições travadas fiquem pendentes
 *      indefinidamente.
 */

import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
  timeout: 10000, // 10s timeout
})

// ── Interceptor de Request (debug) ────────────────────────────
api.interceptors.request.use(
  config => {
    if (import.meta.env.DEV) {
      console.log(`🌐 [API] ${config.method?.toUpperCase()} ${config.url}`)
    }
    return config
  },
  error => Promise.reject(error)
)

// ── Interceptor de Response (tratamento de erros Pydantic 422) ─
api.interceptors.response.use(
  response => response,
  error => {
    // Formata erros de validação Pydantic (422 Unprocessable Entity)
    if (error.response?.status === 422) {
      const detail = error.response.data?.detail
      if (Array.isArray(detail)) {
        // Pydantic retorna um array de erros: extrai mensagens legíveis
        const messages = detail.map(d => {
          const field = d.loc?.join('.') || 'campo'
          return `${field}: ${d.msg}`
        }).join('; ')
        error.response.data.detail = messages
      }
    }
    return Promise.reject(error)
  }
)

// ── CHARACTERS ──────────────────────────────────────────────
export const characterAPI = {
  create:   (data)         => api.post('/characters/', data),
  list:     ()             => api.get('/characters/'),
  get:      (id)           => api.get(`/characters/${id}`),
  delete:   (id)           => api.delete(`/characters/${id}`),
  move:     (id, location) => api.post(`/characters/${id}/move?location=${encodeURIComponent(location)}`),
  allocate: (id, attrs)    => api.post(`/characters/${id}/allocate-attributes`, attrs),
}

// ── COMBAT ──────────────────────────────────────────────────
export const combatAPI = {
  start:         (charId, monsterId) => api.post('/combat/start', { character_id: charId, monster_id: monsterId }),
  action:        (sessionId, action) => api.post(`/combat/${sessionId}/action`, action),
  state:         (sessionId)         => api.get(`/combat/${sessionId}/state`),
  monstersByLoc: (loc)               => api.get(`/combat/monsters/location/${encodeURIComponent(loc)}`),
}

// ── INVENTORY ───────────────────────────────────────────────
export const inventoryAPI = {
  get:     (charId)         => api.get(`/inventory/${charId}`),
  equip:   (charId, itemId) => api.post(`/inventory/${charId}/equip/${itemId}`),
  unequip: (charId, itemId) => api.post(`/inventory/${charId}/unequip/${itemId}`),
}

// ── SHOP ────────────────────────────────────────────────────
export const shopAPI = {
  items: ()                        => api.get('/shop/items'),
  buy:   (charId, itemId, qty = 1) => api.post(`/shop/buy?character_id=${charId}&item_id=${itemId}&quantity=${qty}`),
  sell:  (charId, itemId, qty = 1) => api.post(`/shop/sell?character_id=${charId}&item_id=${itemId}&quantity=${qty}`),
}

// ── QUESTS ──────────────────────────────────────────────────
export const questAPI = {
  available:    (charId)                    => api.get(`/quests/available/${charId}`),
  character:    (charId)                    => api.get(`/quests/character/${charId}`),
  accept:       (charId, questId)           => api.post('/quests/accept', { character_id: charId, quest_id: questId }),
  submitCoding: (charId, questId, answer)   => api.post('/quests/coding/submit', { character_id: charId, quest_id: questId, answer }),
}

// ── WORLD ───────────────────────────────────────────────────
export const worldAPI = {
  locations: ()     => api.get('/world/locations'),
  location:  (name) => api.get(`/world/locations/${encodeURIComponent(name)}`),
}

// ── SKILLS ──────────────────────────────────────────────────
export const skillsAPI = {
  byClass:   (cls)             => api.get(`/skills/class/${cls}`),
  character: (charId)          => api.get(`/skills/character/${charId}`),
  learn:     (charId, skillId) => api.post(`/skills/learn?character_id=${charId}&skill_id=${skillId}`),
}

// ── NPCS ────────────────────────────────────────────────────
export const npcAPI = {
  byLocation: (loc) => api.get(`/npcs/location/${encodeURIComponent(loc)}`),
  get:        (id)  => api.get(`/npcs/${id}`),
}

export default api
