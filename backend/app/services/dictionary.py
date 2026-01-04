import os
import pypinyin
from typing import List, Dict, Any
from app.core.config import settings

class DictionaryService:
    """
    本地词典服务 (Dictionary Service) - 单例模式
    
    功能:
    1. 提供纯本地的词汇搜索能力 (Zero-Latency, Zero-Cost)
    2. 支持汉字前缀、全拼前缀、首字母缩写 (简拼) 搜索
    3. 作为大模型补全的补充，确保基础高频词的极速响应
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DictionaryService, cls).__new__(cls)
            cls._instance.dictionary = []
            cls._instance._load_dictionary()
        return cls._instance

    def _load_dictionary(self):
        """
        加载本地词库。
        优先从配置的文件路径加载，如果不存在则使用内置的高频词库。
        构建索引以支持快速检索。
        """
        raw_words = self._load_external_words() or [
            # 1. 核心高频词 (最常用)
            "我", "你", "他", "她", "它", "我们", "你们", "他们",
            "是", "不是", "有", "没有", "要", "不要", "想", "不想",
            "好", "不好", "对", "不对", "行", "不行", "能", "不能",
            "在", "不在", "来", "去", "做", "看", "听", "说",
            "什么", "哪里", "什么时候", "怎么", "为什么", "谁",
            "你好", "谢谢", "再见", "对不起", "没关系", "麻烦你了",
            
            # 2. 医疗/身体/护理 (AAC 重点)
            "疼", "痛", "痒", "麻", "晕", "冷", "热", "饿", "渴", "困", "累",
            "头晕", "头痛", "肚子疼", "胃疼", "胸口疼", "牙疼", "腿疼",
            "不舒服", "难受", "想吐", "恶心", "发烧", "咳嗽", "感冒",
            "拉肚子", "便秘", "喘不上气", "呼吸困难", "心慌",
            "医生", "护士", "大夫", "护工", "阿姨",
            "吃药", "打针", "输液", "挂号", "检查", "量血压", "测体温",
            "抽血", "拍片", "做手术", "换药", "吸氧", "雾化",
            "药", "止痛药", "感冒药", "消炎药", "降压药", "救心丸",
            "轮椅", "拐杖", "助行器", "眼镜", "助听器", "假牙",
            "救命", "帮帮我", "快点", "慢点", "轻点", "重点",
            "上厕所", "小便", "大便", "洗澡", "擦身", "洗头", "洗脸", "刷牙",
            
            # 3. 饮食/生活
            "吃饭", "喝水", "喝茶", "喝粥", "喝汤", "吃水果", "吃零食",
            "米饭", "面条", "馒头", "包子", "饺子", "馄饨",
            "青菜", "白菜", "萝卜", "土豆", "西红柿", "黄瓜",
            "肉", "猪肉", "牛肉", "羊肉", "鸡肉", "鱼", "虾", "鸡蛋",
            "苹果", "香蕉", "橘子", "西瓜", "葡萄", "梨", "桃子",
            "牛奶", "豆浆", "酸奶", "果汁", "可乐", "热水", "温水",
            "筷子", "勺子", "碗", "盘子", "杯子", "吸管", "纸巾",
            
            # 4. 情感/态度
            "开心", "高兴", "快乐", "兴奋", "激动",
            "难过", "伤心", "郁闷", "失落", "想哭",
            "生气", "愤怒", "讨厌", "烦", "无聊",
            "害怕", "担心", "紧张", "焦虑", "恐惧",
            "喜欢", "爱", "想念", "感谢", "感动",
            "累了", "困了", "无所谓", "随便", "都可以",
            
            # 5. 家庭/人物
            "爸爸", "妈妈", "爷爷", "奶奶", "外公", "外婆",
            "老公", "老婆", "儿子", "女儿", "孙子", "孙女",
            "哥哥", "姐姐", "弟弟", "妹妹", "叔叔", "阿姨",
            "朋友", "邻居", "老师", "同学", "同事",
            
            # 6. 时间/地点
            "今天", "明天", "昨天", "现在", "刚才", "等一下", "马上",
            "早上", "中午", "下午", "晚上", "白天", "夜里",
            "家", "医院", "公园", "超市", "学校", "公司",
            "房间", "客厅", "厨房", "厕所", "阳台",
            "外面", "里面", "楼上", "楼下", "门口",
            
            # 7. 动作/行为
            "睡觉", "起床", "穿衣服", "脱衣服", "穿鞋",
            "坐", "站", "走", "跑", "躺", "翻身",
            "开灯", "关灯", "开门", "关门", "开窗", "关窗",
            "看电视", "听音乐", "看书", "玩手机", "打电话",
            "出门", "回家", "坐车", "下车", "散步", "晒太阳"
        ]
        
        # 去重
        seen = set()
        unique_words = []
        for w in raw_words:
            if w not in seen:
                seen.add(w)
                unique_words.append(w)

        # 构建索引
        for word in unique_words:
            # 自动生成拼音
            # pypinyin.lazy_pinyin 返回 ['ni', 'hao']
            pys = pypinyin.lazy_pinyin(word)
            full_pinyin = "".join(pys)  # nihao
            first_letters = "".join([p[0] for p in pys])  # nh
            
            entry = {
                "word": word,
                "full_pinyin": full_pinyin,
                "first_letters": first_letters,
                "len": len(word)
            }
            self.dictionary.append(entry)

    def _load_external_words(self) -> List[str]:
        """尝试加载外部自定义词典文件"""
        path = settings.DICTIONARY_PATH
        if not path:
            return []
        path = os.path.abspath(path)
        if not os.path.exists(path) or not os.path.isfile(path):
            return []

        ext = os.path.splitext(path)[1].lower()
        if ext in {".txt", ".dict", ".lex"}:
            with open(path, "r", encoding="utf-8") as f:
                return [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

        if ext == ".json":
            import json
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return [str(x).strip() for x in data if str(x).strip()]
            if isinstance(data, dict) and "words" in data and isinstance(data["words"], list):
                return [str(x).strip() for x in data["words"] if str(x).strip()]
        return []
        
    def search(self, query: str, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
        """
        根据 query (可能是汉字、全拼、简拼) 搜索候选词，支持分页
        
        Args:
            query: 搜索关键词
            page: 页码 (从1开始)
            page_size: 每页数量
            
        Returns:
            Dict 包含 items (列表) 和分页元数据
        """
        if not query:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}
            
        query = query.lower().strip()
        results = []
        
        # 1. 精确/模糊匹配逻辑
        for item in self.dictionary:
            # 匹配逻辑：
            # A. 汉字前缀匹配 (输入"医" -> "医生")
            if item["word"].startswith(query):
                results.append(item)
                continue
                
            # B. 全拼前缀匹配 (输入"yish" -> "yisheng" -> "医生")
            if item["full_pinyin"].startswith(query):
                results.append(item)
                continue
                
            # C. 简拼前缀匹配 (输入"ys" -> "医生")
            if item["first_letters"].startswith(query):
                results.append(item)
                continue
        
        # 2. 排序优化 
        # 策略：
        # 1. 完全匹配的排最前 (如输入 "ys"，"医生" 的简拼就是 "ys"，比 "颜色" 更匹配)
        # 2. 长度短的排前面 (常用词通常较短)
        def sort_key(item):
            # 优先级 0: 完全匹配简拼或全拼
            is_exact_match = (item["first_letters"] == query) or (item["full_pinyin"] == query)
            # 优先级 1: 长度
            length = item["len"]
            return (not is_exact_match, length) # False (0) 排在 True (1) 前面

        results.sort(key=sort_key)
        
        # 3. 分页处理
        total = len(results)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        paginated_items = [item["word"] for item in results[start_idx:end_idx]]
        
        return {
            "items": paginated_items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": end_idx < total
        }

dictionary_service = DictionaryService()
