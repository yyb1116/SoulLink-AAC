<script lang="ts" setup>
</script>
<template>
<div class="container">
        <div class="section">
            <h2 class="section-title-bold">关于项目</h2>
            <div class="team-group">
                <div class="team-member">
                    <div class="team-member-info">
                        <h3 class="team-member-name">独立开发者</h3>
                        <p class="team-member-role">全栈开发</p>
                        <p class="team-member-bio">致力于打造智能、便捷的语音交互助手，为AAC用户群体提供优质的服务体验。</p>
                    </div>
                    <div class="team-member-photo">
                        <img src="/logo.png" alt="Developer">
                    </div>
                </div>
            </div>
        </div>

        <div class="section">
            <h2 class="section-title">联系方式</h2>
        <p class="team-member-bio-text">如有问题或建议，欢迎随时联系。</p>
        </div>
        
    </div>
</template>
<style scoped>
        .header {
            background-color: #2c7d8e;
            color: white;
            padding: 15px 0;
            text-align: center;
        }

        .nav {
            display: flex;
            justify-content: center;
            gap: 20px;
            padding: 10px;
            background-color: #2c7d8e;
        }

        .nav a {
            color: white;
            text-decoration: none;
            font-size: 14px;
        }

        .container {
            width: 100%;
            margin: 20px auto;
            padding: 0 20px;
            height:90vh;
            overflow-y: auto;
            justify-content: center;
            margin-left:8rem;
           
        }

        .section {
            margin-bottom: 40px;
            padding: 0 10rem;
        }

        .section-title-bold {
             font-size: 3rem;
            font-weight: bold;
            color: #2c7d8e;
            margin-bottom:4rem;
            margin-top: 2rem;
            padding-left: 10px;
        }
        .section-title {
            font-size: 2rem;
            color: #2c7d8e;
            margin-bottom: 20px;
        
            padding-left: 10px;
        }

        .team-group {
            display: flex;
            flex-wrap: wrap;
            gap: 5rem;
        }

        .team-member {
            flex: 0 0 40rem; 
            max-width: 40rem;
            display: flex;
            align-items: center;
            background: #f9f9f9;
            padding: 15px;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }

        .team-member-info {
            flex: 1;
        }

        .team-member-name {
            font-size: 18px;
            color: #2c7d8e;
            margin-bottom: 5px;
        }

        .team-member-role {
            font-size: 14px;
            color: #666;
            margin-bottom: 5px;
        }

        .team-member-bio {
            font-size: 12px;
            color: #999;
          
        }
        .team-member-bio-text {
            font-size: 12px;
            color: #999;
            padding-bottom: 2rem;
        }

        .team-member-photo {
            width: 8rem;
            height: 8rem;
            background-color: #ddd;
            margin-left: 15px;
            border-radius: 4px;
        }

        .team-member-photo img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
</style>