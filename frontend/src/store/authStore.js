/**
 * store/authStore.js
 * Zustand global auth state — persisted to sessionStorage.
 */
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export const useAuthStore = create(
  persist(
    (set) => ({
      user:         null,
      accessToken:  null,
      refreshToken: null,

      setTokens: (accessToken, refreshToken) =>
        set({ accessToken, refreshToken }),

      setUser: (user) => set({ user }),

      login: (tokens, user) =>
        set({
          accessToken:  tokens.access_token,
          refreshToken: tokens.refresh_token,
          user,
        }),

      logout: () =>
        set({ user: null, accessToken: null, refreshToken: null }),

      isAuthenticated: () => !!useAuthStore.getState().accessToken,
    }),
    {
      name:    'creditscore-auth',
      storage: {
        getItem:    (k) => sessionStorage.getItem(k),
        setItem:    (k, v) => sessionStorage.setItem(k, v),
        removeItem: (k) => sessionStorage.removeItem(k),
      },
    }
  )
)
