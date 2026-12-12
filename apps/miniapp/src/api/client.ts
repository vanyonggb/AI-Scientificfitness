/**
 * Typed HTTP client compatible with WeChat Mini-Program & H5.
 */
// #ifdef H5
const DEFAULT_BASE_URL = ''
// #endif
// #ifndef H5
const DEFAULT_BASE_URL = 'http://127.0.0.1:8000'
// #endif

export function getApiBaseUrl(): string {
  const saved = uni.getStorageSync('scifit_api_base')
  return saved || DEFAULT_BASE_URL
}

export function request<T = any>(
  path: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE' = 'GET',
  data?: any
): Promise<T> {
  return new Promise((resolve, reject) => {
    uni.request({
      url: `${getApiBaseUrl()}${path}`,
      method,
      data,
      header: { 'Content-Type': 'application/json' },
      timeout: 30000,
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data as T)
        } else {
          reject(new Error(`HTTP ${res.statusCode}: ${JSON.stringify(res.data)}`))
        }
      },
      fail: (err) => reject(err),
    })
  })
}

export const api = {
  getProfile: () => request('/api/v1/profile', 'GET'),
  updateProfile: (payload: Record<string, any>) => request('/api/v1/profile', 'PUT', payload),

  listExercises: (params?: { muscle?: string; scene?: string; keyword?: string }) => {
    const parts: string[] = []
    if (params?.muscle) parts.push(`muscle=${encodeURIComponent(params.muscle)}`)
    if (params?.scene) parts.push(`scene=${encodeURIComponent(params.scene)}`)
    if (params?.keyword) parts.push(`keyword=${encodeURIComponent(params.keyword)}`)
    const qs = parts.join('&')
    return request(`/api/v1/exercises${qs ? `?${qs}` : ''}`, 'GET')
  },
  getExerciseDetail: (id: number) => request(`/api/v1/exercises/${id}`, 'GET'),

  listPlans: (scene?: string) => request(`/api/v1/plans${scene ? `?scene=${scene}` : ''}`, 'GET'),
  createPlan: (payload: any) => request('/api/v1/plans', 'POST', payload),
  activatePlan: (planId: number) => request(`/api/v1/plans/${planId}/activate`, 'POST'),

  startSession: (payload: { plan_day_id?: number; title: string }) =>
    request('/api/v1/sessions/start', 'POST', payload),
  logSet: (sessionId: number, payload: any) =>
    request(`/api/v1/sessions/${sessionId}/sets`, 'POST', payload),
  finishSession: (sessionId: number, payload: { notes?: string; duration_seconds?: number }) =>
    request(`/api/v1/sessions/${sessionId}/finish`, 'POST', payload),
  getLastPerformance: (exerciseId: number) =>
    request(`/api/v1/exercises/${exerciseId}/last-performance`, 'GET'),

  getAnalyticsOverview: (days = 7) => request(`/api/v1/analytics/overview?days=${days}`, 'GET'),
  addBodyMetric: (payload: { recorded_date: string; weight_kg: number; body_fat_pct?: number }) =>
    request('/api/v1/metrics', 'POST', payload),

  coachChat: (message: string) => request('/api/v1/coach/chat', 'POST', { message }),
  coachHistory: () => request('/api/v1/coach/history', 'GET'),

  // AI Fitness Suite (8 Modules)
  generatePlanChain: (payload: any) => request('/api/v1/ai/plan-generator', 'POST', payload),
  rescheduleMissed: (payload: { missed_days: number; remaining_days_this_week: number }) =>
    request('/api/v1/ai/plan-reschedule', 'POST', payload),
  generateWeeklyHealthReport: (payload: any) => request('/api/v1/ai/weekly-health-report', 'POST', payload),
  generateRunningCue: (payload: any) => request('/api/v1/ai/running-coach', 'POST', payload),
  analyzeFoodPhoto: (payload: any) => request('/api/v1/ai/food-vision', 'POST', payload),
  analyzeFormCheck: (payload: any) => request('/api/v1/ai/form-check', 'POST', payload),
  listChallenges: () => request('/api/v1/ai/community/challenges', 'GET'),
  generateUgcCopy: (payload: any) => request('/api/v1/ai/community/ugc-copy', 'POST', payload),
  recommendGear: (payload: any) => request('/api/v1/ai/commerce/gear-recommend', 'POST', payload),
  getMembershipScenes: () => request('/api/v1/ai/commerce/membership-scenes', 'GET'),
  getMembershipPopup: (scene: string) =>
    request(`/api/v1/ai/commerce/membership-popup?scene=${scene}`, 'GET'),

  // Auth, Avatar & Workout Playlists
  wechatLogin: (payload: { code: string; nickname?: string; avatar_url?: string }) =>
    request('/api/v1/auth/wechat-login', 'POST', payload),
  uploadAvatar: (filePath: string): Promise<{ avatar_url: string; nickname: string }> =>
    new Promise((resolve, reject) => {
      uni.uploadFile({
        url: `${getApiBaseUrl()}/api/v1/profile/avatar`,
        filePath,
        name: 'file',
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            try {
              resolve(JSON.parse(res.data))
            } catch {
              reject(new Error('Invalid upload response'))
            }
          } else {
            reject(new Error(`Upload HTTP ${res.statusCode}`))
          }
        },
        fail: (err) => reject(err),
      })
    }),
  listPlaylists: (scene?: string) =>
    request(`/api/v1/playlists${scene ? `?scene=${scene}` : ''}`, 'GET'),
  getPlaylistDetail: (id: number) => request(`/api/v1/playlists/${id}`, 'GET'),
  createPlaylist: (payload: any) => request('/api/v1/playlists', 'POST', payload),
  updatePlaylist: (id: number, payload: { title: string }) =>
    request(`/api/v1/playlists/${id}`, 'PUT', payload),
  setDefaultPlaylist: (id: number) => request(`/api/v1/playlists/${id}/default`, 'POST'),
  deletePlaylist: (id: number) => request(`/api/v1/playlists/${id}`, 'DELETE'),
  addTrackByUrl: (playlistId: number, payload: { title: string; artist?: string; audio_url: string }) =>
    request(`/api/v1/playlists/${playlistId}/tracks`, 'POST', payload),
  deleteTrack: (trackId: number) => request(`/api/v1/playlists/tracks/${trackId}`, 'DELETE'),
  uploadTrackFile: (playlistId: number, filePath: string, title = '', artist = '本地上传'): Promise<any> =>
    new Promise((resolve, reject) => {
      uni.uploadFile({
        url: `${getApiBaseUrl()}/api/v1/playlists/${playlistId}/tracks/upload`,
        filePath,
        name: 'file',
        formData: { title, artist },
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            try {
              resolve(JSON.parse(res.data))
            } catch {
              reject(new Error('Invalid track upload response'))
            }
          } else {
            reject(new Error(`HTTP ${res.statusCode}: ${res.data}`))
          }
        },
        fail: (err) => reject(err),
      })
    }),
}
