<template>
  <div class="min-h-screen bg-gray-50">
    <header class="bg-white shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
        <h1 class="text-2xl font-bold text-gray-900">系統狀態</h1>
        <div class="flex gap-4 text-sm">
          <router-link to="/ai" class="text-gray-600 hover:text-gray-900">AI 評審團</router-link>
          <router-link to="/" class="text-gray-600 hover:text-gray-900">← 回儀表板</router-link>
        </div>
      </div>
    </header>
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-4">
      <p class="text-sm text-gray-500">每個功能是獨立程式：一個停止或出錯，其他照常運作。每 30 秒自動更新。
        <span v-if="loadedAt">（{{ loadedAt }}）</span></p>
      <div v-if="error" class="text-red-600 text-sm">{{ error }}</div>
      <section v-for="w in workers" :key="w.worker" class="bg-white rounded-lg shadow p-4">
        <div class="flex flex-wrap items-center gap-3 mb-2">
          <span class="w-3 h-3 rounded-full" :class="dot(w.health)"></span>
          <span class="font-semibold">{{ w.label }}</span>
          <span class="text-sm" :class="text(w.health)">{{ HEALTH[w.health] }}</span>
          <span class="text-xs text-gray-400" v-if="w.heartbeat">最後心跳 {{ fmt(w.heartbeat) }}<span v-if="w.host">・{{ w.host }}</span></span>
          <code class="text-xs text-gray-400 ml-auto">python -m workers.{{ w.worker }}</code>
        </div>
        <table v-if="w.jobs.length" class="w-full text-sm">
          <thead class="text-gray-500"><tr><th class="text-left">工作</th><th>狀態</th><th>上次成功</th><th>下次執行</th><th class="text-left">結果 / 錯誤</th></tr></thead>
          <tbody>
            <tr v-for="j in w.jobs" :key="j.job" class="border-t align-top">
              <td class="py-1">{{ j.job }}</td>
              <td class="text-center" :class="jobClass(j.status)">{{ STATUS[j.status] || j.status }}<span v-if="j.fail_count > 1">（連續 {{ j.fail_count }} 次）</span></td>
              <td class="text-center text-gray-600">{{ fmt(j.last_ok) }}</td>
              <td class="text-center text-gray-600">{{ fmt(j.next_run) }}</td>
              <td class="text-xs" :class="j.status === 'error' ? 'text-red-600' : 'text-gray-500'">
                {{ j.status === 'error' ? j.last_error : brief(j.last_result) }}</td>
            </tr>
          </tbody>
        </table>
        <p v-else class="text-sm text-gray-400">還沒執行過。</p>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { systemAPI } from '../services/aiApi'

const HEALTH = { ok: '運作中', degraded: '運作中，但有工作失敗', stopped: '已停止', never: '尚未啟動過' }
const STATUS = { ok: '成功', error: '失敗', running: '執行中', idle: '待命' }
const dot = (h) => ({ ok: 'bg-green-500', degraded: 'bg-yellow-500', stopped: 'bg-red-500', never: 'bg-gray-300' }[h])
const text = (h) => ({ ok: 'text-green-700', degraded: 'text-yellow-700', stopped: 'text-red-600', never: 'text-gray-400' }[h])
const jobClass = (s) => ({ ok: 'text-green-700', error: 'text-red-600', running: 'text-blue-600' }[s] || 'text-gray-500')
const fmt = (d) => (d ? d.slice(5, 16).replace('T', ' ') : '-')
const brief = (r) => (r ? JSON.stringify(r).slice(0, 140) : '')

const workers = ref([])
const error = ref('')
const loadedAt = ref('')
let timer = null

async function load () {
  try {
    workers.value = await systemAPI.workers()
    loadedAt.value = new Date().toLocaleTimeString('zh-TW')
    error.value = ''
  } catch (e) { error.value = '讀取失敗：' + e.message }
}
onMounted(() => { load(); timer = setInterval(load, 30000) })
onUnmounted(() => clearInterval(timer))
</script>
