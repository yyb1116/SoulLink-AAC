<template>
  <div class="function-bar">
    <button
      v-for="func in functions"
      :key="func.id"
      class="function-button"
      :class="`function-${func.action}`"
      @click="handleFunctionClick(func.action)"
    >
      <div class="icon-wrapper">
        <!-- 如果是声音动画图标，仍然使用 img，否则使用 emoji -->
        <template v-if="func.action === 'speak' && settingsStore.isReading">
          <img :src="currentSoundIcon" alt="reading" class="speak-animation-icon" />
        </template>
        <template v-else>
          <span class="emoji-icon">{{ func.emoji }}</span>
        </template>
      </div>
      <span class="function-text">{{ func.label }}</span>
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onUnmounted } from 'vue'
import soundIcon1 from '@/assets/icon/语音1.png'
import soundIcon2 from '@/assets/icon/语音2.png'
import soundIcon3 from '@/assets/icon/语音3.png'
import { useAppStore } from '@/stores/app'
import { useSettingsStore } from '@/stores/settings'

const appStore = useAppStore()
const settingsStore = useSettingsStore()

/**
 * 功能栏组件
 */

// 声音动画相关
const soundIcons = [soundIcon1, soundIcon2, soundIcon3]
const currentSoundIcon = ref(soundIcons[0])
let animationTimer: number | null = null

// 监听阅读状态，自动控制动画
watch(() => settingsStore.isReading, (isReading) => {
  if (isReading) {
    startSoundAnimation()
  } else {
    stopSoundAnimation()
  }
})

// 开始声音动画
const startSoundAnimation = () => {
  let currentIndex = 0
  
  // 立即显示第一张图片
  currentSoundIcon.value = soundIcons[currentIndex]
  
  // 设置定时器循环播放
  animationTimer = setInterval(() => {
    currentIndex = (currentIndex + 1) % soundIcons.length
    currentSoundIcon.value = soundIcons[currentIndex]
  }, 300) // 每300ms切换一张图片
}

// 停止声音动画
const stopSoundAnimation = () => {
  if (animationTimer) {
    clearInterval(animationTimer)
    animationTimer = null
  }
  // 回到第一张图片
  currentSoundIcon.value = soundIcons[0]
}

// 组件卸载时清理定时器
onUnmounted(() => {
  if (animationTimer) {
    clearInterval(animationTimer)
  }
})

// 动态计算场景模式
const currentScene = computed(() => {
  if (settingsStore.inputPreference.includes('场景:医疗')) {
    return '医疗'
  }
  return '日常'
})

// 动态计算当前模式（沟通/助手）
const currentModeLabel = computed(() => {
  return appStore.currentMode === 'communication' ? '沟通' : '助手'
})

// 切换场景模式
const toggleScene = () => {
  let pref = settingsStore.inputPreference
  // 简单的字符串替换逻辑
  if (pref.includes('场景:医疗')) {
    pref = pref.replace('场景:医疗', '场景:日常')
  } else if (pref.includes('场景:日常')) {
    pref = pref.replace('场景:日常', '场景:医疗')
  } else {
    // 如果未设置，默认切换到医疗（假设当前是日常）
    pref = `场景:医疗; ${pref}`
  }
  settingsStore.inputPreference = pref
  console.log('场景切换为:', pref.includes('场景:医疗') ? '医疗' : '日常')
}

// 切换沟通/助手模式
const toggleMode = () => {
  appStore.currentMode = appStore.currentMode === 'communication' ? 'agent' : 'communication'
  console.log('模式切换为:', appStore.currentMode)
}

// 功能按钮数据 - 使用 Emoji 替代 PNG 图标
const functions = computed(() => [
  { id: 1, label: '复制', emoji: '📄', action: 'copy' },
  { id: 2, label: '朗读', emoji: '🔊', action: 'speak' },
  { id: 3, label: currentScene.value, emoji: currentScene.value === '医疗' ? '🏥' : '🏠', action: 'scene' }, 
  { id: 5, label: currentModeLabel.value, emoji: currentModeLabel.value === '沟通' ? '💬' : '🤖', action: 'mode' },
  { id: 4, label: '设置', emoji: '⚙️', action: 'settings' }
])

// 处理功能点击
const handleFunctionClick = (action: string) => {
  if (action === 'copy') {
    // 复制文本 - 根据环境选择复制方式
    if (navigator.clipboard && window.isSecureContext) {
      // HTTPS环境使用原生clipboard API
      navigator.clipboard.writeText(appStore.text)
        .then(() => console.log('文本已复制到剪贴板'))
        .catch(err => {
          console.error('复制失败:', err)
          // 失败后使用Pinia模拟
          appStore.copyText()
        })
    } else {
      // 非HTTPS环境使用Pinia状态模拟
      appStore.copyText()
    }
  }
  
  if (action === 'speak') {
    if (settingsStore.isReading) {
      // 如果正在朗读，则停止
      console.log('停止朗读')
      settingsStore.stopReading()
    } else {
      // 如果没有朗读，则开始朗读
      console.log('开始朗读文本')
      settingsStore.readInputText()
    }
  }
  
  if (action === 'scene') {
    toggleScene()
  }
  
  if (action === 'mode') {
    toggleMode()
  }
  
  if (action === 'language') {
    // 语言切换功能（预留）
    console.log('语言切换功能')
  }
  
  if (action === 'settings') {
    console.log('打开设置面板')
    appStore.SettingsPanelVisible = true
  }
}
</script>

<style scoped>
.function-bar {
  display: flex;
  flex-direction: column;
  gap: 2rem; 
  align-items: center;
}

.function-button {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem; 
  padding: 0;
  border: none;
  background: none;
  cursor: pointer;
  transition: transform 0.2s, color 0.2s;
  color: #000000;
}

.function-button:hover {
  color: #2D85F0;
  transform: scale(1.05);
}

.function-button:active {
  color: #1B5DAD;
  transform: scale(0.95);
}

/* 图标容器 */
.icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 4.5vw;
  height: 4.5vw;
}

/* Emoji 图标样式 */
.emoji-icon {
  font-size: 3.5vw; /* 调整 Emoji 大小 */
  line-height: 1;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));
}

/* 声音动画图标样式 (仍使用图片) */
.speak-animation-icon {
  width: 100%;
  height: 100%;
  object-fit: contain;
  /* 保持原来的蓝色滤镜效果，如果需要的话，或者保持原色 */
  filter: brightness(0) saturate(100%) invert(41%) sepia(93%) saturate(1352%) hue-rotate(205deg) brightness(99%) contrast(101%);
}

.function-text {
  font-size: 1.6rem; 
  font-weight: 600;
  text-align: center;
  color: inherit;
  margin-top: 0.2rem;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .function-bar {
    flex-direction: row;
    gap: 1.5rem;
    padding: 0.5rem;
  }
  
  .icon-wrapper {
    width: 2.5rem;
    height: 2.5rem;
  }
  
  .emoji-icon {
    font-size: 2rem;
  }
  
  .function-text {
    font-size: 0.9rem;
  }
}
</style>
