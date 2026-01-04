<template>
  <div class="chat-window">
    <div class="chat-header">
      <h3 class="title">对话记录</h3>
      <button class="clear-btn" @click="appStore.clearHistory()">清空</button>
    </div>
    
    <div class="chat-messages" ref="messagesRef">
      <div v-if="appStore.history.length === 0" class="empty-state">
        <img src="@/assets/icon/history.png" alt="暂无消息" class="empty-icon" />
        <p>暂无对话记录</p>
      </div>
      
      <div 
        v-for="item in appStore.history" 
        :key="item.id" 
        class="message-bubble-wrapper"
        :class="{ 'message-left': item.role === 'assistant', 'message-right': item.role !== 'assistant' }"
      >
        <div 
          class="message-bubble"
          :class="{ 'bubble-assistant': item.role === 'assistant', 'bubble-user': item.role !== 'assistant' }"
        >
          <div class="message-content">{{ item.text }}</div>
          <div class="message-time">{{ item.time }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import { ref, watch, nextTick } from 'vue'

const appStore = useAppStore()
const messagesRef = ref<HTMLElement | null>(null)

// 自动滚动到底部
watch(() => appStore.history.length, () => {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
})
</script>

<style scoped>
.chat-window {
  width: 100%;
  height: 100%;
  background: white;
  border-radius: 1rem;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  padding: 1rem;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.title {
  font-size: 1.2rem;
  color: #333;
  margin: 0;
}

.clear-btn {
  color: #999;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 0.9rem;
}

.clear-btn:hover {
  color: #ff4d4f;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column-reverse; /* 倒序显示，最新的在最下面 */
  gap: 1rem;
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
  padding: 0.8rem 1rem;
  max-width: 90%;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.bubble-user {
  background: #e6f7ff;
  border-radius: 1rem 1rem 0 1rem;
}

.bubble-assistant {
  background: #f5f5f5;
  border-radius: 1rem 1rem 1rem 0;
  border: 1px solid #e8e8e8;
}

.message-content {
  font-size: 1.2rem;
  color: #333;
  line-height: 1.4;
  word-break: break-all;
}

.message-time {
  font-size: 0.8rem;
  color: #999;
  margin-top: 0.4rem;
  text-align: right;
}

.empty-state {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #ccc;
  gap: 1rem;
}

.empty-icon {
  width: 4rem;
  opacity: 0.5;
}
</style>
