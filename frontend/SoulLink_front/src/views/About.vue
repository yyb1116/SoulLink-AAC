<script lang="ts" setup>
import { ref } from 'vue'
import { ProductIntroduction, About, Acknowledgements, FAQ } from '@/components'
const activeTab = ref(1)
</script>
<template>
    <div class="about-page">
        <div>
            <ul>
                <li>
                    <button @click="activeTab = 1" :class="{ active: activeTab === 1 }">产品介绍</button>
                    <button @click="activeTab = 2" :class="{ active: activeTab === 2 }">关于作者</button>
                    <button @click="activeTab = 3" :class="{ active: activeTab === 3 }">致谢名单</button>
                    <button @click="$router.push('/')">返回</button>
                </li>
            </ul>
        </div>
        <div v-if="activeTab === 1">
            <ProductIntroduction />
        </div>
        <div v-if="activeTab === 2">
            <About />
        </div>
        <div v-if="activeTab === 3">
            <Acknowledgements />
        </div>
        <div v-if="activeTab === 4">
            <FAQ />
        </div>
    </div>
</template>

<style scoped>
.about-page {
    width: 1920px;
    height: 100%;
    margin: 0 auto;
    background-color: #ffffff;
}
li {
    height: 5.5rem;
    width: 100%;
    background-color: #e4f3fb;
    padding: 0 5.9375rem;
    display: flex;
    justify-content: flex-end;
    align-items: center;
    gap: 2.625rem;
}
button {
    background: transparent;
    border: none;
    box-shadow: none;
    outline: none;
    color: #30728c;
    font-size: 1.25rem;
    font-weight: 500;
    display: flex;
    align-items: center;
    height: 100%;
    padding: 0.5rem 1.75rem;
    border-radius: 999px;
    cursor: pointer;
    transition: background-color 0.2s ease, color 0.2s ease, transform 0.1s ease;
}
button:hover {
    background-color: rgba(48, 114, 140, 0.12);
    transform: translateY(-1px);
}
button.active {
    background-color: #30728c;
    color: #ffffff;
}
</style>
