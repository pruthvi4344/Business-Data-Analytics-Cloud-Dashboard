import type { FormEvent } from "react";
import { useState } from "react";
import { type Location, useLocation, useNavigate } from "react-router-dom";

import { ApiError } from "@/api/client";
import { authApi } from "@/api/endpoints";
import { useAuthStore } from "@/store/auth";

const DEMO_ACCOUNTS = [
  { role: "Admin", email: "admin@demo.dashboard" },
  { role: "Analyst", email: "analyst@demo.dashboard" },
  { role: "Manager", email: "manager@demo.dashboard" },
];

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const setSession = useAuthStore((s) => s.setSession);
  const navigate = useNavigate();
  const location = useLocation();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await authApi.login(email, password);
      useAuthStore.getState().setAccessToken(tokens.access_token);
      const user = await authApi.me();
      setSession(tokens.access_token, tokens.refresh_token, user);
      const redirectTo = (location.state as { from?: Location })?.from?.pathname ?? "/dashboard";
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 text-center">
          <h1 className="text-xl font-semibold text-slate-100">Business Data Analytics</h1>
          <p className="text-sm text-slate-500">Sign in to the demo dashboard</p>
        </div>

        <form className="card space-y-4 p-6" onSubmit={handleSubmit}>
          <div>
            <label className="label" htmlFor="email">
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              className="input w-full"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="username"
            />
          </div>
          <div>
            <label className="label" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              type="password"
              required
              className="input w-full"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </div>
          {error && <p className="text-sm text-red-400" role="alert">{error}</p>}
          <button type="submit" className="btn-primary w-full" disabled={loading}>
            {loading ? "Signing in…" : "Sign in"}
          </button>
        </form>

        <div className="card mt-4 p-4 text-xs text-slate-400">
          <p className="mb-2 font-medium text-slate-300">Demo access (password: DemoPass123!)</p>
          <ul className="space-y-1">
            {DEMO_ACCOUNTS.map((acc) => (
              <li key={acc.email} className="flex items-center justify-between">
                <span>{acc.role}</span>
                <button
                  type="button"
                  className="font-mono text-cyan-400 hover:underline"
                  onClick={() => {
                    setEmail(acc.email);
                    setPassword("DemoPass123!");
                  }}
                >
                  {acc.email}
                </button>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
