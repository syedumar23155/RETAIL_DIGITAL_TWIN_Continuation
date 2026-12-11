import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useEffect, useState, type FormEvent } from "react";
import { Loader2, User, Lock, AlertCircle, ShieldCheck } from "lucide-react";

import { GlassCard } from "@/components/premium";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/lib/auth";
import { ApiError } from "@/lib/api";

export const Route = createFileRoute("/login")({
  component: LoginPage,
});

function LoginPage() {
  const { login, isAuthenticated, isInitialized } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (isInitialized && isAuthenticated) {
      navigate({ to: "/", replace: true });
    }
  }, [isInitialized, isAuthenticated, navigate]);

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
    <div className="min-h-screen w-full flex items-center justify-center px-4 py-12 bg-background text-foreground antialiased">
      <div className="w-full max-w-sm space-y-6">
        {/* Header Branding */}
        <div className="text-center space-y-2">
          <div className="w-10 h-10 rounded-md bg-teal-800 text-white font-bold text-base grid place-items-center mx-auto shadow-xs">
            RT
          </div>
          <h1 className="text-xl font-bold tracking-tight text-foreground">Retail Digital Twin</h1>
          <p className="text-xs text-muted-foreground">Sign in to the intelligence workspace</p>
        </div>

        {/* Login Form Card */}
        <GlassCard className="p-6 sm:p-7 shadow-sm">
          <form onSubmit={handleSubmit} className="space-y-4" noValidate>
            <div className="space-y-1.5">
              <Label htmlFor="username" className="text-xs font-semibold text-slate-700">
                Username
              </Label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  id="username"
                  name="username"
                  autoComplete="username"
                  autoFocus
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="admin"
                  className="pl-9 h-9 text-xs bg-slate-50 border-border focus:bg-white focus:border-teal-700"
                  disabled={submitting}
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="password" className="text-xs font-semibold text-slate-700">
                Password
              </Label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  id="password"
                  name="password"
                  type="password"
                  autoComplete="current-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="pl-9 h-9 text-xs bg-slate-50 border-border focus:bg-white focus:border-teal-700"
                  disabled={submitting}
                />
              </div>
            </div>

            {error && (
              <div className="flex items-start gap-2 rounded-md border border-rose-200 bg-rose-50 p-2.5 text-xs text-rose-800">
                <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <Button
              type="submit"
              className="w-full h-9 bg-teal-800 text-white text-xs font-semibold hover:bg-teal-900 transition-colors cursor-pointer"
              disabled={submitting || !username || !password}
            >
              {submitting ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin mr-1.5" />
                  Authenticating…
                </>
              ) : (
                <>
                  <ShieldCheck className="w-3.5 h-3.5 mr-1.5" />
                  Sign In
                </>
              )}
            </Button>
          </form>

          <div className="mt-5 pt-3 border-t border-border text-center">
            <p className="text-[11px] text-muted-foreground">
              Default credentials:{" "}
              <span className="font-mono text-slate-800 font-semibold">admin</span>
              {" / "}
              <span className="font-mono text-slate-800 font-semibold">admin123</span>
            </p>
          </div>
        </GlassCard>
      </div>
    </div>
  );
}
