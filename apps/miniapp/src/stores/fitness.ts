import { defineStore } from 'pinia'
import { api } from '@/api/client'

export interface ActivePlanDayPayload {
  dayId: number
  title: string
  exercises: Array<{
    exercise_id: number
    name: string
    primary_muscle: string
    target_sets: number
    target_reps: string
    target_rpe: number
    rest_seconds: number
  }>
}

export const useFitnessStore = defineStore('fitness', {
  state: () => ({
    profile: null as any,
    plans: [] as any[],
    activeDayForWorkout: null as ActivePlanDayPayload | null,
    loading: false,
  }),
  getters: {
    activePlan(state) {
      return state.plans.find((p) => p.is_active) || state.plans[0] || null
    },
  },
  actions: {
    async fetchBootstrap() {
      this.loading = true
      try {
        const [profile, plans] = await Promise.all([api.getProfile(), api.listPlans()])
        this.profile = profile
        this.plans = plans
        uni.setStorageSync('scifit_profile_cache', profile)
        uni.setStorageSync('scifit_plans_cache', plans)
      } catch (e) {
        // Offline-first fallback
        this.profile = uni.getStorageSync('scifit_profile_cache') || this.profile
        this.plans = uni.getStorageSync('scifit_plans_cache') || this.plans
      } finally {
        this.loading = false
      }
    },
    setActiveDayForWorkout(day: any) {
      this.activeDayForWorkout = {
        dayId: day.id,
        title: day.title,
        exercises: (day.exercises || []).map((pe: any) => ({
          exercise_id: pe.exercise_id,
          name: pe.exercise?.name || '训练动作',
          primary_muscle: pe.exercise?.primary_muscle || '',
          target_sets: pe.target_sets || 3,
          target_reps: pe.target_reps || '8-12',
          target_rpe: pe.target_rpe || 8,
          rest_seconds: pe.rest_seconds || 90,
        })),
      }
    },
  },
})
