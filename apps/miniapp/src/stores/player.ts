import { defineStore } from 'pinia'

export interface AudioTrack {
  id: number
  playlist_id: number
  title: string
  artist: string
  audio_url: string
  duration_seconds: number
  source_type: string
}

let audioCtx: UniApp.InnerAudioContext | null = null

function getAudioContext(store: any): UniApp.InnerAudioContext {
  if (!audioCtx) {
    audioCtx = uni.createInnerAudioContext()
    audioCtx.obeyMuteSwitch = false
    audioCtx.onPlay(() => {
      store.isPlaying = true
    })
    audioCtx.onPause(() => {
      store.isPlaying = false
    })
    audioCtx.onStop(() => {
      store.isPlaying = false
    })
    audioCtx.onTimeUpdate(() => {
      if (audioCtx) {
        store.currentTime = Math.floor(audioCtx.currentTime || 0)
        if (audioCtx.duration && audioCtx.duration > 0) {
          store.duration = Math.floor(audioCtx.duration)
        }
      }
    })
    audioCtx.onEnded(() => {
      store.next()
    })
    audioCtx.onError((err) => {
      store.isPlaying = false
      console.error('Audio playback error:', err)
      uni.showToast({ title: '音频播放失败，请检查音频地址或格式', icon: 'none' })
    })
  }
  return audioCtx
}

export const usePlayerStore = defineStore('player', {
  state: () => ({
    playlistTitle: '',
    queue: [] as AudioTrack[],
    currentIndex: 0,
    isPlaying: false,
    currentTime: 0,
    duration: 16,
  }),
  getters: {
    currentTrack(state): AudioTrack | null {
      return state.queue[state.currentIndex] || null
    },
    progressPct(state): number {
      if (!state.duration || state.duration <= 0) return 0
      return Math.min(100, Math.round((state.currentTime / state.duration) * 100))
    },
  },
  actions: {
    playPlaylist(playlist: any, startIndex = 0) {
      const tracks: AudioTrack[] = playlist?.tracks || []
      if (!tracks.length) {
        uni.showToast({ title: '该歌单暂无可播曲目，请先上传本地歌曲', icon: 'none' })
        return
      }
      this.playlistTitle = playlist.title || '运动歌单'
      this.queue = tracks
      this.currentIndex = Math.max(0, Math.min(startIndex, tracks.length - 1))
      this._loadAndPlay()
    },
    _loadAndPlay() {
      const track = this.currentTrack
      if (!track || !track.audio_url) return
      const ctx = getAudioContext(this)
      this.currentTime = 0
      this.duration = track.duration_seconds || 16
      ctx.src = track.audio_url
      ctx.play()
      this.isPlaying = true
    },
    togglePlay() {
      if (!this.currentTrack) return
      const ctx = getAudioContext(this)
      if (this.isPlaying) {
        ctx.pause()
        this.isPlaying = false
      } else {
        if (!ctx.src) {
          ctx.src = this.currentTrack.audio_url
        }
        ctx.play()
        this.isPlaying = true
      }
    },
    next() {
      if (!this.queue.length) return
      this.currentIndex = (this.currentIndex + 1) % this.queue.length
      this._loadAndPlay()
    },
    prev() {
      if (!this.queue.length) return
      this.currentIndex = (this.currentIndex - 1 + this.queue.length) % this.queue.length
      this._loadAndPlay()
    },
    seek(seconds: number) {
      const ctx = getAudioContext(this)
      ctx.seek(seconds)
      this.currentTime = Math.floor(seconds)
    },
  },
})
