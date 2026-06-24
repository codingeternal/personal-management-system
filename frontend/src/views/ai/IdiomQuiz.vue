<template>
  <div class="quiz-view">
    <!-- 顶部导航 -->
    <div class="quiz-header">
      <button class="back-btn" @click="$router.push('/idiom')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="19" y1="12" x2="5" y2="12"/>
          <polyline points="12,19 5,12 12,5"/>
        </svg>
        返回
      </button>
      <h2>每日成语练习</h2>
      <div class="quiz-date">{{ today }}</div>
    </div>

    <!-- 题目区域 -->
    <div class="quiz-content" v-if="!finished">
      <div class="progress-bar">
        <div class="progress-fill" :style="{ width: (currentIndex / questions.length * 100) + '%' }"></div>
      </div>
      <div class="progress-text">第 {{ currentIndex + 1 }} / {{ questions.length }} 题</div>

      <div class="question-card" v-if="currentQuestion">
        <div class="question-prompt">请选择与以下释义对应的成语：</div>
        <div class="question-definition">{{ currentQuestion.definition }}</div>

        <div class="options">
          <div
            v-for="(opt, idx) in currentQuestion.options"
            :key="idx"
            :class="['option', { selected: selectedAnswer === opt }]"
            @click="selectAnswer(opt)"
          >
            <span class="option-letter">{{ ['A', 'B', 'C', 'D'][idx] }}</span>
            <span class="option-text">{{ opt }}</span>
          </div>
        </div>

        <button class="next-btn" @click="nextQuestion" :disabled="!selectedAnswer">
          {{ currentIndex === questions.length - 1 ? '提交答案' : '下一题' }}
        </button>
      </div>
    </div>

    <!-- 结果区域 -->
    <div class="result-content" v-else>
      <div class="score-card">
        <div class="score-circle">
          <svg viewBox="0 0 100 100">
            <circle cx="50" cy="50" r="45" fill="none" stroke="rgba(244,114,192,0.2)" stroke-width="8"/>
            <circle cx="50" cy="50" r="45" fill="none" stroke="url(#scoreGrad)" stroke-width="8"
              :stroke-dasharray="circumference"
              :stroke-dashoffset="circumference - (score / 100 * circumference)"
              stroke-linecap="round"
              transform="rotate(-90 50 50)"/>
            <defs>
              <linearGradient id="scoreGrad" x1="0" y1="0" x2="100" y2="100">
                <stop offset="0%" stop-color="#f472b6"/>
                <stop offset="100%" stop-color="#7c3aed"/>
              </linearGradient>
            </defs>
          </svg>
          <div class="score-text">{{ score }}</div>
        </div>
        <div class="score-label">分</div>
        <div :class="['score-result', score >= 60 ? 'passed' : 'failed']">
          {{ score >= 60 ? '🎉 恭喜及格！' : '💪 继续加油！' }}
        </div>
      </div>

      <div class="result-details">
        <h3>答案解析</h3>
        <div
          v-for="r in results"
          :key="r.num"
          :class="['result-item', r.is_correct ? 'correct' : 'wrong']"
        >
          <div class="result-header">
            <span>第{{ r.num }}题</span>
            <span>{{ r.is_correct ? '✅ 正确' : '❌ 错误' }}</span>
          </div>
          <div class="result-body">
            <div class="result-idiom">成语：{{ r.idiom }}</div>
            <div>正确答案：{{ r.correct_answer }}</div>
            <div>你的回答：{{ r.user_answer }}</div>
          </div>
        </div>
      </div>

      <button class="back-btn result-back" @click="$router.push('/idiom')">
        返回答题
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../../api/axios'

const router = useRouter()
const today = new Date().toLocaleDateString('zh-CN')
const questions = ref([])
const currentIndex = ref(0)
const selectedAnswer = ref('')
const userAnswers = ref({})
const finished = ref(false)
const score = ref(0)
const results = ref([])
const circumference = 2 * Math.PI * 45

const currentQuestion = computed(() => questions.value[currentIndex.value] || null)

const selectAnswer = (opt) => {
  selectedAnswer.value = opt
  userAnswers.value[currentIndex.value] = opt
}

const nextQuestion = async () => {
  if (!selectedAnswer.value) return

  if (currentIndex.value < questions.value.length - 1) {
    currentIndex.value++
    selectedAnswer.value = userAnswers.value[currentIndex.value] || ''
  } else {
    // 提交答案
    await submitQuiz()
  }
}

const submitQuiz = async () => {
  try {
    const answers = {}
    for (const [qIdx, ans] of Object.entries(userAnswers.value)) {
      const q = questions.value[parseInt(qIdx)]
      const optIdx = q.options.indexOf(ans)
      if (optIdx >= 0) {
        answers[String(parseInt(qIdx) + 1)] = ['A', 'B', 'C', 'D'][optIdx]
      }
    }

    const response = await api.post('/api/idiom/quiz/submit', { answers })
    const data = response.data

    score.value = data.score
    results.value = data.results
    finished.value = true
  } catch (error) {
    ElMessage.error('提交失败，请稍后重试')
  }
}

const loadQuiz = async () => {
  try {
    const response = await api.get('/api/idiom/quiz/daily')
    questions.value = response.data.questions || []
  } catch (error) {
    ElMessage.error('获取练习题失败')
  }
}

onMounted(loadQuiz)
</script>

<style scoped>
.quiz-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  overflow: hidden;
}

.quiz-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: rgba(10, 14, 26, 0.8);
  border-bottom: 1px solid rgba(244, 114, 192, 0.2);
}

.quiz-header h2 {
  flex: 1;
  text-align: center;
  font-size: 18px;
  font-weight: 600;
  color: #e2e8f0;
  font-family: 'Orbitron', monospace;
  letter-spacing: 2px;
  margin: 0;
}

.quiz-date {
  font-size: 12px;
  color: #f472b6;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: rgba(244, 114, 192, 0.1);
  border: 1px solid rgba(244, 114, 192, 0.3);
  border-radius: 8px;
  color: #f472b6;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.back-btn:hover {
  background: rgba(244, 114, 192, 0.2);
}

.back-btn svg {
  width: 16px;
  height: 16px;
}

.progress-bar {
  height: 4px;
  background: rgba(244, 114, 192, 0.2);
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #f472b6, #7c3aed);
  transition: width 0.3s;
}

.progress-text {
  text-align: center;
  padding: 8px;
  font-size: 12px;
  color: #8b9dc3;
  background: rgba(10, 14, 26, 0.5);
}

.quiz-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
}

.question-card {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  padding: 24px;
}

.question-word {
  font-size: 14px;
  color: #8b9dc3;
  margin-bottom: 8px;
}

.question-prompt {
  font-size: 14px;
  color: #f472b6;
  margin-bottom: 12px;
}

.question-definition {
  font-size: 18px;
  color: #e2e8f0;
  font-weight: 600;
  margin-bottom: 24px;
  line-height: 1.6;
  padding: 16px;
  background: rgba(244, 114, 192, 0.08);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 10px;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  background: rgba(244, 114, 192, 0.05);
  border: 2px solid rgba(244, 114, 192, 0.2);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.option:hover {
  border-color: rgba(244, 114, 192, 0.5);
  background: rgba(244, 114, 192, 0.1);
}

.option.selected {
  border-color: #f472b6;
  background: rgba(244, 114, 192, 0.2);
}

.option-letter {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: rgba(244, 114, 192, 0.2);
  color: #f472b6;
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
}

.option.selected .option-letter {
  background: #f472b6;
  color: #fff;
}

.option-text {
  font-size: 16px;
  color: #e2e8f0;
}

.next-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #f472b6, #7c3aed);
  border: none;
  border-radius: 10px;
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.next-btn:hover:not(:disabled) {
  transform: scale(1.02);
  box-shadow: 0 0 20px rgba(244, 114, 192, 0.4);
}

.next-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

/* Result */
.result-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.score-card {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  padding: 32px;
  text-align: center;
  margin-bottom: 20px;
}

.score-circle {
  position: relative;
  width: 120px;
  height: 120px;
  margin: 0 auto 12px;
}

.score-circle svg {
  width: 100%;
  height: 100%;
}

.score-circle circle:nth-child(2) {
  transition: stroke-dashoffset 1s ease;
}

.score-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 36px;
  font-weight: 700;
  font-family: 'Orbitron', monospace;
  background: linear-gradient(135deg, #f472b6, #7c3aed);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.score-label {
  font-size: 18px;
  color: #8b9dc3;
  margin-bottom: 8px;
}

.score-result {
  font-size: 18px;
  font-weight: 600;
}

.score-result.passed { color: #67c23a; }
.score-result.failed { color: #f472b6; }

.result-details {
  background: rgba(15, 23, 42, 0.8);
  border: 1px solid rgba(244, 114, 192, 0.2);
  border-radius: 12px;
  padding: 20px;
}

.result-details h3 {
  font-size: 16px;
  color: #e2e8f0;
  margin-bottom: 16px;
}

.result-item {
  padding: 12px;
  border-radius: 8px;
  margin-bottom: 10px;
  border-left: 3px solid;
}

.result-item.correct {
  background: rgba(103, 194, 58, 0.1);
  border-color: #67c23a;
}

.result-item.wrong {
  background: rgba(245, 108, 108, 0.1);
  border-color: #f56c6c;
}

.result-header {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  margin-bottom: 6px;
}

.result-item.correct .result-header { color: #67c23a; }
.result-item.wrong .result-header { color: #f56c6c; }

.result-body {
  font-size: 13px;
  color: #8b9dc3;
  line-height: 1.6;
}

.result-idiom {
  font-size: 16px;
  font-weight: 600;
  color: #f472b6;
  margin-bottom: 8px;
}

.result-back {
  width: 100%;
  margin-top: 20px;
  justify-content: center;
}

/* Mobile */
@media (max-width: 768px) {
  .quiz-view {
    height: calc(100vh - 90px);
    border-radius: 8px;
  }

  .quiz-header {
    padding: 10px 12px;
  }

  .quiz-header h2 {
    font-size: 14px;
  }

  .quiz-content {
    padding: 12px;
  }

  .question-card {
    padding: 16px;
  }

  .question-definition {
    font-size: 16px;
  }

  .option {
    padding: 10px 12px;
  }

  .option-text {
    font-size: 14px;
  }

  .result-content {
    padding: 12px;
  }

  .score-circle {
    width: 100px;
    height: 100px;
  }

  .score-text {
    font-size: 28px;
  }
}
</style>