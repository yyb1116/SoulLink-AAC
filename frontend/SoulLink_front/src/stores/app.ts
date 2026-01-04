import { defineStore } from 'pinia'
import { ref } from 'vue'
import {useSettingsStore} from './settings'
import { AI_APIService } from '@/services/AI_API'

export interface HistoryItem {
  id: number
  text: string
  time: string
  role: 'user' | 'assistant' // 新增角色字段
}

export interface HealthHistoryItem {
  id: number
  role: 'user' | 'assistant'
  content: string
  quick_replies?: string[]
  list_items?: string[]
  time: string
}

export const useAppStore = defineStore('app', () => {
  const text = ref('')
  // 设置面板开关
  const SettingsPanelVisible = ref(false)
  // 历史记录开关
  const HistoryManagerVisible = ref(false)
  // 联想句子输出
  const suggestionOutput = ref('')
  // 智能体加载状态
  const isAgentLoading = ref(false)
  
  // 模式状态：'communication' | 'agent'
  const currentMode = ref<'communication' | 'agent'>('communication')

  const settingsStore = useSettingsStore()
  
  // 历史记录
  const history = ref<HistoryItem[]>([])
  // 健康助手历史记录
  const healthHistory = ref<HealthHistoryItem[]>([])

  /**
   * 添加历史记录/聊天消息
   * @param newText 要添加的文本
   * @param role 消息角色，默认为 'user'
   */
  const addHistory = (newText: string, role: 'user' | 'assistant' = 'user') => {
    if (!newText.trim()) return;

    // 仅在沟通模式下避免重复（为了防止用户重复点击常用语刷屏），
    // 但在智能体模式下，重复问题是合理的，所以这里可以放宽限制，
    // 或者仅对 user 角色且沟通模式下做去重。
    // 这里为了简单，暂保留去重逻辑，但仅针对完全相同的连续输入优化
    
    const newEntry: HistoryItem = {
      id: Date.now(),
      text: newText,
      time: new Date().toLocaleString('zh-CN', { hour12: false }),
      role: role
    }
    
    // 从头部添加，实现时间倒序 (ChatWindow需要反转显示，或者这里改为 push)
    // 为了保持 ChatWindow 从下往上滚动的习惯，通常数据是 append 的，但之前是 unshift。
    // 我们保持 unshift，但在 ChatWindow 中可能需要 flex-direction: column-reverse 或者数据反转。
    // 这里保持原逻辑：最新的在最前面。
    history.value.unshift(newEntry)

    // 保持最多20条记录 (增加容量以适应对话)
    if (history.value.length > 20) {
      history.value.pop()
    }

    if (import.meta.env.DEV) {
      console.log('[History] 添加新记录:', newEntry)
    }

    return newEntry.id
  }

  /**
   * 添加健康助手历史记录
   */
  const addHealthHistory = (item: Omit<HealthHistoryItem, 'id' | 'time'>) => {
    const newEntry: HealthHistoryItem = {
      id: Date.now(),
      time: new Date().toLocaleString('zh-CN', { hour12: false }),
      ...item
    }
    // 保持最新的在前面 (与 ChatWindow 逻辑一致)
    healthHistory.value.unshift(newEntry)
    
    // 保持最多50条
    if (healthHistory.value.length > 50) {
      healthHistory.value.pop()
    }
  }

  /**
   * 统一的智能体发送逻辑
   * 供 QwertyKeypad 和 HealthAssistantWindow 调用
   */
  const sendToHealthAgent = async (message: string) => {
    if (!message.trim() || isAgentLoading.value) return

    // 1. 上屏用户消息
    addHealthHistory({
      role: 'user',
      content: message
    })
    
    // 清空全局输入框
    text.value = ''
    isAgentLoading.value = true

    try {
      // 2. 调用后端接口
      // 构建上下文 (取最近10条，反转为正序)
      const historyContext = healthHistory.value.slice(0, 10).reverse().map(item => ({
        role: item.role,
        content: item.content
      }))

      const response = await AI_APIService.chatWithHealthAgent(message, historyContext)

      // 3. 上屏助手消息
      addHealthHistory({
        role: 'assistant',
        content: response.text,
        quick_replies: response.quick_replies,
        list_items: response.list_items
      })
    } catch (error) {
      console.error('[AppStore] Agent error:', error)
      addHealthHistory({
        role: 'assistant',
        content: '抱歉，连接智能体失败，请稍后再试。'
      })
    } finally {
      isAgentLoading.value = false
    }
  }

  /**
   * 清空健康助手历史
   */
  const clearHealthHistory = () => {
    healthHistory.value = []
  }

  const updateHistoryText = (id: number, newText: string) => {
    const idx = history.value.findIndex(item => item.id === id)
    if (idx === -1) return
    history.value[idx] = { ...history.value[idx], text: newText }
  }

  /**
   * 删除单条历史记录
   * @param id 要删除的记录ID
   */
  const removeHistory = (id: number) => {
    history.value = history.value.filter(item => item.id !== id)
    if (import.meta.env.DEV) {
      console.log('[History] 删除记录:', id)
    }
  }

  /**
   * 清空所有历史记录
   */
  const clearHistory = () => {
    history.value = []
    if (import.meta.env.DEV) {
      console.log('[History] 已清空所有记录')
    }
  }
  
  // 模拟剪贴板状态
  const copiedText = ref('')
  const isCopied = ref(false)

  /**
   * 模拟复制文本到剪贴板（非HTTPS环境使用）
   * @param text 要复制的文本
   */
  const copyText = () => {
    copiedText.value = text.value
    isCopied.value = true
    
    // 3秒后重置复制状态
    setTimeout(() => {
      isCopied.value = false
    }, 3000)
    
    if (import.meta.env.DEV) {
      console.log('[Copy] 文本已复制（模拟）:', text)
    }
  }
  // 模拟粘贴（非HTTPS环境使用）
  const pasteText = (qie: 'ipf' | 'cws') => {
    if(qie === 'ipf') {
      settingsStore.inputPreference = settingsStore.inputPreference + copiedText.value
    }
    else {
      settingsStore.commonWords = settingsStore.commonWords + copiedText.value
    }

    if (import.meta.env.DEV) {
      console.log('[Paste] 文本已粘贴（模拟）:', copiedText)
    }
  }

  return {
    text,
    SettingsPanelVisible,
    HistoryManagerVisible,
    suggestionOutput,
    history,
    copiedText,
    isCopied,
    isAgentLoading, // 导出 loading 状态
    addHistory,
    updateHistoryText,
    removeHistory,
    clearHistory,
    copyText,
    pasteText,
    currentMode,
    healthHistory,
    addHealthHistory,
    clearHealthHistory,
    sendToHealthAgent // 导出统一发送方法
  }
})
