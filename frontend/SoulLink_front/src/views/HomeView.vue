<script setup lang="ts">
import { onMounted } from 'vue'
import { LeftView, RightView, SettingsPanel, HistoryManager } from '@/views'
import { useAppStore } from '@/stores/app'
import { useSettingsStore } from '@/stores/settings'

const appStore = useAppStore()
const settingsStore = useSettingsStore()

// 组件挂载时，加载用户设置 (如 API Key, 模型偏好等)
// 确保应用启动时状态是正确的
onMounted(() => {
  settingsStore.loadSettings()
})

</script>

<template>
  <div class="app-layout">
    <!-- 左侧面板 (占宽 65%) -->
    <!-- 功能: 核心输入区、九宫格键盘、候选词推荐 -->
    <aside class="left-panel">
      <LeftView />
    </aside>

    <!-- 右侧面板 (占宽 35%) -->
    <!-- 功能: 聊天历史、急救短语、功能菜单 -->
    <aside class="right-panel">
      <RightView />
    </aside>
    
    <!-- 全局弹窗组件 -->
    
    <!-- 设置面板 -->
    <!-- 通过 appStore.SettingsPanelVisible 控制显示 -->
    <div v-if="appStore.SettingsPanelVisible" class="settings-panel">
      <SettingsPanel />
    </div>
    
    <!-- 历史记录管理器 -->
    <!-- 通过 appStore.HistoryManagerVisible 控制显示 -->
    <HistoryManager v-if="appStore.HistoryManagerVisible" class="history-manager" />
  </div>
</template>

<style>
/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  height: 100%;
  width: 100%;
  overflow: hidden; /* 防止页面整体滚动，内容在面板内滚动 */
}

#app {
  font-family: 'Roboto', 'Noto Sans JP', -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  height: 100%;
  width: 100%;
  background: #e8e8e8;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 主容器布局 */
.app-layout {
  width: 100%;
  height: 100%;
  max-width: 100%;
  max-height: 100%;
  background: white;
  border-radius: 0.75rem;
  overflow: hidden;
  display: grid;
  /* 核心布局: 左侧占 65%，右侧占 35% */
  grid-template-areas: "left right";
  grid-template-columns: 65fr 35fr;
  gap: 0; 
  background: #E3F2FD;
}

/* 各面板基础样式 */
.left-panel,
.right-panel {
  position: relative;
  height: 100%;
  overflow: hidden;
}

.left-panel {
  grid-area: left;
  background: #E3F2FD;
  border-right: 1px solid #e0e0e0;
}

.right-panel {
  grid-area: right;
  background: #ffffff;
}

/* 弹窗遮罩层样式 */
.settings-panel {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.5); /* 半透明黑色遮罩 */
  z-index: 9998; /* 确保在最上层 */
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(0.25rem); /* 背景模糊效果 */
}

/* 历史记录弹窗 */
.history-manager {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.5);
  z-index: 9997;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(0.25rem);
}

/* 全局 CSS 变量定义 */
:root {
  --color-primary: #2D85F0;
  --color-secondary: #E3F2FD;
  --color-surface: #ffffff;
  --color-on-surface: #202124;
  --color-outline: #bdbdbd;
}

/* 响应式布局适配 */
/* 平板设备 */
@media (max-width: 1024px) {
  .app-layout {
    grid-template-columns: 60fr 40fr; /* 调整比例 */
  }
}

/* 移动设备 */
@media (max-width: 768px) {
  .app-layout {
    grid-template-areas: 
      "right"
      "left"; /* 变为上下布局，右侧(聊天窗口)在上方? 或者是功能栏在上方 */
    grid-template-columns: 1fr;
    grid-template-rows: 40fr 60fr;
  }
  
  .left-panel {
    border-right: none;
    border-top: 1px solid #e0e0e0;
  }
}
</style>
