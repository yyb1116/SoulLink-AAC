import axios from 'axios';
import type { AxiosInstance } from 'axios'; 
import { useSettingsStore } from '@/stores/settings';

/**
 * 接口响应数据类型定义
 */
interface ApiResponse {
  words: string[];
  sentences: string[];
}

export interface HealthAgentResponse {
  text: string;
  quick_replies: string[];
  list_items: string[];
}

/**
 * 后端服务类 (AI_API)
 * 
 * 核心功能：
 * 1. 提供与后端 LLM 服务的交互接口 (/api/complete)
 * 2. 处理流式响应 (SSE) 以实现打字机效果
 * 3. 对 LLM 返回的原始数据进行清洗和过滤 (去重、去前缀)
 * 4. 发送用户反馈，优化模型记忆
 */
class AI_API {
  // 创建axios实例 - 使用vite代理转发到后端
  private AI_API: AxiosInstance = axios.create({
    baseURL: '/api', // 基础路径，配合 vite.config.ts 中的 proxy
    timeout: 25000, // 超时时间设置 (25秒)，LLM 生成可能较慢
    headers: {
      'Content-Type': 'application/json',
    },
  });

  /**
   * 过滤返回数据中的序号前缀（如"1. "）
   * LLM 有时会输出带有编号的列表，前端展示时需要去除
   * @param items 原始字符串数组
   * @returns 过滤后的字符串数组
   */
  private filterNumberPrefix(items: string[]): string[] {
    if (!items || items.length === 0) return [];
    // 优化：使用更高效的正则表达式，匹配行首的数字加点
    const prefixRegex = /^\d+\.\s*/;
    return items.map(item => item ? item.replace(prefixRegex, '') : '');
  }

  /**
   * 过滤输入文本，只保留中文字符和中文标点符号
   * 用于后续的去重逻辑，确保比对的准确性
   * @param inputText 原始输入文本
   * @returns 过滤后的文本（只保留中文字符和中文标点符号）
   */
  private filterInputText(inputText: string): string {
    if (!inputText) return '';
    
    // 优化：预编译正则表达式，提高性能
    // \u4e00-\u9fff: 中日韩统一表意文字
    // \u3400-\u4dbf: 中日韩统一表意文字扩展A
    // \uf900-\ufaff: 中日韩兼容表意文字
    // \u3000-\u303f: 中日韩符号和标点
    // \uff00-\uffef: 全角ASCII、全角标点符号、半角片假名、全角片假名、半角韩文字母
    const chineseRegex = /[\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff\u3000-\u303f\uff00-\uffef]/g;
    const chineseChars = inputText.match(chineseRegex);
    
    return chineseChars ? chineseChars.join('') : '';
  }

  /**
   * 过滤掉句子中与输入文本重复的部分 (前缀匹配原则)
   * 
   * 场景：
   * 用户输入: "我想要"
   * 模型返回: "我想要喝水"
   * 期望展示: "喝水" (自动补全部分)
   * 
   * @param sentence 原始句子
   * @param inputText 输入文本
   * @returns 过滤后的句子
   */
  private filterInputPrefix(sentence: string, inputText: string): string {
    if (!inputText || !sentence) return sentence || '';
    
    // 去除首尾空格（优化：提前返回空值）
    const cleanInput = inputText.trim();
    const cleanSentence = sentence.trim();
    
    if (!cleanInput || !cleanSentence) return cleanSentence;
    
    // 如果输入文本完全包含了句子内容，返回空字符串（没有新内容）
    if (cleanInput.includes(cleanSentence)) {
      if (import.meta.env.DEV) {
        console.log(`过滤句子: "${cleanSentence}" 被输入文本完全包含`);
      }
      return '';
    }
    
    // 如果句子以输入文本开头，则去掉输入文本部分（优化：优先检查最常见的情况）
    if (cleanSentence.startsWith(cleanInput)) {
      const filtered = cleanSentence.substring(cleanInput.length).trim();
      if (import.meta.env.DEV) {
        console.log(`过滤句子: "${cleanSentence}" -> "${filtered}"`);
      }
      return filtered;
    }
    
    // 查找公共前缀并过滤（优化：只在必要时执行）
    // 处理如输入 "我想要c"，模型返回 "我想要吃" 的情况
    let commonPrefixLength = 0;
    const minLength = Math.min(cleanInput.length, cleanSentence.length);
    
    // 优化：提前退出循环
    for (let i = 0; i < minLength && i < 10; i++) {
      if (cleanInput[i] === cleanSentence[i]) {
        commonPrefixLength = i + 1;
      } else {
        break;
      }
    }
    
    // 如果有显著的公共前缀（超过5个字符），则去掉公共前缀
    if (commonPrefixLength > 5) {
      const filtered = cleanSentence.substring(commonPrefixLength).trim();
      if (import.meta.env.DEV) {
        console.log(`过滤公共前缀: "${cleanSentence}" -> "${filtered}"`);
      }
      return filtered;
    }
    
    return cleanSentence;
  }

  /**
   * 获取辅助词和联想句子（非流式接口）
   * 
   * 优势：
   * 1. 响应更快，无需处理流式数据
   * 2. 简化前端逻辑
   * 
   * @param text 输入文本
   * @param signal 可选的AbortSignal用于取消请求
   * @returns Promise<ApiResponse> 过滤后的响应数据
   */
  async getWordsNonStream(
    text: string, 
    signal?: AbortSignal
  ): Promise<ApiResponse> {
    const settingsStore = useSettingsStore();
    const inputPreference = settingsStore.inputPreference;
    
    const requestBody: any = inputPreference && inputPreference.trim() 
      ? { text, inputPreference } 
      : { text };

    try {
      const response = await this.AI_API.post('/complete', requestBody, { signal });
      
      if (!response.data) {
        throw new Error('响应数据为空');
      }
      
      const rawData: ApiResponse = response.data;
      
      // 过滤返回数据中的序号前缀
      const filteredWords = this.filterNumberPrefix(rawData.words || []);
      const filteredSentences = this.filterNumberPrefix(rawData.sentences || []);
      
      // 过滤输入文本前缀
      const filteredInputText = this.filterInputText(text);
      const processedSentences = filteredSentences
        .map(sentence => this.filterInputPrefix(sentence, filteredInputText || text))
        .filter(sentence => sentence && sentence.trim().length > 0);
      
      // 去重处理，排除与输入内容相同的词
      const uniqueWords = filteredWords
        .filter(word => word && word.trim() && word !== text && word.trim() !== text.trim());
      
      return {
        words: uniqueWords,
        sentences: processedSentences
      };
      
    } catch (error) {
      if (signal?.aborted) {
        throw new Error('请求已取消');
      }
      throw error;
    }
  }



  async sendFeedback(sentence: string): Promise<void> {
    if (!sentence) return;
    
    try {
      await this.AI_API.post('/feedback', { sentence });
      if (import.meta.env.DEV) {
        console.log('[Feedback] 反馈成功:', sentence);
      }
    } catch (error) {
      console.error('[Feedback] 反馈失败:', error);
    }
  }

  async searchDictionary(query: string, page = 1, size = 20): Promise<string[]> {
    const q = query?.trim();
    if (!q) return [];

    try {
      const response = await this.AI_API.get('/dictionary', {
        params: { q, page, size },
      });
      const data = response.data;
      if (!data || !Array.isArray(data.items)) {
        return [];
      }
      return data.items.filter((item: unknown) => typeof item === 'string') as string[];
    } catch (error) {
      console.error('[Dictionary] 搜索失败:', error);
      throw error;
    }
  }

  async chatWithHealthAgentStream(
    message: string,
    history?: Array<{ role: 'user' | 'assistant', content: string }>,
    signal?: AbortSignal,
    onProgress?: (data: { delta?: string, text?: string }) => void
  ): Promise<string> {
    const requestBody: any = { message };
    if (history && history.length > 0) {
      requestBody.history = history.map(m => ({ role: m.role, content: m.content }));
    }

    try {
      const response = await fetch('/api/health-chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody),
        signal,
      });

      if (!response.ok) {
        const retryAfterHeader = response.headers.get('Retry-After');
        const retryAfter = retryAfterHeader ? Number(retryAfterHeader) : undefined;
        let detail = '';
        try {
          const text = await response.text();
          detail = text;
        } catch {
          detail = '';
        }
        const err = new Error(detail ? `HTTP ${response.status}: ${detail}` : `HTTP error! status: ${response.status}`);
        (err as any).status = response.status;
        if (typeof retryAfter === 'number' && Number.isFinite(retryAfter)) {
          (err as any).retryAfter = retryAfter;
        }
        throw err;
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      if (!reader) {
        throw new Error('无法读取响应流');
      }

      let buffer = '';
      let fullText = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          const trimmed = line.trim();
          if (!trimmed.startsWith('data:')) continue;

          try {
            const dataStr = trimmed.replace(/^data:\s*/, '');
            const data = JSON.parse(dataStr);

            if (data.type === 'delta' && typeof data.delta === 'string') {
              fullText += data.delta;
              if (onProgress) {
                onProgress({ delta: data.delta, text: fullText });
              }
            }

            if (data.type === 'done') {
              if (typeof data.text === 'string') {
                fullText = data.text;
              }
              if (onProgress) {
                onProgress({ text: fullText });
              }
            }

            if (data.type === 'error') {
              throw new Error(data.error || '未知错误');
            }
          } catch (e) {
            if (import.meta.env.DEV) {
              console.error('解析SSE数据失败:', e, line);
            }
          }
        }
      }

      return fullText;
    } catch (error) {
      if (signal?.aborted) {
        throw new Error('请求已取消');
      }
      throw error;
    }
  }

  /**
   * 与健康助手对话 (非流式 - AAC 格式)
   * 返回结构化数据: text, quick_replies, list_items
   */
  async chatWithHealthAgent(
    message: string,
    history?: Array<{ role: 'user' | 'assistant', content: string }>,
    signal?: AbortSignal
  ): Promise<HealthAgentResponse> {
    const requestBody: any = { message };
    if (history && history.length > 0) {
      requestBody.history = history.map(m => ({ role: m.role, content: m.content }));
    }

    try {
      const response = await this.AI_API.post('/health-chat', requestBody, { signal });
      return response.data;
    } catch (error) {
      console.error('[HealthAgent] 请求失败:', error);
      throw error;
    }
  }

  /**
   * 更新用户画像 (Memory MCP)
   * 将设置面板中的数据同步到后端
   */
  async updateUserProfile(profile: {
    age?: number;
    condition?: string;
    hobbies?: string;
    other_info?: string;
    scene?: string;
  }): Promise<void> {
    try {
      await this.AI_API.post('/user/profile', profile);
      if (import.meta.env.DEV) {
        console.log('[UserProfile] 画像更新成功:', profile);
      }
    } catch (error) {
      console.error('[UserProfile] 画像更新失败:', error);
      // 不抛出错误，以免中断用户保存流程，仅记录日志
    }
  }
}

export const AI_APIService = new AI_API();
