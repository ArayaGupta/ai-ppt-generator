"use client";

import { AxiosError } from "axios";
import { FormEvent, useState } from "react";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/lib/auth-store";

export function AuthPanel() {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const setSession = useAuthStore((state) => state.setSession);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    const values = new FormData(event.currentTarget);
    try {
      if (mode === "register") {
        await authApi.register({ email: String(values.get("email")), password: String(values.get("password")), full_name: String(values.get("fullName")) });
      }
      const response = await authApi.login({ email: String(values.get("email")), password: String(values.get("password")) });
      setSession(response.data.data.access_token, response.data.data.user);
    } catch (requestError) {
      const apiError = requestError as AxiosError<{ error?: string; detail?: string }>;
      setError(apiError.response?.data?.error ?? apiError.response?.data?.detail ?? "We could not complete that request. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return <form onSubmit={submit} className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
    {mode === "register" && <label className="block text-sm font-medium text-slate-700">Name<input name="fullName" required minLength={2} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2" /></label>}
    <label className="block text-sm font-medium text-slate-700">Email<input name="email" type="email" required className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2" /></label>
    <label className="block text-sm font-medium text-slate-700">Password<input name="password" type="password" required minLength={12} className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2" /></label>
    {error && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
    <button disabled={loading} className="w-full rounded-lg bg-indigo-600 px-4 py-2.5 font-semibold text-white disabled:opacity-50">{loading ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</button>
    <button type="button" onClick={() => setMode(mode === "login" ? "register" : "login")} className="w-full text-sm font-medium text-indigo-700">{mode === "login" ? "New here? Create an account" : "Already have an account? Sign in"}</button>
  </form>;
}

