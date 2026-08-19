import { useEffect } from "react";

import { apiRequest } from "@/api/client";
import { authApi } from "@/api/endpoints";
import { useAuthStore } from "@/store/auth";
import type { TokenResponse } from "@/types/api";

/** On first load, if a refresh token survived a page reload, silently re-establish the
 * session (new access token + current user) before the app renders protected routes. */
export function useAuthHydration() {
  const { refreshToken, setSession, setHydrating, clear, accessToken } = useAuthStore();

  useEffect(() => {
    let cancelled = false;

    async function hydrate() {
      if (accessToken || !refreshToken) {
        setHydrating(false);
        return;
      }
      try {
        const tokens = await apiRequest<TokenResponse>("/auth/refresh", {
          method: "POST",
          json: { refresh_token: refreshToken },
          skipAuthRetry: true,
        });
        useAuthStore.getState().setAccessToken(tokens.access_token);
        const user = await authApi.me();
        if (!cancelled) {
          setSession(tokens.access_token, tokens.refresh_token, user);
        }
      } catch {
        if (!cancelled) clear();
      } finally {
        if (!cancelled) setHydrating(false);
      }
    }

    hydrate();
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
}
