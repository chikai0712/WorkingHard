import api from './api'

// AI 評審團透過本機 CLI 跑兩輪，逾時放寬到 10 分鐘
const LONG = { timeout: 600000 }

export const aiAPI = {
  getProviders: () => api.get('/ai/providers'),
  judge: (symbol, { crossReview = true, fetch = true, notify = false } = {}) =>
    api.post(`/ai/judge/${symbol}`, null, { ...LONG, params: { cross_review: crossReview, fetch, notify } }),
  listJudgments: (params) => api.get('/ai/judgments', { params }),
  getJudgment: (id) => api.get(`/ai/judgments/${id}`),
  runWatchlist: (params) => api.post('/ai/run-watchlist', null, { params }),
  lastWatchlistRun: () => api.get('/ai/run-watchlist/last')
}

export const watchlistAPI = {
  list: (kind) => api.get('/watchlist', { params: { kind } }),
  upsert: (item) => api.put('/watchlist', item),
  remove: (symbol) => api.delete(`/watchlist/${symbol}`)
}

export const screenerAPI = {
  run: (params) => api.get('/screener', { ...LONG, params })
}

export const marketAPI = {
  overview: (refresh = false) => api.get('/market/overview', { ...LONG, params: { refresh } }),
  chips: (days = 22) => api.get('/market/chips', { params: { days } }),
  updateChips: () => api.post('/market/chips/update', null, LONG)
}

export const systemAPI = {
  workers: () => api.get('/system/workers')
}

export const newsAPI = {
  list: (params) => api.get('/news', { params }),
  sources: () => api.get('/news/sources')
}
