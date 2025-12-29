<template>
  <div class="debate-interface">
    <!-- 对话显示区域 -->
    <div class="conversation-container" ref="conversationContainer">
      <div
        v-for="(message, index) in conversation"
        :key="index"
        :class="['message', message.role]"
      >
        <div class="message-header">
          <span class="avatar">
            <span v-if="message.role === 'user'">👤</span>
            <span v-else>🤖</span>
          </span>
          <span class="role">
            {{ message.role === 'user' ? '你' : 'AI诤友' }}
          </span>
          <span class="timestamp">
            {{ formatTime(message.timestamp) }}
          </span>
          <el-tag
            v-if="message.role === 'assistant' && message.strategy"
            size="small"
            :type="getStrategyTagType(message.strategy)"
          >
            {{ getStrategyLabel(message.strategy) }}
          </el-tag>
        </div>

        <div class="message-content">
          {{ message.content }}
        </div>

        <div v-if="message.role === 'assistant' && message.emotion" class="message-footer">
          <span class="emotion-indicator">
            情绪强度:
            <el-progress
              :percentage="message.emotion * 100"
              :stroke-width="8"
              :show-text="false"
              :color="getEmotionColor(message.emotion)"
            />
          </span>
        </div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="input-area">
      <el-input
        v-model="inputMessage"
        type="textarea"
        :rows="3"
        placeholder="请输入你的观点...（例如：我认为人工智能应该无限制发展）"
        @keyup.enter.exact="handleKeyPress"
        resize="none"
      />

      <div class="input-actions">
        <el-button
          type="primary"
          @click="sendMessage"
          :loading="isLoading"
          :disabled="!inputMessage.trim()"
        >
          <template #icon>
            <svg class="icon" viewBox="0 0 24 24">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
            </svg>
          </template>
          发送观点
        </el-button>

        <el-button @click="clearConversation">
          清空对话
        </el-button>

        <div class="input-hints">
          <span class="hint">💡 提示：使用清晰、具体的观点可以获得更好的辩论体验</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  conversation: {
    type: Array,
    default: () => []
  },
  emotionScore: {
    type: Number,
    default: 0.5
  }
})

const emit = defineEmits(['send-message'])

const inputMessage = ref('')
const isLoading = ref(false)
const conversationContainer = ref(null)

const strategyLabels = {
  'socratic_questioning': '苏格拉底提问',
  'counter_argument': '反方观点',
  'evidence_challenge': '质疑证据',
  'assumption_explore': '探索假设',
  'perspective_shift': '视角转换',
  'data_support': '数据支持',
  'default': '对话'
}

function getStrategyLabel(strategy) {
  return strategyLabels[strategy] || strategy
}

function getStrategyTagType(strategy) {
  const types = {
    'socratic_questioning': 'primary',
    'counter_argument': 'warning',
    'evidence_challenge': 'danger',
    'assumption_explore': 'info',
    'perspective_shift': 'success',
    'default': 'info'
  }
  return types[strategy] || 'info'
}

function getEmotionColor(score) {
  if (score < 0.3) return '#67C23A'
  if (score < 0.5) return '#909399'
  if (score < 0.7) return '#E6A23C'
  if (score < 0.9) return '#F56C6C'
  return '#F56C6C'
}

function formatTime(timestamp) {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return date.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

async function sendMessage() {
  if (!inputMessage.value.trim()) {
    ElMessage.warning('请输入观点内容')
    return
  }

  isLoading.value = true
  try {
    await emit('send-message', inputMessage.value.trim())
    inputMessage.value = ''
  } finally {
    isLoading.value = false
  }
}

function handleKeyPress(event) {
  if (event.ctrlKey || event.shiftKey) {
    // 允许换行
    return
  }
  if (!event.shiftKey && event.key === 'Enter') {
    event.preventDefault()
    sendMessage()
  }
}

function clearConversation() {
  emit('clear-conversation')
  ElMessage.success('对话已清空')
}

// 自动滚动到底部
watch(() => props.conversation.length, async () => {
  await nextTick()
  if (conversationContainer.value) {
    conversationContainer.value.scrollTop = conversationContainer.value.scrollHeight
  }
})
</script>

<style scoped>
.debate-interface {
  height: 100%;
  display: flex;
  flex-direction: column;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
  background: white;
}

.conversation-container {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.message {
  margin-bottom: 20px;
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message.user {
  margin-left: 20%;
}

.message.assistant {
  margin-right: 20%;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.avatar {
  font-size: 20px;
}

.role {
  font-weight: bold;
  color: #333;
}

.timestamp {
  font-size: 12px;
  color: #999;
  margin-left: auto;
}

.message-content {
  background: white;
  padding: 15px;
  border-radius: 12px;
  line-height: 1.6;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.message.user .message-content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-content {
  background: white;
  border-bottom-left-radius: 4px;
}

.message-footer {
  margin-top: 8px;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.emotion-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
  flex: 1;
}

.input-area {
  border-top: 1px solid #eee;
  padding: 20px;
  background: white;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 15px;
}

.icon {
  width: 16px;
  height: 16px;
  fill: currentColor;
}

.input-hints {
  flex: 1;
  margin-left: 20px;
}

.hint {
  font-size: 12px;
  color: #999;
  display: flex;
  align-items: center;
  gap: 5px;
}
</style>