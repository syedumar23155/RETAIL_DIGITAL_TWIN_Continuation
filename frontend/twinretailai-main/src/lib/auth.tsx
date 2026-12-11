/**
 * Client-side admin auth for the dashboard.
 *
 * The Flask backend (backend/api/auth.py) validates the password and issues a
 * signed token. We keep that token + the admin profile in localStorage so the
 * session survives reloads. Because the app is server-rendered, the stored
 * session can only be read on the client — `isInitialized` stays false until
 * the first client effect runs, and route guards wait for it before deciding
 * whether to redirect.
 */
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import { apiGet, apiPost, ApiError, AUTH_EXPIRED_EVENT } from "./api";

export type AuthUser = {
  username: string;
  role: string;
  name: string;
};

type LoginResponse = { token: string; user: AuthUser };

type AuthState = {
  user: AuthUser | null;
  token: string | null;
  isAuthenticated: boolean;
  /** True once the client has attempted to restore a session from storage. */
  isInitialized: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
};

const TOKEN_KEY = "rdt_auth_token";
const USER_KEY = "rdt_auth_user";

function clearStoredSession(): void {
  try {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  } catch {
    // ignore
  }
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isInitialized, setIsInitialized] = useState(false);

  // Restore and verify a stored session (client only — localStorage is unavailable in SSR).
  useEffect(() => {
    let cancelled = false;

    async function restoreSession() {
      let storedToken: string | null = null;
      let storedUser: string | null = null;
      try {
        storedToken = localStorage.getItem(TOKEN_KEY);
        storedUser = localStorage.getItem(USER_KEY);
      } catch {
        // Corrupt/blocked storage — start logged out rather than crash.
      }

      if (storedToken && storedUser) {
        try {
          const res = await apiGet<{ user: AuthUser }>("/api/auth/me");
          if (!cancelled) {
            setToken(storedToken);
            setUser(res.user);
            try {
              localStorage.setItem(USER_KEY, JSON.stringify(res.user));
            } catch {
              // ignore
            }
          }
        } catch (err) {
          if (err instanceof ApiError && err.status === 401) {
            clearStoredSession();
          } else if (!cancelled) {
            // Backend unreachable — preserve stored session so the dashboard can show its offline banner.
            try {
              setToken(storedToken);
              setUser(JSON.parse(storedUser) as AuthUser);
            } catch {
              // ignore
            }
          }
        }
      }

      if (!cancelled) {
        setIsInitialized(true);
      }
    }

    restoreSession();
    return () => {
      cancelled = true;
    };
  }, []);

  const logout = useCallback(() => {
    clearStoredSession();
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    window.addEventListener(AUTH_EXPIRED_EVENT, logout);
    return () => {
      window.removeEventListener(AUTH_EXPIRED_EVENT, logout);
    };
  }, [logout]);

  const login = useCallback(async (username: string, password: string) => {
    const res = await apiPost<LoginResponse>("/api/auth/login", { username, password });
    try {
      localStorage.setItem(TOKEN_KEY, res.token);
      localStorage.setItem(USER_KEY, JSON.stringify(res.user));
    } catch {
      // Session simply won't persist across reloads if storage is unavailable.
    }
    setToken(res.token);
    setUser(res.user);
  }, []);

  const value = useMemo<AuthState>(
    () => ({
      user,
      token,
      isAuthenticated: Boolean(token),
      isInitialized,
      login,
      logout,
    }),
    [user, token, isInitialized, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an <AuthProvider>");
  }
  return ctx;
}
