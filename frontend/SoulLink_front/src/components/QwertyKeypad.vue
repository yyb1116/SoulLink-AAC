<template>
  <div class="qwerty-keypad">
    <div class="keyboard-rows">
      <!-- 数字行: 1-0 -->
      <div class="keyboard-row">
        <button
          v-for="key in row0"
          :key="key"
          class="key-button"
          @click="handleKeyClick(key)"
        >
          {{ key }}
        </button>
      </div>

      <!-- 第一行: Q-P -->
      <div class="keyboard-row">
        <button
          v-for="key in row1"
          :key="key"
          class="key-button"
          @click="handleKeyClick(key)"
        >
          {{ key }}
        </button>
      </div>

      <!-- 第二行: A-L -->
      <div class="keyboard-row">
        <div class="spacer-half"></div>
        <button
          v-for="key in row2"
          :key="key"
          class="key-button"
          @click="handleKeyClick(key)"
        >
          {{ key }}
        </button>
        <div class="spacer-half"></div>
      </div>

      <!-- 第三行: Z-M + 标点 + 清除 + 发送 + 删除 -->
      <div class="keyboard-row">
        <button
          v-for="key in row3"
          :key="key"
          class="key-button"
          @click="handleKeyClick(key)"
        >
          {{ key }}
        </button>
        <button
          v-for="symbol in punctuationKeys"
          :key="symbol"
          class="key-button key-symbol"
          @click="handleKeyClick(symbol)"
        >
          {{ symbol }}
        </button>
        <button class="key-button key-clear" @click="handleClear">
          <span>清除</span>
        </button>
        
        <!-- 发送键 -->
        <button class="key-button key-send" @click="handleSend">
          <img class="action-icon" src="@/assets/icon/up.png" alt="send" />
          <span>发送</span>
        </button>

        <!-- 删除键 -->
        <button class="key-button key-delete" @click="handleDelete">
          <img class="delete-icon" src="@/assets/icon/delete.png" alt="delete" />
          <span>删除</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import { useSettingsStore } from '@/stores/settings'
import { useAi_Store } from '@/stores/ai'
import { AI_APIService } from '@/services/AI_API'
import aigc from '@/assets/aigei_com.mp3'

const appStore = useAppStore()
const settingsStore = useSettingsStore()
const aiStore = useAi_Store()
let chatAbortController: AbortController | null = null

/**
 * 26键全键盘组件 (QwertyKeypad)
 */

const row0 = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']
const row1 = ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P']
const row2 = ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L']
const row3 = ['Z', 'X', 'C', 'V', 'B', 'N', 'M']
const punctuationKeys = ['，', '。', '？', '！']

// 处理发送 (Send)
const handleSend = async () => {
  const textToSend = appStore.text.trim()
  if (!textToSend) return

  if (import.meta.env.DEV) {
    console.log('发送文本:', textToSend, '当前模式:', appStore.currentMode)
  }

  if (appStore.currentMode === 'communication') {
    // 沟通模式：只上屏，不回复，也不调用任何后端智能体接口
    appStore.addHistory(textToSend, 'user')
    // 清空输入框和临时状态
    aiStore.clearTempInput()
    appStore.text = ''
  } else {
    // 智能体模式：调用统一的发送 Action
    await appStore.sendToHealthAgent(textToSend)
    // sendToHealthAgent 内部会处理输入框清空
    aiStore.clearTempInput()
  }
}

const handleKeyClick = (key: string) => {
  const letter = key.toLowerCase()
  const isNumberOrSymbol = /^[0-9，。！？,.?!]$/.test(key)
  if (import.meta.env.DEV) {
    console.log('Key clicked:', letter)
  }

  // 播放音效
  if (settingsStore.enableSound) {
    const audio = new Audio(aigc)
    audio.play().catch(e => console.error('Audio play failed', e))
  }

  if (appStore.currentMode === 'agent') {
    appStore.text = appStore.text + (isNumberOrSymbol ? key : letter)
  } else {
    if (isNumberOrSymbol) {
      appStore.text = appStore.text + key
      if (aiStore.hasTempInput) {
        aiStore.clearTempInput()
      }
    } else {
      appStore.text = appStore.text + letter
      aiStore.addTempChar()
    }
  }
}

// 处理删除
const handleDelete = () => {
  const currentText = appStore.text
  if (currentText.length > 0) {
    appStore.text = currentText.slice(0, -1)
    
    if (aiStore.hasTempInput) {
      aiStore.removeTempChar()
    }
  }
}

const handleClear = () => {
  aiStore.clearAll()
  appStore.text = ''
}
</script>

<style scoped>
.qwerty-keypad {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 0.5rem;
}

.keyboard-rows {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  width: 100%;
  height: 100%;
}

.keyboard-row {
  display: flex;
  justify-content: center;
  gap: 0.8rem;
  flex: 1;
}

.key-button {
  flex: 1;
  border: none;
  outline: none;
  border-radius: 0.75rem;
  background: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
  font-weight: 600;
  color: #333;
  box-shadow: 0 4px 0 rgba(0, 0, 0, 0.1);
  transition: all 0.1s ease;
  min-width: 0; /* 防止flex子项溢出 */
}

.key-button:active {
  transform: translateY(4px);
  box-shadow: none;
  background: #e6f7ff;
  color: #2D85F0;
}

.key-send {
  flex: 1.5; /* 发送键稍宽 */
  background: #f6ffed;
  color: #52c41a;
  gap: 0.2rem;
  font-size: 1.2rem;
}

.key-send:active {
  background: #d9f7be;
  color: #389e0d;
}

.key-symbol {
  flex: 1;
}

.key-clear {
  flex: 1.5;
  background: #fff7e6;
  color: #fa541c;
  font-size: 1.2rem;
}

.key-clear:active {
  background: #ffd591;
  color: #d4380d;
}

.key-delete {
  flex: 1.5; /* 删除键稍宽 */
  background: #fff1f0;
  color: #ff4d4f;
  gap: 0.2rem;
  font-size: 1.2rem;
}

.key-delete:active {
  background: #ffccc7;
  color: #cf1322;
}

.delete-icon, .action-icon {
  width: 1.5rem;
  height: 1.5rem;
}

.spacer-half {
  flex: 0.5;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .keyboard-row {
    gap: 0.3rem;
  }
  
  .key-button {
    font-size: 1.5rem;
    border-radius: 0.4rem;
  }
  
  .key-delete {
    font-size: 1rem;
  }
  
  .delete-icon {
    width: 1.2rem;
    height: 1.2rem;
  }
}
</style>
