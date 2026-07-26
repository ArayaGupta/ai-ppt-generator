"use client";

import axios, { AxiosError, type InternalAxiosRequestConfig } from "axios";
import { useAuthStore } from "./auth-store";
import type { ApiResponse, TokenResponse, User } from "./types";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export const api = axios.create({ baseURL: apiUrl, withCredentials: true, headers: { "Content-Type": "application/json" } });

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().accessToken;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshPromise: Promise<string> | null = null;

async function refreshAccessToken(): Promise<string> {
  if (!refreshPromise) {
    refreshPromise = api.post<ApiResponse<TokenResponse>>("/auth/refresh").then(({ data }) => {
      useAuthStore.getState().setSession(data.data.access_token, data.data.user);
      return data.data.access_token;
    }).finally(() => { refreshPromise = null; });
  }
  return refreshPromise;
}

api.interceptors.response.use((response) => response, async (error: AxiosError) => {
  const request = error.config as (InternalAxiosRequestConfig & { _retried?: boolean }) | undefined;
  if (error.response?.status === 401 && request && !request._retried && !request.url?.includes("/auth/refresh")) {
    request._retried = true;
    try {
      request.headers.Authorization = `Bearer ${await refreshAccessToken()}`;
      return api(request);
    } catch {
      useAuthStore.getState().clearSession();
    }
  }
  return Promise.reject(error);
});

export const authApi = {
  register: (payload: { email: string; password: string; full_name: string }) => api.post<ApiResponse<User>>("/auth/register", payload),
  login: (payload: { email: string; password: string }) => api.post<ApiResponse<TokenResponse>>("/auth/login", payload),
  logout: () => api.post("/auth/logout"),
  me: () => api.get<ApiResponse<User>>("/users/me"),
};

