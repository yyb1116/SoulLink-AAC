<template>
  <div class="left-view">
    <!-- 输入框区域 -->
    <div class="input-section">
      <InputTextarea />
    </div>

    <!-- 26键全键盘 -->
    <div class="keypad-section">
      <QwertyKeypad />
    </div>
    
    <!-- 分割线 -->
    <div class="divider"></div>
    
    <!-- 候选区域：垂直布局 -->
    <div class="candidates-section">
      <!-- 第一行：本地候选词 -->
      <div class="candidate-row">
        <h3 class="row-title">候选词</h3>
        <div class="words-wrapper">
          <AuxiliaryWords />
        </div>
      </div>
      
      <!-- 第二行：AI推荐词 -->
      <div class="candidate-row">
        <h3 class="row-title">推荐词</h3>
        <div class="words-wrapper">
          <AuxiliaryWords mode="ai" />
        </div>
      </div>
      
      <!-- 第三行：AI推荐句 -->
      <div class="candidate-row sentence-row">
        <h3 class="row-title">推荐句</h3>
        <div class="words-wrapper">
          <SuggestionSentences />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { QwertyKeypad, AuxiliaryWords, SuggestionSentences, InputTextarea } from '@/components'

/**
 * 左侧视图 - 包含输入框、26键全键盘和垂直排列的候选区域
 */
</script>

<style scoped>
.left-view {
  display: flex;
  flex-direction: column;
  height: 100%;
  width: 100%;
  background-color: #E3F2FD;
  position: relative;
  padding: 1.5rem;
  gap: 1rem;
}

/* 输入框区域 */
.input-section {
  flex: 0 0 auto;
  height: 8rem; /* 适当的高度 */
  background: white;
  border-radius: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  overflow: hidden;
}

/* 九宫格键盘区域 */
.keypad-section {
  flex: 0 0 auto;
  display: flex;
  justify-content: center;
  padding: 0.5rem;
  background: white;
  border-radius: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

/* 分割线 */
.divider {
  width: 100%;
  height: 1px;
  background-color: #e0e0e0;
}

/* 候选区域 - 垂直布局 */
.candidates-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
  min-height: 0;
  overflow-y: auto;
}

.candidate-row {
  background: white;
  border-radius: 1rem;
  padding: 0.5rem 0.8rem; /* 减少垂直内边距 */
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  flex: 0 0 auto;
  height: auto; /* 让高度自适应内容 */
}

.sentence-row {
  flex: 1; /* 推荐句占据剩余空间 */
  min-height: 10rem;
  overflow: hidden; /* 防止内部溢出撑大 */
}

.row-title {
  font-size: 1rem; /* 稍微调小字体 */
  color: #666;
  margin-bottom: 0.3rem; /* 减少标题下边距 */
  font-weight: 500;
  padding-left: 0.5rem;
  border-left: 4px solid #2D85F0;
}

.words-wrapper {
  flex: 1;
  overflow: hidden;
  position: relative;
  min-height: 4rem; /* 确保有足够高度显示滚动内容 */
}

/* 响应式布局 */
@media (max-width: 768px) {
  .left-view {
    padding: 0.5rem;
    gap: 0.5rem;
  }
  
  .input-section {
    height: 6rem;
  }
}
</style>
