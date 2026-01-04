<template>
  <div class="emergency-phrases">
    <h3 class="title">急救短语</h3>
    <div class="phrases-grid">
      <button 
        v-for="(phrase, index) in phrases" 
        :key="index"
        class="phrase-card"
        :class="phrase.type"
        @click="handlePhraseClick(phrase.text)"
      >
        <div class="phrase-content">
          <span class="phrase-icon" :class="{ 'icon-pulse': phrase.type === 'danger' }">{{ phrase.icon }}</span>
          <span class="phrase-text">{{ phrase.text }}</span>
        </div>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAppStore } from '@/stores/app'
import { useSettingsStore } from '@/stores/settings'

const appStore = useAppStore()
const settingsStore = useSettingsStore()

const phrases = [
  { text: '救命', type: 'danger', icon: '🆘' },
  { text: '我不舒服', type: 'warning', icon: '🤢' },
  { text: '疼', type: 'warning', icon: '😣' },
  { text: '呼吸困难', type: 'danger', icon: '🫁' },
  { text: '帮我叫医生', type: 'urgent', icon: '👨‍⚕️' },
  { text: '我要喝水', type: 'normal', icon: '💧' },
  { text: '我要上厕所', type: 'normal', icon: '🚻' },
  { text: '推我出去', type: 'normal', icon: '🦽' }
]

const handlePhraseClick = (text: string) => {
  // 直接设置为当前文本
  appStore.text = text
  // 自动添加到历史记录
  appStore.addHistory(text)
  // 自动朗读（如果开启）
  if (settingsStore.enableSound) {
    settingsStore.readInputText()
  }
}
</script>

<style scoped>
.emergency-phrases {
  width: 100%;
  padding: 1rem;
  background: white;
  border-radius: 1rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  height: 100%;
}

.title {
  font-size: 1.25rem;
  color: #333;
  margin: 0;
  padding-left: 0.5rem;
  border-left: 4px solid #ff4d4f;
  font-weight: 600;
}

.phrases-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  flex: 1;
  overflow-y: auto;
  padding: 0.5rem; /* 为阴影留出空间 */
}

.phrase-card {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem 0.5rem; /* 减小垂直内边距，给内容更多空间 */
  border: none;
  border-radius: 1rem;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
}

.phrase-card:hover {
  transform: translateY(-2px) scale(1.02);
  box-shadow: 0 8px 15px rgba(0, 0, 0, 0.1);
  z-index: 1;
}

.phrase-card:active {
  transform: translateY(1px) scale(0.98);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.phrase-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem; /* 减小图文间距 */
}

.phrase-icon {
  font-size: 2.5rem; /* 调小图标尺寸，防止遮挡 */
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));
  margin-bottom: 0; /* 移除底部外边距 */
  line-height: 1;
}

.phrase-text {
  font-size: 1.4rem; /* 保持较大的文字尺寸，确保清晰 */
  font-weight: 700;
  text-shadow: 0 1px 1px rgba(255,255,255,0.8);
  line-height: 1.2;
}

/* 紧急程度样式 - 渐变色升级 */
.danger {
  background: linear-gradient(135deg, #fff1f0 0%, #ffccc7 100%);
  border: 1px solid rgba(255, 77, 79, 0.2);
}
.danger .phrase-text { color: #cf1322; }
.danger .phrase-icon { animation-duration: 1.5s; }

.warning {
  background: linear-gradient(135deg, #fffbe6 0%, #ffe58f 100%);
  border: 1px solid rgba(250, 173, 20, 0.2);
}
.warning .phrase-text { color: #d48806; }

.urgent {
  background: linear-gradient(135deg, #e6f7ff 0%, #bae7ff 100%);
  border: 1px solid rgba(24, 144, 255, 0.2);
}
.urgent .phrase-text { color: #096dd9; }

.normal {
  background: linear-gradient(135deg, #f0f5ff 0%, #d6e4ff 100%);
  border: 1px solid rgba(47, 84, 235, 0.1);
}
.normal .phrase-text { color: #2f54eb; }

/* 呼吸动画 - 用于 Danger 级别的图标 */
@keyframes pulse-animation {
  0% { transform: scale(1); }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); }
}

.icon-pulse {
  animation: pulse-animation 2s infinite ease-in-out;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .phrase-icon {
    font-size: 2rem;
  }
  .phrase-text {
    font-size: 1.1rem;
  }
}
</style>
