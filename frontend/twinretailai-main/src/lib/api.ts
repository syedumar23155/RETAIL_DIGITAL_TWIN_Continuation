/**
 * Typed fetch client for the Flask backend (backend/app.py).
 *
 * Base URL resolution:
 *  - VITE_API_BASE_URL env var if set
 *  - otherwise http://localhost:5000, matching `python -m backend.app`
 */
import type { ZodType } from "zod";

export const API_BASE_URL =
  (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "") ??
  "http://localhost:5000";

const TOKEN_KEY = "rdt_auth_token";
export const AUTH_EXPIRED_EVENT = "rdt:auth-expired";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function handleUnauthorized(path: string, status: number): void {
  if (status === 401 && path !== "/api/auth/login" && typeof window !== "undefined") {
    try {
      localStorage.removeItem(TOKEN_KEY);
    } catch {
      // ignore
    }
    window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT));
  }
}

async function parseErrorMessage(response: Response): Promise<string> {
  try {
    const body = await response.clone().json();
    if (body && typeof body.error === "string") return body.error;
  } catch {
    // response wasn't JSON — fall through to status text
  }
  return `${response.status} ${response.statusText}`;
}

export function getAuthHeaders(): Record<string, string> {
  const headers: Record<string, string> = {
    Accept: "application/json",
  };
  if (typeof window !== "undefined") {
    try {
      const token = localStorage.getItem(TOKEN_KEY);
      if (token) {
        headers["Authorization"] = `Bearer ${token}`;
      }
    } catch {
      // ignore
    }
  }
  return headers;
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "GET",
    headers: getAuthHeaders(),
  });

  if (!response.ok) {
    handleUnauthorized(path, response.status);
    throw new ApiError(await parseErrorMessage(response), response.status);
  }

  return (await response.json()) as T;
}

export async function apiPost<T>(path: string, body?: unknown): Promise<T> {
  const headers = getAuthHeaders();
  headers["Content-Type"] = "application/json";

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (!response.ok) {
    handleUnauthorized(path, response.status);
    throw new ApiError(await parseErrorMessage(response), response.status);
  }

  return (await response.json()) as T;
}

export async function apiGetValidated<T>(path: string, schema: ZodType<T>): Promise<T> {
  const payload: unknown = await apiGet<unknown>(path);
  const parsed = schema.safeParse(payload);
  if (!parsed.success) {
    throw new ApiError(
      `Invalid API contract for ${path}: ${parsed.error.issues
        .slice(0, 3)
        .map((issue) => issue.path.join("."))
        .join(", ")}`,
      422,
    );
  }
  return parsed.data;
}

export async function apiPostValidated<T>(
  path: string,
  body: unknown,
  schema: ZodType<T>,
): Promise<T> {
  const payload: unknown = await apiPost<unknown>(path, body);
  const parsed = schema.safeParse(payload);
  if (!parsed.success) {
    throw new ApiError(
      `Invalid API contract for ${path}: ${parsed.error.issues
        .slice(0, 3)
        .map((issue) => issue.path.join("."))
        .join(", ")}`,
      422,
    );
  }
  return parsed.data;
}
