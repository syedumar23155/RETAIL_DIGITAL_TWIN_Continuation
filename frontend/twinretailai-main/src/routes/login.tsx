import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useEffect, useState, type FormEvent } from "react";
import { AlertCircle, Loader2, Lock, User } from "lucide-react";

import { Badge, PillInput } from "@/components/nexora";
import { JourneyNetworkBackground } from "@/components/login/journey-network-bg";
import { LoginMarqueeCards } from "@/components/login/login-marquee-cards";
import { useAuth } from "@/lib/auth";
import { ApiError, apiGet } from "@/lib/api";

export const Route = createFileRoute("/login")({
  component: LoginPage,
});

function NexoraMark() {
  return (
    <svg
      width="28"
      height="28"
      viewBox="0 0 28 28"
      fill="none"
      aria-hidden="true"
      className="shrink-0"
    >
      <rect width="28" height="28" rx="8" fill="#0F1733" stroke="#26386B" />
      <path
        d="M8.5 19.5V8.5L14 15.2L19.5 8.5V19.5"
        stroke="#38BDF8"
        strokeWidth="2.1"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="19.5" cy="8.5" r="2" fill="#D4FF3A" />
    </svg>
  );
}

function LoginPage() {
  const { login, isAuthenticated, isInitialized } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [capsLockOn, setCapsLockOn] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [apiHealth, setApiHealth] = useState<"checking" | "online" | "offline">("checking");

  useEffect(() => {
    if (isInitialized && isAuthenticated) {
      navigate({ to: "/", replace: true });
    }
  }, [isInitialized, isAuthenticated, navigate]);

  useEffect(() => {
    let cancelled = false;
    async function checkHealth() {
      try {
        const res = await apiGet<{ status?: string }>("/api/health");
        if (!cancelled) {
          setApiHealth(res?.status === "ok" ? "online" : "offline");
        }
      } catch {
        if (!cancelled) setApiHealth("offline");
      }
    }
    void checkHealth();
    return () => {
      cancelled = true;
    };
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(username.trim(), password);
      navigate({ to: "/", replace: true });
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.status === 401 ? "Invalid username or password." : err.message);
      } else {
        setError(
          "Could not reach the server. Confirm python -m backend.app is running on port 5000.",
        );
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="dark relative min-h-screen w-full overflow-hidden bg-[#050816] text-[#EAF0FF] flex flex-col justify-between antialiased">
      {/* Radial blue/violet glows behind center */}
      <div
        className="pointer-events-none absolute inset-0"
        aria-hidden="true"
        style={{
          background:
            "radial-gradient(62% 48% at 50% 42%, rgba(31, 107, 255, 0.22) 0%, rgba(124, 92, 255, 0.14) 42%, rgba(5, 8, 22, 0) 76%)",
        }}
      />

      {/* Tilted 3D animated customer-journey network */}
      <JourneyNetworkBackground />

      {/* Top Bar */}
      <header className="relative z-10 mx-auto flex w-full max-w-[1360px] items-center justify-between px-5 sm:px-8 pt-6">
        <div className="flex items-center gap-2.5">
          <NexoraMark />
          <div className="flex items-baseline gap-2">
            <span className="text-sm font-bold tracking-tight text-[#EAF0FF]">NEXORA AI</span>
            <span className="hidden sm:inline text-[11px] font-medium text-[#8B96B8]">
              Customer Digital Twin
            </span>
          </div>
        </div>

        <div>
          {apiHealth === "online" && (
            <Badge tone="live" dot pulse>
              All systems operational
            </Badge>
          )}
          {apiHealth === "offline" && (
            <Badge tone="critical" dot>
              API offline
            </Badge>
          )}
          {apiHealth === "checking" && (
            <Badge tone="default" dot>
              Checking API…
            </Badge>
          )}
        </div>
      </header>

      {/* Centered Hero + Gradient-Bordered Pill Login Group */}
      <main className="relative z-10 mx-auto flex w-full max-w-[920px] flex-col items-center px-5 py-10 sm:py-12 text-center">
        <h1 className="text-[clamp(44px,6.4vw,88px)] font-extrabold tracking-[-0.04em] leading-[1.0] text-[#EAF0FF]">
          Every shopper,
          <br />
          <span className="brand-gradient-text">mirrored in real time.</span>
        </h1>

        <p className="mt-5 max-w-[540px] text-base sm:text-[18px] leading-relaxed text-[#8B96B8]">
          Leakage-free purchase scoring, split-conformal uncertainty, and sessionized Markov
          journeys over 2.75M retail clickstream events.
        </p>

        {/* Gradient-bordered pill container */}
        <form onSubmit={handleSubmit} className="mt-9 w-full max-w-[580px]" noValidate>
          <div className="brand-gradient-border rounded-[28px] sm:rounded-full p-[2px] shadow-[0_18px_50px_-16px_rgba(31,107,255,0.45)]">
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 rounded-[26px] sm:rounded-full bg-[#070D21] p-2">
              <div className="flex-1 min-w-0">
                <label htmlFor="username" className="sr-only">
                  Username
                </label>
                <PillInput
                  id="username"
                  name="username"
                  icon={User}
                  autoComplete="username"
                  autoFocus
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="Username"
                  disabled={submitting}
                />
              </div>

              <div className="flex-1 min-w-0">
                <label htmlFor="password" className="sr-only">
                  Password
                </label>
                <PillInput
                  id="password"
                  name="password"
                  type="password"
                  icon={Lock}
                  allowPasswordToggle
                  onCapsLockChange={setCapsLockOn}
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Password"
                  disabled={submitting}
                />
              </div>

              <button
                type="submit"
                disabled={submitting || !username.trim() || !password}
                className="h-14 shrink-0 rounded-full bg-[#1F6BFF] px-7 text-sm font-semibold text-white transition-colors duration-150 hover:bg-[#1959D6] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#38BDF8] focus-visible:ring-offset-2 focus-visible:ring-offset-[#070D21] disabled:cursor-not-allowed disabled:opacity-50 inline-flex items-center justify-center gap-2 cursor-pointer"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span>Signing in…</span>
                  </>
                ) : (
                  <span>Sign in</span>
                )}
              </button>
            </div>
          </div>

          {/* Feedback states: caps lock + inline error + demo credentials */}
          <div className="mt-3 min-h-[24px] flex flex-col items-center gap-2">
            {capsLockOn && (
              <div className="inline-flex items-center gap-1.5 rounded-full border border-amber/40 bg-amber/12 px-3 py-1 text-[11px] font-medium text-amber">
                Caps Lock is on
              </div>
            )}

            {error && (
              <div
                role="alert"
                className="inline-flex items-center gap-2 rounded-full border border-rose/40 bg-rose/12 px-4 py-1.5 text-xs text-rose"
              >
                <AlertCircle className="h-3.5 w-3.5 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <p className="text-[11px] text-[#8B96B8]">
              Demo credentials:{" "}
              <span className="tabular-mono text-[#EAF0FF] font-medium">admin</span>
              {" / "}
              <span className="tabular-mono text-[#EAF0FF] font-medium">admin123</span>
            </p>
          </div>
        </form>
      </main>

      {/* Cropped Floating Preview Cards */}
      <footer className="relative z-10 w-full">
        <LoginMarqueeCards />
      </footer>
    </div>
  );
}
