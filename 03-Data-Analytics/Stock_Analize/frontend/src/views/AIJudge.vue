<template>
  <div class="min-h-screen bg-gray-50">
    <header class="bg-white shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
        <h1 class="text-2xl font-bold text-gray-900">AI 評審團</h1>
        <div class="flex items-center gap-3 text-sm">
          <router-link to="/system" class="flex items-center gap-1 text-gray-600 hover:text-gray-900">
            <span v-for="w in workers" :key="w.worker" :title="w.label + '：' + w.health"
                  class="w-2.5 h-2.5 rounded-full inline-block" :class="healthDot(w.health)"></span>
            <span class="ml-1">系統狀態</span>
          </router-link>
          <router-link to="/" class="text-gray-600 hover:text-gray-900">← 回儀表板</router-link>
        </div>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      <!-- 成員狀態 -->
      <section class="bg-white rounded-lg shadow p-4 flex flex-wrap gap-2 items-center text-sm">
        <span class="text-gray-500 mr-2">評審成員：</span>
        <span v-for="p in providers.active" :key="p.provider"
              class="px-2 py-1 rounded bg-blue-50 text-blue-700">{{ p.provider }}（{{ p.mode }}・{{ p.model }}）</span>
        <span v-for="u in providers.unavailable" :key="u" class="px-2 py-1 rounded bg-gray-100 text-gray-500">{{ u }}</span>
      </section>

      <!-- 台股大盤 -->
      <section class="bg-white rounded-lg shadow p-4 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-baseline gap-3">
            <span class="font-semibold">台股大盤・加權指數</span>
            <template v-if="mq">
              <span class="text-2xl font-bold" :class="numClass(mq.change)">{{ fmt(mq.price) }}</span>
              <span :class="numClass(mq.change)">{{ signed(mq.change) }}（{{ signed(mq.change_pct) }}%）</span>
              <span class="text-sm text-gray-500" v-if="mq.amount_100m">成交 {{ fmt(mq.amount_100m, 0) }} 億</span>
            </template>
            <span v-else class="text-sm text-gray-400">{{ marketLoading ? '載入中…' : (market?.live?.error || '尚無即時報價') }}</span>
          </div>
          <div class="flex items-center gap-2 text-sm">
            <span class="text-gray-400" v-if="market?.live?.fetched_at">HiStock {{ market.live.fetched_at.slice(11, 16) }}</span>
            <button @click="loadMarket(true)" class="px-3 py-1.5 border rounded-lg">重新整理</button>
            <button @click="symbol = 'TAIEX'; run()" :disabled="loading"
                    class="px-3 py-1.5 bg-blue-600 text-white rounded-lg disabled:opacity-50">AI 判斷大盤</button>
          </div>
        </div>
        <div class="grid md:grid-cols-3 gap-4 text-sm">
          <div v-if="market?.live?.breadth && Object.keys(market.live.breadth).length">
            <div class="font-semibold mb-1">漲跌家數</div>
            <table class="w-full">
              <thead class="text-gray-500"><tr><th class="text-left">市場</th><th>漲停</th><th>上漲</th><th>平盤</th><th>下跌</th><th>跌停</th></tr></thead>
              <tbody>
                <tr v-for="(b, k) in market.live.breadth" :key="k" class="border-t text-center">
                  <td class="text-left">{{ k === 'twse' ? '上市' : '上櫃' }}</td>
                  <td class="text-red-600">{{ b.limit_up }}</td><td class="text-red-600">{{ b.up }}</td>
                  <td>{{ b.flat }}</td><td class="text-green-600">{{ b.down }}</td><td class="text-green-600">{{ b.limit_down }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="market?.live?.inst_flow?.length">
            <div class="font-semibold mb-1">法人累積進出（億）</div>
            <table class="w-full">
              <thead class="text-gray-500"><tr><th class="text-left">區間</th><th>外資</th><th>投信</th><th>自營</th><th>合計</th></tr></thead>
              <tbody>
                <tr v-for="r in market.live.inst_flow.slice(0, 5)" :key="r.period" class="border-t text-center">
                  <td class="text-left">{{ r.period }}</td>
                  <td :class="numClass(r.foreign)">{{ r.foreign }}</td><td :class="numClass(r.trust)">{{ r.trust }}</td>
                  <td :class="numClass(r.dealer)">{{ r.dealer }}</td><td :class="numClass(r.total)">{{ r.total }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="market?.technical">
            <div class="font-semibold mb-1">技術面（日 K，{{ market.technical.as_of }}）</div>
            <div class="grid grid-cols-2 gap-x-4 gap-y-1">
              <span class="text-gray-500">收盤</span><span>{{ fmt(market.technical.price) }}</span>
              <span class="text-gray-500">MA20</span><span>{{ fmt(market.technical.ma20) }}（{{ signed(market.technical.dist_ma20_pct) }}%）</span>
              <span class="text-gray-500">RSI14 / KD</span><span>{{ market.technical.rsi14 }} / {{ market.technical.k }}・{{ market.technical.d }}</span>
              <span class="text-gray-500">MACD 柱</span><span :class="numClass(market.technical.macd_hist)">{{ market.technical.macd_hist }}</span>
              <span class="text-gray-500">健康分數</span><span>{{ market.technical.health_score }}</span>
            </div>
          </div>
          <div v-else-if="market?.technical_error" class="text-red-600">{{ market.technical_error }}</div>
        </div>
        <div v-if="cs && cs.days" class="text-sm border-t pt-3">
          <div class="flex items-center justify-between mb-1">
            <span class="font-semibold">近一個月籌碼（資料庫 {{ cs.days }} 天：{{ cs.from }} ～ {{ cs.to }}）</span>
            <button @click="updateChips" :disabled="chipsUpdating" class="px-2 py-1 border rounded text-xs disabled:opacity-50">
              {{ chipsUpdating ? '更新中…' : '更新籌碼' }}</button>
          </div>
          <div class="grid grid-cols-2 md:grid-cols-4 gap-x-6 gap-y-1">
            <span class="text-gray-500">外資現貨 5 日 / 20 日</span>
            <span><b :class="numClass(cs.foreign_spot_sum_5d_100m)">{{ cs.foreign_spot_sum_5d_100m }}</b> / <b :class="numClass(cs.foreign_spot_sum_20d_100m)">{{ cs.foreign_spot_sum_20d_100m }}</b> 億 <span class="text-gray-500">{{ cs.foreign_spot_streak }}</span></span>
            <span class="text-gray-500">外資台指期未平倉</span>
            <span><b :class="numClass(cs.foreign_futures_oi_latest)">{{ cs.foreign_futures_oi_latest }}</b> 口（5 日 {{ signed(cs.foreign_futures_oi_change_5d) }}）</span>
            <span class="text-gray-500">選擇權未平倉 P/C</span>
            <span>{{ cs.option_pc_oi_latest }}%（月均 {{ cs.option_pc_oi_avg }}%）</span>
            <span class="text-gray-500">融資餘額</span>
            <span>{{ cs.margin_balance_latest_100m }} 億（20 日 {{ signed(cs.margin_change_20d_100m) }}）</span>
          </div>
        </div>
        <div v-else-if="market" class="text-sm text-gray-500 border-t pt-3 flex items-center gap-2">
          資料庫還沒有大盤籌碼。
          <button @click="updateChips" :disabled="chipsUpdating" class="px-2 py-1 border rounded text-xs">{{ chipsUpdating ? '抓取中…' : '立即抓取（回補約 30 天）' }}</button>
        </div>
      </section>

      <!-- 觸發 -->
      <section class="bg-white rounded-lg shadow p-4 flex flex-wrap gap-3 items-center">
        <input v-model.trim="symbol" @keyup.enter="run" placeholder="股票代號，例如 2330；大盤輸入 TAIEX"
               class="border rounded-lg px-3 py-2 w-40" />
        <label class="text-sm flex items-center gap-1"><input type="checkbox" v-model="crossReview" />第二輪交互評審</label>
        <label class="text-sm flex items-center gap-1"><input type="checkbox" v-model="notify" />推播 Telegram</label>
        <button @click="run" :disabled="loading || !symbol"
                class="px-4 py-2 bg-blue-600 text-white rounded-lg disabled:opacity-50">
          {{ loading ? '評審中（本機 CLI，約 1～5 分鐘）…' : '開始判斷' }}
        </button>
        <span v-if="error" class="text-red-600 text-sm">{{ error }}</span>
      </section>

      <!-- 結論 -->
      <section v-if="result" class="bg-white rounded-lg shadow p-6 space-y-4">
        <div class="flex flex-wrap items-baseline gap-4">
          <div class="text-xl font-bold">{{ result.symbol }}</div>
          <div class="text-gray-500 text-sm">資料日 {{ result.context_summary?.as_of }}・收盤 {{ result.context_summary?.price }}</div>
        </div>
        <div class="flex flex-wrap items-center gap-3">
          <span :class="dirClass(result.direction)" class="text-2xl font-bold">{{ DIR[result.direction] }}</span>
          <span class="px-3 py-1 rounded-full bg-gray-100">{{ ACT[result.action] }}</span>
          <span class="text-sm">信心 <b>{{ result.confidence.toFixed(2) }}</b></span>
          <span class="text-sm">共識 <b>{{ STATUS[result.status] || result.status }}</b>（{{ Math.round(result.agreement * 100) }}%）</span>
          <span v-if="result.gated" class="px-2 py-1 rounded bg-yellow-100 text-yellow-800 text-sm">⚠️ {{ result.gate_reason }}</span>
        </div>
        <div class="grid md:grid-cols-3 gap-4 text-sm">
          <div><div class="font-semibold mb-1">理由</div><ul class="list-disc pl-5 space-y-1"><li v-for="r in result.reasons" :key="r">{{ r }}</li></ul></div>
          <div><div class="font-semibold mb-1">風險</div><ul class="list-disc pl-5 space-y-1"><li v-for="r in result.risk" :key="r">{{ r }}</li></ul></div>
          <div><div class="font-semibold mb-1">失效條件</div><ul class="list-disc pl-5 space-y-1"><li v-for="r in result.invalid_if" :key="r">{{ r }}</li></ul></div>
        </div>
        <div v-if="result.dissent?.length" class="text-sm text-gray-600">
          <div class="font-semibold mb-1">少數意見</div>
          <ul class="list-disc pl-5"><li v-for="r in result.dissent" :key="r">{{ r }}</li></ul>
        </div>
        <div v-if="result.errors?.length" class="text-xs text-red-600">
          <div v-for="e in result.errors" :key="e.provider + e.round">{{ e.provider }} 第 {{ e.round }} 輪失敗：{{ e.error }}</div>
        </div>
        <p class="text-xs text-gray-400">{{ result.disclaimer }}</p>
      </section>

      <!-- 相關新聞 -->
      <section v-if="result" class="bg-white rounded-lg shadow p-4">
        <div class="font-semibold mb-2">近 7 天相關新聞與公告（{{ result.symbol === 'TAIEX' ? '大盤' : result.symbol }}）</div>
        <ul v-if="news.length" class="text-sm space-y-1">
          <li v-for="n in news" :key="n.id" class="flex gap-2">
            <span class="text-gray-400 shrink-0 w-28">{{ (n.published_at || '').slice(5, 16).replace('T', ' ') }}</span>
            <span class="text-xs px-1 rounded bg-gray-100 text-gray-500 shrink-0">{{ n.source }}</span>
            <a :href="n.url" target="_blank" rel="noopener" class="text-blue-700 hover:underline">{{ n.title }}</a>
          </li>
        </ul>
        <p v-else class="text-sm text-gray-400">沒有新聞（新聞 worker 可能還沒跑過，或這檔近期沒有相關報導）。</p>
      </section>

      <!-- 各模型 -->
      <section v-if="result" class="grid md:grid-cols-3 gap-4">
        <div v-for="d in result.final" :key="d.provider" class="bg-white rounded-lg shadow p-4 text-sm space-y-2">
          <div class="flex justify-between items-center">
            <span class="font-bold">{{ d.provider }}</span>
            <span class="text-xs text-gray-400">{{ d.model }}・{{ d.latency_ms }}ms</span>
          </div>
          <div>
            <span v-if="round1(d.provider)" class="text-gray-500">
              第一輪 <span :class="dirClass(round1(d.provider).direction)">{{ DIR[round1(d.provider).direction] }}</span>
              {{ round1(d.provider).confidence.toFixed(2) }} →
            </span>
            <span :class="dirClass(d.direction)" class="font-semibold">{{ DIR[d.direction] }}</span>
            {{ d.confidence.toFixed(2) }}・{{ ACT[d.action] }}
            <span v-if="d.changed" class="ml-1 px-1 rounded bg-purple-100 text-purple-700 text-xs">改變看法</span>
          </div>
          <div v-if="d.critique" class="text-gray-600 italic">「{{ d.critique }}」</div>
          <ul class="list-disc pl-5 text-gray-700"><li v-for="r in d.reasons" :key="r">{{ r }}</li></ul>
        </div>
      </section>

      <!-- 觀察名單 -->
      <section class="bg-white rounded-lg shadow p-4 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="font-semibold">觀察名單（收盤後自動評審：大盤 + 持股 + 重點關注）</div>
          <div class="flex items-center gap-2 text-sm">
            <span class="text-gray-500">{{ runStatusText }}</span>
            <button @click="runWatchlist" :disabled="lastRun.status === 'running'"
                    class="px-3 py-1.5 border border-blue-600 text-blue-600 rounded-lg disabled:opacity-50">立即跑一次</button>
          </div>
        </div>
        <div class="flex flex-wrap gap-2 text-sm items-center">
          <input v-model.trim="form.symbol" placeholder="代號" class="border rounded px-2 py-1 w-24" />
          <input v-model.trim="form.name" placeholder="名稱（選填）" class="border rounded px-2 py-1 w-28" />
          <select v-model="form.kind" class="border rounded px-2 py-1">
            <option value="holding">持股</option><option value="focus">重點關注</option><option value="watch">一般觀察</option>
          </select>
          <input v-model.number="form.cost" type="number" placeholder="成本" class="border rounded px-2 py-1 w-24" />
          <input v-model.number="form.stop_loss" type="number" placeholder="停損" class="border rounded px-2 py-1 w-24" />
          <input v-model.number="form.take_profit" type="number" placeholder="停利" class="border rounded px-2 py-1 w-24" />
          <button @click="saveItem" :disabled="!form.symbol" class="px-3 py-1 bg-gray-800 text-white rounded disabled:opacity-50">加入 / 更新</button>
        </div>
        <table class="w-full text-sm">
          <thead class="text-gray-500"><tr><th class="text-left">代號</th><th class="text-left">名稱</th><th>類型</th><th>成本</th><th>停損</th><th>停利</th><th>最近一次</th><th></th></tr></thead>
          <tbody>
            <tr v-for="w in watchlist" :key="w.id" class="border-t">
              <td><a class="text-blue-600 cursor-pointer" @click="symbol = w.symbol; run()">{{ w.symbol }}</a></td>
              <td>{{ w.name }}</td>
              <td class="text-center">{{ KIND[w.kind] }}</td>
              <td class="text-center">{{ w.cost ?? '' }}</td>
              <td class="text-center">{{ w.stop_loss ?? '' }}</td>
              <td class="text-center">{{ w.take_profit ?? '' }}</td>
              <td class="text-center">
                <template v-if="latest(w.symbol)">
                  <span :class="dirClass(latest(w.symbol).direction)">{{ DIR[latest(w.symbol).direction] }}</span>
                  {{ latest(w.symbol).confidence.toFixed(2) }}
                  <span v-if="latest(w.symbol).highlight?.length" class="text-yellow-700">⭐ {{ latest(w.symbol).highlight.join('、') }}</span>
                </template>
              </td>
              <td class="text-right"><button @click="removeItem(w.symbol)" class="text-gray-400 hover:text-red-600">移除</button></td>
            </tr>
          </tbody>
        </table>
      </section>

      <!-- 歷史 -->
      <section class="bg-white rounded-lg shadow p-4">
        <div class="font-semibold mb-2">最近判斷</div>
        <table class="w-full text-sm">
          <thead class="text-gray-500"><tr><th class="text-left">時間</th><th class="text-left">代號</th><th>方向</th><th>動作</th><th>信心</th><th>共識</th><th>成員</th></tr></thead>
          <tbody>
            <tr v-for="h in history" :key="h.id" class="border-t cursor-pointer hover:bg-gray-50" @click="open(h.id)">
              <td>{{ new Date(h.created_at + 'Z').toLocaleString('zh-TW') }}</td>
              <td>{{ h.symbol }}</td>
              <td class="text-center" :class="dirClass(h.direction)">{{ DIR[h.direction] }}</td>
              <td class="text-center">{{ ACT[h.action] }}</td>
              <td class="text-center">{{ h.confidence.toFixed(2) }}</td>
              <td class="text-center">{{ STATUS[h.status] || h.status }}{{ h.gated ? '・降級' : '' }}</td>
              <td class="text-center text-gray-500">{{ h.providers }}</td>
            </tr>
          </tbody>
        </table>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { aiAPI, watchlistAPI, marketAPI, systemAPI, newsAPI } from '../services/aiApi'

const DIR = { long: '偏多', short: '偏空', neutral: '中性' }
const ACT = { buy: '可考慮布局', sell: '可考慮減碼', hold: '續抱', watch: '觀察' }
const STATUS = { consensus: '全體一致', majority: '多數同意', split: '意見分歧', single: '僅單一模型', none: '無回應' }
// 台股慣例：紅漲綠跌
const dirClass = (d) => (d === 'long' ? 'text-red-600' : d === 'short' ? 'text-green-600' : 'text-gray-600')

const symbol = ref('2330')
const crossReview = ref(true)
const notify = ref(false)
const loading = ref(false)
const error = ref('')
const result = ref(null)
const history = ref([])
const providers = ref({ active: [], unavailable: [] })

const workers = ref([])
const news = ref([])
const healthDot = (h) => ({ ok: 'bg-green-500', degraded: 'bg-yellow-500', stopped: 'bg-red-500', never: 'bg-gray-300' }[h])
async function loadWorkers () { try { workers.value = await systemAPI.workers() } catch (e) { /* ignore */ } }
async function loadNews (sym) {
  try {
    news.value = await newsAPI.list(sym === 'TAIEX' ? { market: 'TW', days: 3, limit: 15 } : { symbol: sym, days: 7, limit: 15 })
  } catch (e) { news.value = [] }
}
const market = ref(null)
const marketLoading = ref(false)
const cs = computed(() => market.value?.chips_summary)
const chipsUpdating = ref(false)
async function updateChips () {
  chipsUpdating.value = true
  try { await marketAPI.updateChips(); await loadMarket() } catch (e) { error.value = '籌碼更新失敗：' + (e?.response?.data?.detail || e.message) } finally { chipsUpdating.value = false }
}
const mq = computed(() => (market.value?.live?.ok ? market.value.live.quote : null))
const fmt = (v, d = 2) => (v === null || v === undefined ? '-' : Number(v).toLocaleString('zh-TW', { minimumFractionDigits: d, maximumFractionDigits: d }))
const signed = (v) => (v === null || v === undefined ? '-' : (v > 0 ? '+' : '') + v)
const numClass = (v) => (v > 0 ? 'text-red-600' : v < 0 ? 'text-green-600' : 'text-gray-600')
async function loadMarket (refresh = false) {
  marketLoading.value = true
  try { market.value = await marketAPI.overview(refresh) } catch (e) { market.value = { technical_error: '大盤資料載入失敗：' + (e?.response?.data?.detail || e.message) } } finally { marketLoading.value = false }
}

const KIND = { holding: '持股', focus: '重點關注', watch: '一般觀察', market: '大盤' }
const watchlist = ref([])
const lastRun = ref({ status: 'never' })
const form = ref({ symbol: '', name: '', kind: 'focus', cost: null, stop_loss: null, take_profit: null })
let poller = null

const runStatusText = computed(() => {
  const r = lastRun.value
  if (r.status === 'running') return '執行中…'
  if (r.status === 'done') return `上次：${(r.finished_at || '').slice(5, 16).replace('T', ' ')}，${r.count} 檔，重點 ${r.highlights?.length || 0}`
  if (r.status === 'skipped') return `上次略過：${r.reason}`
  return '尚未執行'
})
const latest = (sym) => {
  const fromRun = lastRun.value.results?.find((r) => r.symbol === sym)
  if (fromRun) return fromRun
  return history.value.find((h) => h.symbol === sym)
}

async function loadWatchlist () { watchlist.value = await watchlistAPI.list() }
async function saveItem () {
  const item = Object.fromEntries(Object.entries(form.value).filter(([, v]) => v !== '' && v !== null))
  await watchlistAPI.upsert(item)
  form.value = { symbol: '', name: '', kind: form.value.kind, cost: null, stop_loss: null, take_profit: null }
  await loadWatchlist()
}
async function removeItem (sym) { await watchlistAPI.remove(sym); await loadWatchlist() }
async function pollRun () {
  lastRun.value = await aiAPI.lastWatchlistRun()
  if (lastRun.value.status !== 'running' && poller) { clearInterval(poller); poller = null; await loadHistory() }
}
async function runWatchlist () {
  try {
    await aiAPI.runWatchlist()
    lastRun.value = { status: 'running' }
    if (!poller) poller = setInterval(pollRun, 5000)
  } catch (e) { error.value = e?.response?.data?.detail || e.message }
}
onUnmounted(() => poller && clearInterval(poller))

const round1 = (name) => result.value?.round1?.find((d) => d.provider === name)

async function loadHistory () {
  history.value = await aiAPI.listJudgments({ limit: 20 })
}

async function run () {
  loading.value = true
  error.value = ''
  try {
    result.value = await aiAPI.judge(symbol.value, { crossReview: crossReview.value, notify: notify.value })
    loadNews(result.value.symbol)
    await loadHistory()
  } catch (e) {
    error.value = e?.response?.data?.detail || e.message
  } finally {
    loading.value = false
  }
}

async function open (id) {
  result.value = await aiAPI.getJudgment(id)
  loadNews(result.value.symbol)
}

onMounted(async () => {
  loadMarket()
  loadWorkers()
  try { providers.value = await aiAPI.getProviders() } catch (e) { error.value = '後端未啟動？' }
  try { await loadHistory() } catch (e) { /* ignore */ }
  try {
    await loadWatchlist(); await pollRun()
    if (lastRun.value.status === 'running' && !poller) poller = setInterval(pollRun, 5000)
  } catch (e) { /* ignore */ }
})
</script>
