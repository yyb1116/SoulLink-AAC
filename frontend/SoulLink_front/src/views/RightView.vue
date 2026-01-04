<template>
  <div class="right-view">
    <!-- 主要内容区域：聊天窗口 + 急救短语 -->
    <div class="main-content">
      <!-- 聊天窗口 / 健康助手 (上方) -->
      <div class="chat-section">
        <ChatWindow v-if="appStore.currentMode === 'communication'" />
        <HealthAssistantWindow v-else-if="appStore.currentMode === 'agent'" />
      </div>
      
      <!-- 急救短语 (下方) -->
      <div class="emergency-section">
        <EmergencyPhrases />
      </div>
    </div>

    <!-- 功能栏 (右侧边栏) -->
    <div class="sidebar">
      <FunctionBar />
    </div>
  </div>
</template>

<script setup lang="ts">
import { FunctionBar, ChatWindow, EmergencyPhrases, HealthAssistantWindow } from '@/components'
import { useAppStore } from '@/stores/app'

const appStore = useAppStore()

/**
 * 右侧视图 - 包含聊天窗口、急救短语和功能栏
 */
</script>

<style scoped>
.right-view {
  display: flex;
  flex-direction: row;
  height: 100%;
  width: 100%;
  background-color: #E3F2FD;
  padding: 1rem;
  gap: 1rem;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  height: 100%;
  min-width: 0; /* 防止溢出 */
}

.chat-section {
  flex: 1; /* 占据剩余空间 */
  min-height: 0; /* 允许滚动 */
  background: white;
  border-radius: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.emergency-section {
  height: 40%; /* 固定比例或自适应 */
  background: white;
  border-radius: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  overflow: hidden;
}

.sidebar {
  flex: 0 0 auto;
  width: 6rem; /* 功能栏宽度 */
  display: flex;
  justify-content: center;
  padding-top: 1rem;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .right-view {
    flex-direction: column;
    padding: 0.5rem;
  }
  
  .sidebar {
    width: 100%;
    height: auto;
    flex-direction: row;
    padding-top: 0;
  }
  
  .emergency-section {
    height: auto;
    flex: 0 0 auto;
  }
}
</style> 