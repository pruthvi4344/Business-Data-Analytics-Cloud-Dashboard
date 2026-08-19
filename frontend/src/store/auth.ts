import { create } from "zustand";
import type { CurrentUser } from "@/types/api";

const REFRESH_TOKEN_KEY = "analytics_refresh_token";

interface AuthState {
  accessToken: string | null;
  refreshToken: string | null;
  user: CurrentUser | null;
  isHydrating: boolean;
  setSession: (accessToken: string, refreshToken: string, user: CurrentUser) => void;
  setAccessToken: (accessToken: string) => void;
  setHydrating: (value: boolean) => void;
  clear: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  accessToken: null,
  refreshToken: localStorage.getItem(REFRESH_TOKEN_KEY),
  user: null,
  isHydrating: true,
  setSession: (accessToken, refreshToken, user) => {
    localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
    set({ accessToken, refreshToken, user, isHydrating: false });
  },
  setAccessToken: (accessToken) => set({ accessToken }),
  setHydrating: (value) => set({ isHydrating: value }),
  clear: () => {
    localStorage.removeItem(REFRESH_TOKEN_KEY);
    set({ accessToken: null, refreshToken: null, user: null, isHydrating: false });
  },
}));
