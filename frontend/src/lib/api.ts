const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

export type ApiResult<T = unknown> = {
  success?: boolean;
  data?: T;
  message?: string;
  detail?: string;
  [key: string]: unknown;
};

async function csrfToken(): Promise<string> {
  const response = await fetch(`${API_URL}/api/v1/auth/csrf/`, {
    credentials: "include",
    cache: "no-store"
  });
  const result = await response.json();
  if (!response.ok || !result.csrf_token) {
    throw new Error(result.message || "دریافت توکن امنیتی ناموفق بود.");
  }
  return result.csrf_token as string;
}

export async function api<T = unknown>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const method = (options.method || "GET").toUpperCase();
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
    headers.set("X-CSRFToken", await csrfToken());
  }
  const response = await fetch(`${API_URL}${path.startsWith("/") ? path : `/${path}`}`, {
    ...options,
    method,
    headers,
    credentials: "include",
    cache: "no-store"
  });
  const contentType = response.headers.get("content-type") || "";
  const result = contentType.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) {
    const message = typeof result === "object" && result
      ? (result.message || result.detail || Object.values(result).flat().join(" "))
      : result;
    throw new Error(String(message || `خطای سرور (${response.status})`));
  }
  return result as T;
}

export function apiUrl(path: string) {
  return `${API_URL}${path.startsWith("/") ? path : `/${path}`}`;
}
