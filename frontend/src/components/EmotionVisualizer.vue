<template>
  <div class="emotion-visualizer">
    <div class="emotion-meter">
      <div class="meter-bar">
        <div
          class="meter-fill"
          :style="{ width: percentage + '%', background: color }"
        ></div>
      </div>
      <div class="meter-labels">
        <span class="label">平静</span>
        <span class="label">中立</span>
        <span class="label">温和</span>
        <span class="label">热烈</span>
        <span class="label">激烈</span>
      </div>
    </div>

    <div class="emotion-details">
      <div class="detail-item">
        <span class="label">当前分数:</span>
        <span class="value">{{ score.toFixed(2) }}</span>
      </div>
      <div class="detail-item">
        <span class="label">强度级别:</span>
        <span class="value" :style="{ color: color }">{{ intensityLabel }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  score: {
    type: Number,
    default: 0.5,
    validator: value => value >= 0 && value <= 1
  }
})

const percentage = computed(() => props.score * 100)

const intensityLabel = computed(() => {
  if (props.score < 0.2) return '非常平静'
  if (props.score < 0.4) return '平静'
  if (props.score < 0.6) return '适中'
  if (props.score < 0.8) return '热烈'
  return '非常激烈'
})

const color = computed(() => {
  if (props.score < 0.2) return '#67C23A'
  if (props.score < 0.4) return '#91CC75'
  if (props.score < 0.6) return '#E6A23C'
  if (props.score < 0.8) return '#F56C6C'
  return '#C45656'
})
</script>

<style scoped>
.emotion-visualizer {
  padding: 10px 0;
}

.emotion-meter {
  margin-bottom: 15px;
}

.meter-bar {
  height: 20px;
  background: linear-gradient(to right, #67C23A, #E6A23C, #F56C6C);
  border-radius: 10px;
  overflow: hidden;
  position: relative;
}

.meter-fill {
  height: 100%;
  border-radius: 10px;
  transition: width 0.5s ease;
}

.meter-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
}

.meter-labels .label {
  font-size: 12px;
  color: #666;
}

.emotion-details {
  display: flex;
  justify-content: space-around;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eee;
}

.detail-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.detail-item .label {
  font-size: 12px;
  color: #999;
  margin-bottom: 5px;
}

.detail-item .value {
  font-size: 18px;
  font-weight: bold;
}
</style>