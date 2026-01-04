<template>
  <div class="health-assistant-window">
    <!-- 顶部状态栏 (模拟生命体征) -->
    <div class="status-bar">
      <div class="status-item">
        <span class="status-label">HR</span>
        <span class="status-value heart-rate">{{ heartRate }}</span>
        <span class="status-unit">bpm</span>
      </div>
      <div class="status-item">
        <span class="status-label">SpO2</span>
        <span class="status-value spo2" :class="{ 'warning': spo2 < 95 }">{{ spo2 }}</span>
        <span class="status-unit">%</span>
      </div>
      <div class="status-item title">
        <span>健康助手</span>
      </div>
    </div>
    
    <!-- 中间对话区域 -->
    <div class="chat-messages" ref="messagesRef">
      <div v-if="appStore.healthHistory.length === 0" class="empty-state">
        <div class="welcome-text">
          <h3>你好，我是你的专属小助手</h3>
          <p>我可以帮你解答医学问题，也可以陪你解乏,有我在你并不孤单。</p>
        </div>
      </div>
      
      <div 
        v-for="item in appStore.healthHistory" 
        :key="item.id" 
        class="message-bubble-wrapper"
        :class="{ 'message-left': item.role === 'assistant', 'message-right': item.role !== 'assistant' }"
      >
        <div 
          class="message-bubble"
          :class="{ 'bubble-assistant': item.role === 'assistant', 'bubble-user': item.role !== 'assistant' }"
        >
          <!-- 文本内容 -->
          <div class="message-content">{{ item.content }}</div>
          
          <!-- 列表项展示 (仅助手) -->
          <div v-if="item.list_items && item.list_items.length > 0" class="list-items">
            <div v-for="(li, idx) in item.list_items" :key="idx" class="list-item">
              {{ li }}
            </div>
          </div>
        </div>
      </div>
      
      <!-- 加载中状态 -->
      <div v-if="isLoading" class="message-bubble-wrapper message-left">
        <div class="message-bubble bubble-assistant loading-bubble">
          <span class="dot">.</span><span class="dot">.</span><span class="dot">.</span>
        </div>
      </div>
    </div>
    
    <!-- 底部操作区 -->
    <div class="bottom-area">
      <!-- 快捷回复按钮 -->
      <div class="quick-replies" v-if="currentQuickReplies.length > 0">
        <button 
          v-for="(reply, idx) in currentQuickReplies" 
          :key="idx" 
          class="quick-reply-btn"
          @click="sendMessage(reply)"
        >
          {{ reply }}
        </button>
      </div>
      
      <!-- 输入框 -->
      <div class="input-area">
        <input 
          v-model="appStore.text" 
          type="text" 
          placeholder="输入..." 
          @keyup.enter="handleSend"
          :disabled="isLoading"
        />
        <button class="send-btn" @click="handleSend" :disabled="!appStore.text.trim() || isLoading">
          发送
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, nextTick, onMounted, computed } from 'vue'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()
const messagesRef = ref<HTMLElement | null>(null)
const isLoading = ref(false)

// 模拟状态数据
const heartRate = ref(75)
const spo2 = ref(98)

// 自动刷新状态 (Mock)
onMounted(() => {
  setInterval(() => {
    heartRate.value = 60 + Math.floor(Math.random() * 20)
    spo2.value = 94 + Math.floor(Math.random() * 6)
  }, 3000)
})

// 获取最新的快捷回复 (取最后一条助手消息的)
const currentQuickReplies = computed(() => {
  if (appStore.healthHistory.length > 0) {
    // 找到第一条助手消息 (历史是倒序的，最新的在最前)
    const lastAssistantMsg = appStore.healthHistory.find(m => m.role === 'assistant')
    if (lastAssistantMsg && lastAssistantMsg.quick_replies) {
      return lastAssistantMsg.quick_replies
    }
  }
  return ['我想休息', '详细说说', '换个话题'] // 默认兜底
})

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

watch(() => appStore.healthHistory.length, scrollToBottom)

const handleSend = () => {
  if (appStore.text.trim()) {
    sendMessage(appStore.text)
  }
}

const sendMessage = async (text: string) => {
  await appStore.sendToHealthAgent(text)
  scrollToBottom()
}
</script>

<style scoped>
.health-assistant-window {
  width: 100%;
  height: 100%;
  background: #f0f4f8; /* 稍微不同的背景色区分模式 */
  border-radius: 1rem;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  font-family: 'Segoe UI', sans-serif;
}

/* 状态栏 */
.status-bar {
  background: #2D85F0;
  color: white;
  padding: 0.8rem 1rem;
  display: flex;
  gap: 1.5rem;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.status-item {
  display: flex;
  align-items: baseline;
  gap: 0.3rem;
}

.status-label {
  font-size: 0.8rem;
  opacity: 0.8;
}

.status-value {
  font-size: 1.4rem;
  font-weight: bold;
}

.status-unit {
  font-size: 0.8rem;
  opacity: 0.8;
}

.heart-rate {
  color: #ffccc7;
}

.spo2 {
  color: #d9f7be;
}

.spo2.warning {
  color: #ff4d4f;
  animation: flash 1s infinite;
}

.title {
  margin-left: auto;
  font-size: 1.1rem;
  font-weight: 500;
}

/* 消息区域 */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column-reverse; /* 倒序 */
  gap: 1.2rem;
}

.message-bubble-wrapper {
  display: flex;
  width: 100%;
}

.message-right {
  justify-content: flex-end;
}

.message-left {
  justify-content: flex-start;
}

.message-bubble {
  padding: 1rem;
  max-width: 85%;
  box-shadow: 0 2px 6px rgba(0,0,0,0.08);
  font-size: 1.3rem; /* 大字体 AAC */
  line-height: 1.5;
}

.bubble-user {
  background: #2D85F0;
  color: white;
  border-radius: 1.2rem 1.2rem 0 1.2rem;
}

.bubble-assistant {
  background: white;
  color: #333;
  border-radius: 1.2rem 1.2rem 1.2rem 0;
  border: 1px solid #e0e0e0;
}

/* 列表项样式 */
.list-items {
  margin-top: 0.8rem;
  border-top: 1px solid #eee;
  padding-top: 0.5rem;
}

.list-item {
  font-size: 1.1rem;
  padding: 0.4rem 0;
  color: #555;
  border-bottom: 1px dashed #f0f0f0;
}

.list-item:last-child {
  border-bottom: none;
}

/* 底部区域 */
.bottom-area {
  background: white;
  padding: 1rem;
  border-top: 1px solid #eee;
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
}

/* 快捷回复 */
.quick-replies {
  display: flex;
  gap: 0.8rem;
  overflow-x: auto;
  padding-bottom: 0.2rem;
}

.quick-reply-btn {
  flex: 1;
  white-space: nowrap;
  padding: 0.8rem 1.2rem;
  background: #f0f7ff;
  border: 1px solid #2D85F0;
  color: #2D85F0;
  border-radius: 2rem;
  font-size: 1.1rem;
  cursor: pointer;
  transition: all 0.2s;
  text-align: center;
}

.quick-reply-btn:hover {
  background: #2D85F0;
  color: white;
}

/* 输入框 */
.input-area {
  display: flex;
  gap: 0.8rem;
}

input {
  flex: 1;
  padding: 0.8rem;
  border: 2px solid #eee;
  border-radius: 0.8rem;
  font-size: 1.1rem;
  outline: none;
}

input:focus {
  border-color: #2D85F0;
}

.send-btn {
  padding: 0 1.5rem;
  background: #2D85F0;
  color: white;
  border: none;
  border-radius: 0.8rem;
  font-size: 1.1rem;
  cursor: pointer;
}

.send-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.loading-bubble {
  padding: 0.5rem 1rem;
}

.dot {
  animation: dot-blink 1.4s infinite ease-in-out both;
  font-size: 1.5rem;
  line-height: 1;
}

.dot:nth-child(1) { animation-delay: -0.32s; }
.dot:nth-child(2) { animation-delay: -0.16s; }

@keyframes dot-blink {
  0%, 80%, 100% { opacity: 0; }
  40% { opacity: 1; }
}

@keyframes flash {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.empty-state {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: #888;
}
</style>