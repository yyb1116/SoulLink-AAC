/**
 * 实验数据收集Store
 * 自动收集实验所需的所有指标数据
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface KeystrokeEvent {
  timestamp: number  // 按键时间戳（毫秒）
  key: string         // 按键内容
  inputLength: number // 当前输入长度
}

export interface TaskSession {
  taskId: string                    // 任务ID
  startTime: number                 // 任务开始时间
  endTime?: number                  // 任务结束时间
  targetSentence?: string           // 目标句子（如果有）
  finalText: string                 // 最终输入的文本
  keystrokes: KeystrokeEvent[]      // 所有按键事件
  suggestionTriggers: number[]      // 触发建议时的输入长度
  selectedSuggestions: string[]      // 用户选择的建议
  llmLatency?: number               // LLM延迟（从API响应获取）
  scene: 'scripted' | 'non-scripted' // 对话场景
}

export interface ExperimentMetrics {
  // 基础指标
  wpm: number                        // 输入速率 (Words Per Minute)
  ksr: number                        // 运动节省 (Keystroke Savings Rate)
  totalKeystrokes: number            // 总键击次数
  iki: number                        // 两次按键间隔时间 (Inter-Key Interval, 毫秒)
  llmLatency: number                 // LLM延迟（毫秒）
  taskCompletionTime: number         // 整体任务完成时间（毫秒）
  firstTimeSuccessRate: number       // 一次成功率（0-1）
  minCharsToTrigger: number          // 用户为触发所需输入的最少字符数
}

export const useExperimentStore = defineStore('experiment', () => {
  // 当前任务会话
  const currentSession = ref<TaskSession | null>(null)
  
  // 所有任务会话历史
  const sessions = ref<TaskSession[]>([])
  
  // 是否启用实验数据收集
  const enabled = ref(true)
  
  /**
   * 开始新任务
   */
  const startTask = (targetSentence?: string, scene: 'scripted' | 'non-scripted' = 'non-scripted') => {
    const taskId = `task_${Date.now()}`
    currentSession.value = {
      taskId,
      startTime: Date.now(),
      targetSentence,
      finalText: '',
      keystrokes: [],
      suggestionTriggers: [],
      selectedSuggestions: [],
      scene
    }
    
    if (import.meta.env.DEV) {
      console.log('[Experiment] 开始新任务:', taskId, scene)
    }
  }
  
  /**
   * 记录按键事件
   */
  const recordKeystroke = (key: string, currentText: string) => {
    if (!currentSession.value || !enabled.value) return
    
    const event: KeystrokeEvent = {
      timestamp: Date.now(),
      key,
      inputLength: currentText.length
    }
    
    currentSession.value.keystrokes.push(event)
    currentSession.value.finalText = currentText
    
    if (import.meta.env.DEV) {
      console.log('[Experiment] 记录按键:', key, '当前长度:', currentText.length)
    }
  }
  
  /**
   * 记录建议触发
   */
  const recordSuggestionTrigger = (inputLength: number) => {
    if (!currentSession.value || !enabled.value) return
    
    if (!currentSession.value.suggestionTriggers.includes(inputLength)) {
      currentSession.value.suggestionTriggers.push(inputLength)
    }
    
    if (import.meta.env.DEV) {
      console.log('[Experiment] 建议触发，输入长度:', inputLength)
    }
  }
  
  /**
   * 记录用户选择的建议
   */
  const recordSuggestionSelection = (suggestion: string) => {
    if (!currentSession.value || !enabled.value) return
    
    currentSession.value.selectedSuggestions.push(suggestion)
    
    if (import.meta.env.DEV) {
      console.log('[Experiment] 选择建议:', suggestion)
    }
  }
  
  /**
   * 记录LLM延迟
   */
  const recordLLMLatency = (latency: number) => {
    if (!currentSession.value || !enabled.value) return
    
    currentSession.value.llmLatency = latency
    
    if (import.meta.env.DEV) {
      console.log('[Experiment] LLM延迟:', latency, 'ms')
    }
  }
  
  /**
   * 结束任务
   */
  const endTask = () => {
    if (!currentSession.value || !enabled.value) return
    
    currentSession.value.endTime = Date.now()
    
    // 保存到历史
    sessions.value.push({ ...currentSession.value })
    
    // 计算指标
    const metrics = calculateMetrics(currentSession.value)
    
    if (import.meta.env.DEV) {
      console.log('[Experiment] 任务结束，指标:', metrics)
    }
    
    // 发送到后端（如果需要）
    sendMetricsToBackend(currentSession.value, metrics)
    
    currentSession.value = null
  }
  
  /**
   * 计算实验指标
   */
  const calculateMetrics = (session: TaskSession): ExperimentMetrics => {
    const keystrokes = session.keystrokes
    const taskTime = (session.endTime || Date.now()) - session.startTime
    
    // 1. 总键击次数
    const totalKeystrokes = keystrokes.length
    
    // 2. 两次按键间隔时间 (IKI) - 平均间隔
    let iki = 0
    if (keystrokes.length > 1) {
      let totalInterval = 0
      for (let i = 1; i < keystrokes.length; i++) {
        totalInterval += keystrokes[i].timestamp - keystrokes[i - 1].timestamp
      }
      iki = totalInterval / (keystrokes.length - 1)
    }
    
    // 3. 输入速率 (WPM) - 假设平均词长为5个字符
    const words = session.finalText.length / 5
    const minutes = taskTime / (1000 * 60)
    const wpm = minutes > 0 ? words / minutes : 0
    
    // 4. 运动节省 (KSR) - 使用建议节省的按键数 / 总按键数
    // 假设每个选择的建议平均节省10个按键
    const savedKeystrokes = session.selectedSuggestions.length * 10
    const ksr = totalKeystrokes > 0 ? savedKeystrokes / totalKeystrokes : 0
    
    // 5. LLM延迟
    const llmLatency = session.llmLatency || 0
    
    // 6. 整体任务完成时间
    const taskCompletionTime = taskTime
    
    // 7. 一次成功率 - 如果目标句子在第一次触发建议时就出现
    let firstTimeSuccessRate = 0
    if (session.targetSentence && session.suggestionTriggers.length > 0) {
      // 简化计算：如果第一次触发建议时输入长度 <= 3，认为成功
      firstTimeSuccessRate = session.suggestionTriggers[0] <= 3 ? 1 : 0
    }
    
    // 8. 用户为触发所需输入的最少字符数
    const minCharsToTrigger = session.suggestionTriggers.length > 0
      ? Math.min(...session.suggestionTriggers)
      : 0
    
    return {
      wpm: Math.round(wpm * 100) / 100,
      ksr: Math.round(ksr * 100) / 100,
      totalKeystrokes,
      iki: Math.round(iki),
      llmLatency: Math.round(llmLatency * 100) / 100,
      taskCompletionTime: Math.round(taskCompletionTime),
      firstTimeSuccessRate,
      minCharsToTrigger
    }
  }
  
  /**
   * 发送指标到后端
   */
  const sendMetricsToBackend = async (session: TaskSession, metrics: ExperimentMetrics) => {
    if (!enabled.value) return
    
    try {
      const response = await fetch('/api/experiment/metrics', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          session,
          metrics,
          timestamp: new Date().toISOString()
        })
      })
      
      if (response.ok) {
        if (import.meta.env.DEV) {
          console.log('[Experiment] 指标已发送到后端')
        }
      }
    } catch (error) {
      if (import.meta.env.DEV) {
        console.error('[Experiment] 发送指标失败:', error)
      }
    }
  }
  
  /**
   * 获取所有会话的汇总指标
   */
  const getAggregatedMetrics = (): ExperimentMetrics => {
    if (sessions.value.length === 0) {
      return {
        wpm: 0,
        ksr: 0,
        totalKeystrokes: 0,
        iki: 0,
        llmLatency: 0,
        taskCompletionTime: 0,
        firstTimeSuccessRate: 0,
        minCharsToTrigger: 0
      }
    }
    
    const allMetrics = sessions.value.map(s => calculateMetrics(s))
    
    return {
      wpm: allMetrics.reduce((sum, m) => sum + m.wpm, 0) / allMetrics.length,
      ksr: allMetrics.reduce((sum, m) => sum + m.ksr, 0) / allMetrics.length,
      totalKeystrokes: allMetrics.reduce((sum, m) => sum + m.totalKeystrokes, 0) / allMetrics.length,
      iki: allMetrics.reduce((sum, m) => sum + m.iki, 0) / allMetrics.length,
      llmLatency: allMetrics.reduce((sum, m) => sum + m.llmLatency, 0) / allMetrics.length,
      taskCompletionTime: allMetrics.reduce((sum, m) => sum + m.taskCompletionTime, 0) / allMetrics.length,
      firstTimeSuccessRate: allMetrics.reduce((sum, m) => sum + m.firstTimeSuccessRate, 0) / allMetrics.length,
      minCharsToTrigger: allMetrics.reduce((sum, m) => sum + m.minCharsToTrigger, 0) / allMetrics.length
    }
  }
  
  /**
   * 清空所有数据
   */
  const clearAll = () => {
    sessions.value = []
    currentSession.value = null
  }
  
  return {
    currentSession,
    sessions,
    enabled,
    startTask,
    recordKeystroke,
    recordSuggestionTrigger,
    recordSuggestionSelection,
    recordLLMLatency,
    endTask,
    calculateMetrics,
    getAggregatedMetrics,
    clearAll
  }
})


