/**
 * src/store/gameStore.js — Estado Global com Zustand
 *
 * BUGS CORRIGIDOS:
 *   1. SEM PERSISTÊNCIA: ao recarregar a página, o personagem era perdido
 *      porque o estado Zustand é in-memory. O usuário era jogado de volta
 *      à tela inicial sem conseguir continuar sua aventura.
 *      Correção: character.id é salvo no localStorage; ao montar o App,
 *      o personagem é recarregado automaticamente se o ID existir.
 *
 *   2. refreshCharacter() sem try-catch: qualquer erro de rede causava
 *      uma rejeição de Promise não tratada que silenciosamente quebrava
 *      componentes que chamavam refreshCharacter().
 *      Correção: adicionado try-catch com log de erro.
 *
 *   3. logout() ausente: não havia forma de limpar o estado e voltar
 *      à tela inicial de forma segura (especialmente ao deletar personagem).
 *      Correção: adicionada action logout() que limpa estado + localStorage.
 */

import { create } from 'zustand'
import { characterAPI, inventoryAPI, skillsAPI, questAPI } from '../services/api'

const STORAGE_KEY = 'codequest_char_id'

const useGameStore = create((set, get) => ({
  // ── Estado ────────────────────────────────────────────────
  character:       null,
  inventory:       [],
  skills:          [],
  characterSkills: [],
  quests:          [],
  currentLocation: null,
  combatSession:   null,
  notification:    null,
  isLoadingChar:   false,   // evita dupla chamada de loadCharacter

  // ── Ações de Personagem ───────────────────────────────────
  setCharacter: (char) => {
    set({ character: char })
    // Persiste ID no localStorage para sobreviver a refresh de página
    if (char?.id) {
      localStorage.setItem(STORAGE_KEY, String(char.id))
    }
  },

  loadCharacter: async (id) => {
    if (get().isLoadingChar) return   // previne chamadas duplicadas
    set({ isLoadingChar: true })
    try {
      const { data } = await characterAPI.get(id)
      set({ character: data })
      // FIX: persiste o ID para restauração após refresh
      localStorage.setItem(STORAGE_KEY, String(id))

      // Carrega dados relacionados em paralelo (mais rápido)
      await Promise.all([
        get().loadInventory(id),
        get().loadCharacterSkills(id),
        get().loadQuests(id),
      ])
    } catch (err) {
      console.error('Erro ao carregar personagem:', err)
      // Se personagem não existe mais (404), limpa o localStorage
      if (err?.response?.status === 404) {
        localStorage.removeItem(STORAGE_KEY)
      }
    } finally {
      set({ isLoadingChar: false })
    }
  },

  // FIX: adicionado try-catch que estava ausente antes
  refreshCharacter: async () => {
    const char = get().character
    if (!char) return
    try {
      const { data } = await characterAPI.get(char.id)
      set({ character: data })
    } catch (err) {
      console.error('Erro ao atualizar personagem:', err)
    }
  },

  // FIX: nova action logout() — limpa estado e localStorage
  logout: () => {
    localStorage.removeItem(STORAGE_KEY)
    set({
      character:       null,
      inventory:       [],
      skills:          [],
      characterSkills: [],
      quests:          [],
      currentLocation: null,
      combatSession:   null,
    })
  },

  // ── Ações de Inventário ───────────────────────────────────
  loadInventory: async (charId) => {
    try {
      const { data } = await inventoryAPI.get(charId)
      set({ inventory: data })
    } catch (err) {
      console.error('Erro ao carregar inventário:', err)
    }
  },

  equipItem: async (itemId) => {
    const char = get().character
    try {
      await inventoryAPI.equip(char.id, itemId)
      await get().loadInventory(char.id)
      await get().refreshCharacter()
      get().notify('Item equipado!', 'success')
    } catch (err) {
      get().notify(err.response?.data?.detail || 'Erro ao equipar', 'error')
    }
  },

  unequipItem: async (itemId) => {
    const char = get().character
    try {
      await inventoryAPI.unequip(char.id, itemId)
      await get().loadInventory(char.id)
      await get().refreshCharacter()
      get().notify('Item desequipado!', 'info')
    } catch (err) {
      get().notify(err.response?.data?.detail || 'Erro ao desequipar', 'error')
    }
  },

  // ── Ações de Skills ───────────────────────────────────────
  loadCharacterSkills: async (charId) => {
    try {
      const { data } = await skillsAPI.character(charId)
      set({ characterSkills: data })
    } catch (err) {
      console.error('Erro ao carregar skills:', err)
    }
  },

  // ── Ações de Missões ──────────────────────────────────────
  loadQuests: async (charId) => {
    try {
      const { data } = await questAPI.available(charId)
      set({ quests: data })
    } catch (err) {
      console.error('Erro ao carregar missões:', err)
    }
  },

  // ── Combate ───────────────────────────────────────────────
  setCombatSession:   (session) => set({ combatSession: session }),
  clearCombatSession: ()        => set({ combatSession: null }),

  // ── Localização ───────────────────────────────────────────
  setCurrentLocation: (loc) => set({ currentLocation: loc }),

  // ── Notificações ──────────────────────────────────────────
  notify: (message, type = 'info') => {
    set({ notification: { message, type, id: Date.now() } })
    setTimeout(() => set({ notification: null }), 3500)
  },
}))

export default useGameStore
