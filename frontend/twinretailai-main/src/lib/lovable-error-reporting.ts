/**
 * Client-side error telemetry hook. This is a no-op/console stub —
 * wire it up to a real telemetry backend (Sentry, PostHog, etc.) when
 * one is available. Kept dependency-free so it never itself throws.
 */
export function reportLovableError(error: unknown, context?: Record<string, unknown>) {
  if (typeof console !== "undefined") {
    console.error("[error-boundary]", error, context);
  }
}
