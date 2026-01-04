<template>
  <div class="auxiliary-words">
    <div class="words-scroll-container">
      <!-- 显示AI生成的辅助词 -->
      <button
        v-for="(word, index) in displayWords"
        :key="`word-${aiStore.auxiliaryWords.length}-${index}-${word}`"
        class="word-chip"
        :class="{ loading: aiStore.auxiliaryWordsLoading }"
        @click="handleWordClick(word)"
        :disabled="aiStore.auxiliaryWordsLoading"
      >
        {{ word }}
      </button>
      
      <!-- 只有在没有内容时显示空状态占位，保持高度 -->
      <div v-if="displayWords.length === 0" class="empty-placeholder"></div>
    </div>
    
    <!-- 加载状态提示 - 只在没有数据时显示 -->
    <div v-if="aiStore.auxiliaryWordsLoading && (!aiStore.auxiliaryWords || aiStore.auxiliaryWords.length === 0)" class="loading-overlay">
      <div class="loading-spinner"></div>
      <span class="loading-text">AI生成中...</span>
    </div>
    
    <!-- 错误状态提示 -->
    <div v-if="aiStore.auxiliaryWordsError" class="error-overlay">
      <div class="error-message">{{ aiStore.auxiliaryWordsError }}</div>
      <button class="retry-button" @click="handleRetry">重试</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import upIcon from '@/assets/icon/up.png'
import { useAppStore } from '@/stores/app'
import { useAi_Store } from '@/stores/ai'
import { useSettingsStore } from '@/stores/settings'
import { AI_APIService } from '@/services/AI_API'

const props = defineProps({
  mode: {
    type: String,
    default: 'local', // 'local' | 'ai'
    validator: (value: string) => ['local', 'ai'].includes(value)
  }
})

const appStore = useAppStore()
const aiStore = useAi_Store()
const settingsStore = useSettingsStore()

/**
 * 辅助词组件 - 集成AI服务
 */

// 判断当前是否为AI辅助词模式
const isAIWordsMode = computed(() => {
  return props.mode === 'ai'
})

const localWords = ref<string[]>([])
const localLoading = ref(false)
const localError = ref<string | null>(null)

const fetchLocalWords = async (query: string) => {
  const q = query.trim()
  if (!q) {
    localWords.value = []
    localError.value = null
    localLoading.value = false
    return
  }

  localLoading.value = true
  localError.value = null

  try {
    const items = await AI_APIService.searchDictionary(q, 1, 20)
    localWords.value = items
  } catch (error) {
    console.error('[AuxiliaryWords] 词库搜索失败:', error)
    localWords.value = []
    localError.value = '词库搜索失败，请稍后重试'
  } finally {
    localLoading.value = false
  }
}

const displayWords = computed(() => {
  let wordsToShow: string[]

  if (isAIWordsMode.value) {
    wordsToShow = aiStore.auxiliaryWords
  } else {
    wordsToShow = localWords.value
  }
  
  return [...wordsToShow]
})

const isLoading = computed(() => {
  if (isAIWordsMode.value) {
    return aiStore.auxiliaryWordsLoading
  }
  return localLoading.value
})

const errorMessage = computed(() => {
  if (isAIWordsMode.value) {
    return aiStore.auxiliaryWordsError
  }
  return localError.value
})

watch(
  () => ({
    text: appStore.text,
    tempInput: aiStore.tempInput,
    mode: props.mode
  }),
  ({ text, tempInput, mode }) => {
    if (mode !== 'local') return
    const value = String(text || '')
    const length = Number(tempInput || 0)
    const query = length > 0 && length <= value.length ? value.slice(-length) : value
    fetchLocalWords(query)
  },
  { immediate: true }
)

/**
 * 处理词语点击
 * @param word - 点击的词汇
 */
const handleWordClick = (word: string) => {
  if (!word.trim() || isLoading.value) {
    return
  }
  
  aiStore.addTextWithClearTemp(word)
}

/**
 * 处理箭头点击
 * @param direction - 方向
 */
const handleArrowClick = (direction: 'up' | 'down') => {
  if (aiStore.auxiliaryWordsLoading) {
    return
  }
  
  if (isAIWordsMode.value) {
    if (direction === 'up') {
      aiStore.prevAuxiliaryPage()
    } else {
      aiStore.nextAuxiliaryPage()
    }
  } else {
    settingsStore.paginateCommonWords(direction === 'up' ? 'prev' : 'next')
  }
}

/**
 * 计算上一页按钮的禁用状态
 */
const isUpButtonDisabled = computed(() => {
  if (aiStore.auxiliaryWordsLoading) return true
  if (isAIWordsMode.value) {
    return aiStore.currentAuxiliaryPage <= 0
  }
  return settingsStore.commonWordsPage <= 0
})

/**
 * 计算下一页按钮的禁用状态
 */
const isDownButtonDisabled = computed(() => {
  if (aiStore.auxiliaryWordsLoading) return true
  if (isAIWordsMode.value) {
    return aiStore.currentAuxiliaryPage >= aiStore.totalAuxiliaryPages - 1
  }
  return settingsStore.commonWordsPage >= settingsStore.totalCommonWordsPages - 1
})

const handleRetry = () => {
  if (isAIWordsMode.value) {
    aiStore.retryFailedOperations()
  } else {
    const value = String(appStore.text || '')
    const length = Number(aiStore.tempInput || 0)
    const query = length > 0 && length <= value.length ? value.slice(-length) : value
    fetchLocalWords(query)
  }
}
</script>

<style scoped>
.auxiliary-words {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  position: relative;
  /* 移除 padding-top，由容器控制 */
}

/* 水平滚动容器 */
.words-scroll-container {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 1rem;
  overflow-x: auto;
  overflow-y: hidden;
  white-space: nowrap;
  width: 100%;
  height: 100%;
  padding: 0 0.5rem;
  
  /* 隐藏滚动条但保留功能 */
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE/Edge */
}

.words-scroll-container::-webkit-scrollbar {
  display: none; /* Chrome/Safari */
}

.word-chip {
  height: 3.5rem; /* 固定高度 */
  padding: 0 1.5rem;
  border: 1px solid #959595;
  border-radius: 0.5rem;
  background: white;
  cursor: pointer;
  font-size: 1.5rem;
  color: #252525;
  transition: all 0.15s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0; /* 防止压缩 */
  min-width: 4rem;
}

.word-chip:not(:disabled):hover {
  background: #f0f7ff;
  border-color: #2D85F0;
  color: #2D85F0;
}

.word-chip:not(:disabled):active {
  background: #D0F2FF;
  transform: scale(0.96);
  color: #2D85F0;
  border-color: #2D85F0;
}

/* 加载状态样式 */
.word-chip.loading {
  opacity: 0.6;
  cursor: not-allowed;
}

.word-chip:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.empty-placeholder {
  height: 3.5rem;
  width: 100%;
}

/* 移除旧的 Grid 样式 */
.words-grid,
.word-button,
.arrow-buttons,
.arrow-button,
.page-indicator {
  display: none;
}


/* 加载覆盖层 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1.04vw; /* 20px -> 1.04vw */
  z-index: 10;
}

.loading-spinner {
  width: 2.08vw; /* 40px -> 2.08vw */
  height: 2.08vw;
  border: 0.21vw solid #e0e0e0; /* 4px -> 0.21vw */
  border-top: 0.21vw solid #2D85F0;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.loading-text {
  font-size: 1.2rem;
  color: #666;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 错误覆盖层 */
.error-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 240, 240, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1.04vw;
  z-index: 10;
}

.error-message {
  font-size: 1rem;
  color: #d32f2f;
  text-align: center;
  max-width: 80%;
}

.retry-button {
  padding: 0.52vw 1.04vw; /* 10px 20px -> 0.52vw 1.04vw */
  background: #2D85F0;
  color: white;
  border: none;
  border-radius: 0.5rem;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.2s;
}

.retry-button:hover {
  background: #1B5DAD;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .auxiliary-words {
    padding: 0.52vw; /* 10px -> 0.52vw */
  }
  
  .words-grid {
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: repeat(4, auto);
    gap: 0.52vw;
  }
  
  .word-button {
    height: 3rem;
    width: 100%;
    font-size: 1.2rem;
  }
  
  .arrow-buttons {
    gap: 0.31vw; /* 6px -> 0.31vw */
    grid-column: span 3;
    justify-content: center;
  }
  
  .arrow-button {
    height: 3rem;
    width: 3rem;
  }
  
  .arrow-icon-img {
    width: 2.14vh;
    height: 2.14vh;
  }
  
  .page-indicator {
    font-size: 0.9rem;
    bottom: -1.25vw; /* -24px -> -1.25vw */
    padding: 0.21vw 0.63vw; /* 4px 12px -> 0.21vw 0.63vw */
  }
  
  .loading-spinner {
    width: 1.56vw; /* 30px -> 1.56vw */
    height: 1.56vw;
  }
  
  .loading-text {
    font-size: 1rem;
  }
}
</style> 
