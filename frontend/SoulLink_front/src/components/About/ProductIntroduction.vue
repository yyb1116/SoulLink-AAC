<script lang="ts" setup>
</script>
<template>
    <div class="container">
<h1 class="title">SoulLink —— 守护渐冻生命的“数字外骨骼”与自主智能体</h1>

<p class="description">
    <strong>【定位重塑：不仅仅是沟通，更是独立的智能生命】</strong>
    “灵犀 SoulLink” 是一款专为渐冻症（ALS）、脑瘫、中风后遗症等运动障碍人群打造的下一代
    <strong>自主智能体（Agent）系统</strong>。与市面上传统的机械式 AAC 工具截然不同，“灵犀”被设计为患者的“外骨骼大脑”和“心灵伙伴”。 它不只是被动地等待输入，而是一个具备独立思考潜力的智能中枢，旨在通过 Agent 的进化，探索科技如何最大程度地替代人类进行精准监护，重塑患者的自由与尊严。
</p>

<p class="description">
    <strong>【核心技术：语义预测与多模态 Agent 交互】</strong>
    系统开创性地采用了<strong>“语义预测沟通 + Agent 交互”</strong>模式。 依托前沿的大语言模型（LLM），“灵犀”能够精准捕捉用户的微小语义意图，通过极简的眼动或单指操作，基于上下文智能预测完整心声，极大地降低了表达的生理负担。 更重要的是，系统内置了分级响应机制：从心理层面的共情陪伴，到生活层面的知识问答，直至生存层面的紧急预警，确保在不同场景下都能提供最适宜的支持。
</p>

<p class="description">
    <strong>【自主进化：主动健康监护与工具调用】</strong>
    我们正在赋予“灵犀”自主检测与协作的能力。通过接入<strong>状态/传感器 MCP (Status MCP)</strong>，智能体能够实时感知患者的心率、血氧等生命体征，一旦发现异常即刻触发紧急救援逻辑。 同时，它能根据患者需求自主调用<strong>医学搜索 (Medical Search)</strong> 和<strong>增强记忆 (Memory MCP)</strong> 等多元化工具，协助患者处理复杂的康复资讯或管理个人生活档案。 这种 Agent 的自主性，让“灵犀”从一个静止的界面变成了一个能与人类医疗团队、家属高效协作的数字化助手。
</p>

<p class="description">
    <strong>【社会价值：降低家庭负担，提升幸福指数】</strong>
    我们的终极愿景是利用 Agent 的无限可能，将家属从繁重且焦虑的 24 小时监护中部分解脱出来，让“灵犀”承担起部分专业监护人的职责。通过“1个结论 + 3个快捷键”的高效输出模式，沟通变得前所未有的顺畅，让家人因为“理解”而安心，让患者因为“掌控”而幸福。 我们致力于让每一位 AAC 用户都不再是孤独的孤岛，通过人工智能的赋能，产生身体与心灵的双重便利，让生命在科技的守护下重焕光彩。
</p>

<p class="reference">
    本项目参考了 Google 论文
    <i>"Using large language models to accelerate communication for eye gaze typing users with ALS"</i>
    的设计理念，旨在探索大语言模型在辅助沟通领域的应用落地潜力。
</p>
    </div>

</template>
<style>
h1.title {
    font-size: 4.6875rem;
    color: #30728c;
    text-align: center;
    font-weight: 600;
    margin-top: 2.625rem;
}
.description {
    font-size: 1.5rem;
    color: #30728c;
    line-height: 1.6;
    width:70%;
    margin: 0 auto;
    line-height: 2rem;
    text-indent: 2em;
    margin-top: 1.625rem;
}
.reference {
    font-size: 1rem;
    color: #30728c;
    width: 70%;
    margin: 1rem auto;
    text-align: center;
    font-style: italic;
    opacity: 0.8;
}
.features {
    display: flex;
    justify-content: center;
    align-items: center;
    width: 70%;
    margin: 0 auto;
    gap: 2rem;
}

.features {
    display: flex;
    justify-content: center;
    align-items: flex-start;
    width: 70%;
    margin: 2rem auto 0 auto;
    gap: 2rem;
}

.image-main {
    width: 50.9375vw;
    height: 50.9259vh;
    object-fit: contain;
}

.features-right {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    justify-content: space-between;
    height: 100%;
}

.image-right-top,
.image-right-bottom {
    width: 25.7917vw;
    height: 24.8148vh;
    object-fit: contain;
}
</style>