<template>
  <div class="home-container">
    <div class="layout">
      <!-- 左侧：辩论界面 -->
      <div class="left-panel">
        <DebateInterface
          :conversation="conversation"
          :emotion-score="currentEmotion"
          @send-message="handleSendMessage"
        />
      </div>

      <!-- 右侧：分析面板 -->
      <div class="right-panel">
        <div class="analysis-card">
          <h3>🎯 当前策略</h3>
          <el-tag :type="getStrategyTagType(currentStrategy)" size="large">
            {{ strategyLabels[currentStrategy] || currentStrategy }}
          </el-tag>
          <p class="strategy-desc">
            {{ strategyDescriptions[currentStrategy] }}
          </p>
        </div>

        <div class="analysis-card">
          <h3>😊 情感分析</h3>
          <EmotionVisualizer :score="currentEmotion" />
          <p class="emotion-label">
            当前情绪: <strong>{{ emotionLabel }}</strong>
          </p>
        </div>

        <div class="analysis-card">
          <h3>📊 对话统计</h3>
          <div class="stats">
            <div class="stat-item">
              <span class="stat-label">对话轮次</span>
              <span class="stat-value">{{ conversation.length / 2 }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">策略变化</span>
              <span class="stat-value">{{ strategyCount }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">情绪波动</span>
              <span class="stat-value">{{ emotionFluctuation.toFixed(2) }}</span>
            </div>
          </div>
        </div>

        <div class="analysis-card">
          <h3>⚙️ 系统设置</h3>
          <div class="settings">
            <el-select v-model="selectedTopic" placeholder="选择辩论话题" @change="handleTopicChange">
              <el-option
                v-for="topic in availableTopics"
                :key="topic"
                :label="topic"
                :value="topic"
              />
            </el-select>

            <el-slider
              v-model="challengeLevel"
              :min="1"
              :max="10"
              :marks="challengeMarks"
              show-stops
            >
              <template #default>
                <div class="slider-label">
                  挑战强度: {{ challengeLabels[challengeLevel - 1] }}
                </div>
              </template>
            </el-slider>

            <el-button type="primary" @click="startNewDebate" style="width: 100%;">
              开始新辩论
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import DebateInterface from '../components/DebateInterface.vue'
import EmotionVisualizer from '../components/EmotionVisualizer.vue'
import axios from 'axios'

const conversation = ref([])
const currentStrategy = ref('default')
const currentEmotion = ref(0.5)
const availableTopics = ref([])
const selectedTopic = ref('')
const challengeLevel = ref(5)
const emotionHistory = ref([])

const strategyLabels = {
  'socratic_questioning': '苏格拉底式提问',
  'counter_argument': '提出反方观点',
  'evidence_challenge': '质疑证据',
  'assumption_explore': '探索假设',
  'perspective_shift': '视角转换',
  'data_support': '数据支持',
  'default': '默认对话'
}

const strategyDescriptions = {
  'socratic_questioning': '通过提问引导深入思考',
  'counter_argument': '提出有建设性的反对观点',
  'evidence_challenge': '温和地质疑论据可靠性',
  'assumption_explore': '探索观点背后的假设',
  'perspective_shift': '引导从不同角度思考',
  'data_support': '提供相关数据支持讨论',
  'default': '保持友好的建设性对话'
}

const challengeMarks = {
  1: '温和',
  5: '适中',
  10: '强烈'
}

const challengeLabels = [
  '非常温和', '温和', '较温和', '稍温和', '适中',
  '稍强烈', '较强烈', '强烈', '很强烈', '非常强烈'
]

const emotionLabel = computed(() => {
  const score = currentEmotion.value
  if (score < 0.3) return '平静'
  if (score < 0.5) return '中立'
  if (score < 0.7) return '温和'
  if (score < 0.9) return '热烈'
  return '激烈'
})

const strategyCount = computed(() => {
  const strategies = conversation.value
    .filter(msg => msg.role === 'assistant' && msg.strategy)
    .map(msg => msg.strategy)
  return new Set(strategies).size
})

const emotionFluctuation = computed(() => {
  if (emotionHistory.value.length < 2) return 0
  let total = 0
  for (let i = 1; i < emotionHistory.value.length; i++) {
    total += Math.abs(emotionHistory.value[i] - emotionHistory.value[i-1])
  }
  return total / (emotionHistory.value.length - 1)
})

function getStrategyTagType(strategy) {
  const types = {
    'socratic_questioning': 'primary',
    'counter_argument': 'warning',
    'evidence_challenge': 'danger',
    'assumption_explore': 'info',
    'perspective_shift': 'success',
    'data_support': '',
    'default': 'info'
  }
  return types[strategy] || 'info'
}

async function handleSendMessage(message) {
  try {
    // 添加用户消息
    const userMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    }
    conversation.value.push(userMessage)

    // 调用API
    const response = await axios.post('/api/debate', {
      user_id: 'user_' + Date.now(),
      user_message: message,
      topic: selectedTopic.value || undefined,
      history: conversation.value.slice(-10)
    })

    // 添加AI回复
    const aiMessage = {
      role: 'assistant',
      content: response.data.ai_response,
      strategy: response.data.strategy_used,
      emotion: response.data.emotion_level,
      timestamp: new Date().toISOString()
    }
    conversation.value.push(aiMessage)

    // 更新状态
    currentStrategy.value = response.data.strategy_used
    currentEmotion.value = response.data.emotion_level
    emotionHistory.value.push(response.data.emotion_level)

  } catch (error) {
    console.error('Error:', error)
    ElMessage.error('发送消息失败，请检查网络连接')
  }
}

async function loadTopics() {
  try {
    const response = await axios.get('/api/topics')
    availableTopics.value = response.data.topics
    if (availableTopics.value.length > 0) {
      selectedTopic.value = availableTopics.value[0]
    }
  } catch (error) {
    console.error('Failed to load topics:', error)
  }
}

function handleTopicChange(topic) {
  ElMessage.success(`话题已切换至: ${topic}`)
}

function startNewDebate() {
  conversation.value = []
  currentStrategy.value = 'default'
  currentEmotion.value = 0.5
  emotionHistory.value = []
  ElMessage.success('新的辩论已开始')
}

onMounted(() => {
  loadTopics()
})
</script>

<style scoped>
.home-container {
  height: calc(100vh - 120px);
}

.layout {
  display: flex;
  gap: 20px;
  height: 100%;
}

.left-panel {
  flex: 3;
  min-width: 0;
}

.right-panel {
  flex: 1;
  min-width: 300px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.analysis-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}

.analysis-card h3 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.strategy-desc {
  margin-top: 10px;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.emotion-label {
  margin-top: 15px;
  text-align: center;
  color: #666;
}

.stats {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #eee;
}

.stat-item:last-child {
  border-bottom: none;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.stat-value {
  font-weight: bold;
  font-size: 18px;
  color: #667eea;
}

.settings {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.slider-label {
  margin-bottom: 10px;
  color: #666;
  font-size: 14px;
}
</style>