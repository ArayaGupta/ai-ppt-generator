"use client";

import { useEffect } from "react";
import { AuthPanel } from "@/components/auth-panel";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/lib/auth-store";

export default function Home() {
  const { user, hydrated, setSession, setHydrated, clearSession } = useAuthStore();
  useEffect(() => { authApi.me().then(({ data }) => setSession(useAuthStore.getState().accessToken ?? "", data.data)).catch(() => clearSession()).finally(setHydrated); }, [setSession, setHydrated, clearSession]);
  if (!hydrated) return <main className="grid min-h-screen place-items-center text-slate-600">Loading your workspace…</main>;
  if (user) return <main className="min-h-screen bg-slate-50 p-8"><section className="mx-auto max-w-4xl"><p className="text-sm font-semibold text-indigo-600">AI PRESENTATION STUDIO</p><h1 className="mt-3 text-4xl font-bold tracking-tight text-slate-950">Welcome back, {user.full_name}.</h1><p className="mt-4 max-w-xl text-lg text-slate-600">Your secure workspace is ready. The presentation planning workspace arrives with the next implementation phase.</p><button onClick={() => authApi.logout().finally(clearSession)} className="mt-8 rounded-lg border border-slate-300 bg-white px-4 py-2 font-medium text-slate-800">Sign out</button></section></main>;
  return <main className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-violet-50 p-6"><section className="mx-auto grid min-h-[calc(100vh-3rem)] max-w-5xl items-center gap-12 md:grid-cols-2"><div><p className="text-sm font-bold tracking-[0.2em] text-indigo-600">AI PRESENTATION STUDIO</p><h1 className="mt-5 text-5xl font-bold tracking-tight text-slate-950">Ideas, shaped into compelling presentations.</h1><p className="mt-6 max-w-lg text-lg leading-8 text-slate-600">Plan the story, refine the content, and generate a polished PowerPoint from one intelligent workflow.</p></div><AuthPanel /></section></main>;
}

