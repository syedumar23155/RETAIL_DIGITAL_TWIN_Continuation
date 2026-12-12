import {
  forwardRef,
  useEffect,
  useId,
  useState,
  type ComponentType,
  type InputHTMLAttributes,
  type KeyboardEvent,
  type ReactNode,
} from "react";
import { ArrowDownRight, ArrowUpRight, Eye, EyeOff, Inbox } from "lucide-react";
import { cn } from "@/lib/utils";

/* -------------------------------------------------------------------------- */
/* Card                                                                       */
/* -------------------------------------------------------------------------- */

export interface CardProps {
  children: ReactNode;
  className?: string;
  variant?: "default" | "raised" | "hero";
}

export function Card({ children, className, variant = "default" }: CardProps) {
  return (
    <div
      className={cn(
        "border border-border text-card-foreground transition-colors duration-150",
        "shadow-[var(--card-highlight)]",
        variant === "hero"
          ? "rounded-3xl bg-card"
          : variant === "raised"
            ? "rounded-xl bg-[var(--raised)]"
            : "rounded-xl bg-card",
        className,
      )}
    >
      {children}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Badge                                                                      */
/* -------------------------------------------------------------------------- */

export type BadgeTone =
  | "default"
  | "primary"
  | "violet"
  | "cyan"
  | "live"
  | "success"
  | "warning"
  | "critical";

const BADGE_STYLES: Record<BadgeTone, string> = {
  default: "bg-[var(--raised)] text-muted-foreground border-border",
  primary: "bg-primary/15 text-[#7AA9FF] border-primary/35 dark:text-[#93BCFF]",
  violet: "bg-violet/15 text-[#B49DFF] border-violet/35",
  cyan: "bg-cyan/15 text-[#67D5FF] border-cyan/35",
  live: "bg-[#D4FF3A]/12 text-[#D4FF3A] border-[#D4FF3A]/40",
  success: "bg-emerald/15 text-emerald border-emerald/35",
  warning: "bg-amber/15 text-amber border-amber/35",
  critical: "bg-rose/15 text-rose border-rose/35",
};

export function Badge({
  children,
  tone = "default",
  dot = false,
  pulse = false,
  className,
}: {
  children: ReactNode;
  tone?: BadgeTone;
  dot?: boolean;
  pulse?: boolean;
  className?: string;
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium tracking-wide",
        BADGE_STYLES[tone],
        className,
      )}
    >
      {dot && (
        <span className="relative flex h-2 w-2 shrink-0">
          {pulse && (
            <span
              className={cn(
                "absolute inline-flex h-full w-full rounded-full opacity-75 animate-ping",
                tone === "live"
                  ? "bg-[#D4FF3A]"
                  : tone === "critical"
                    ? "bg-rose"
                    : tone === "warning"
                      ? "bg-amber"
                      : "bg-emerald",
              )}
            />
          )}
          <span
            className={cn(
              "relative inline-flex h-2 w-2 rounded-full",
              tone === "live"
                ? "bg-[#D4FF3A]"
                : tone === "critical"
                  ? "bg-rose"
                  : tone === "warning"
                    ? "bg-amber"
                    : "bg-emerald",
            )}
          />
        </span>
      )}
      {children}
    </span>
  );
}

/* -------------------------------------------------------------------------- */
/* Sparkline                                                                  */
/* -------------------------------------------------------------------------- */

export function Sparkline({
  data,
  color = "#1F6BFF",
  height = 28,
  width = 96,
  className,
}: {
  data: number[];
  color?: string;
  height?: number;
  width?: number;
  className?: string;
}) {
  const gradId = useId();
  if (!data || data.length < 2) {
    return <div style={{ width, height }} className={cn("opacity-25", className)} />;
  }

  const min = Math.min(...data);
  const max = Math.max(...data);
  const span = max - min || 1;
  const padY = 3;
  const usableH = height - padY * 2;

  const points = data.map((val, idx) => {
    const x = (idx / (data.length - 1)) * width;
    const y = padY + usableH - ((val - min) / span) * usableH;
    return [x, y] as const;
  });

  const linePath = points
    .map(([x, y], i) => `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`)
    .join(" ");
  const areaPath = `${linePath} L${width},${height} L0,${height} Z`;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      width={width}
      height={height}
      className={cn("overflow-visible shrink-0", className)}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.28" />
          <stop offset="100%" stopColor={color} stopOpacity="0" />
        </linearGradient>
      </defs>
      <path d={areaPath} fill={`url(#${gradId})`} />
      <path
        d={linePath}
        fill="none"
        stroke={color}
        strokeWidth="1.75"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/* -------------------------------------------------------------------------- */
/* Stat                                                                       */
/* -------------------------------------------------------------------------- */

export function Stat({
  label,
  value,
  unit,
  delta,
  comparison,
  sparkline,
  sparkColor = "#1F6BFF",
  icon: Icon,
  className,
}: {
  label: string;
  value: string;
  unit?: string;
  delta?: number;
  comparison?: string;
  sparkline?: number[];
  sparkColor?: string;
  icon?: ComponentType<{ className?: string }>;
  className?: string;
}) {
  const positive = (delta ?? 0) >= 0;

  return (
    <Card className={cn("p-4 hover:border-primary/40", className)}>
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-medium uppercase tracking-[0.06em] text-muted-foreground">
          {label}
        </span>
        {Icon && (
          <div className="h-7 w-7 rounded-lg border border-border bg-[var(--raised)] grid place-items-center text-muted-foreground shrink-0">
            <Icon className="h-3.5 w-3.5" />
          </div>
        )}
      </div>

      <div className="mt-2.5 flex items-end justify-between gap-3">
        <div className="min-w-0">
          <div className="flex items-baseline gap-1.5">
            <span className="tabular-mono text-2xl font-bold tracking-tight text-foreground">
              {value}
            </span>
            {unit && (
              <span className="tabular-mono text-[11px] font-medium text-muted-foreground">
                {unit}
              </span>
            )}
          </div>
          <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
            {typeof delta === "number" && (
              <span
                className={cn(
                  "tabular-mono inline-flex items-center gap-0.5 rounded-full border px-1.5 py-0.5 text-[10px] font-medium",
                  positive
                    ? "bg-emerald/12 text-emerald border-emerald/30"
                    : "bg-rose/12 text-rose border-rose/30",
                )}
              >
                {positive ? (
                  <ArrowUpRight className="h-3 w-3" />
                ) : (
                  <ArrowDownRight className="h-3 w-3" />
                )}
                {Math.abs(delta).toFixed(1)}%
              </span>
            )}
            {comparison && (
              <span className="text-[11px] text-muted-foreground truncate">{comparison}</span>
            )}
          </div>
        </div>

        {sparkline && sparkline.length > 1 && (
          <Sparkline data={sparkline} color={sparkColor} width={76} height={30} />
        )}
      </div>
    </Card>
  );
}

/* -------------------------------------------------------------------------- */
/* PillInput (48-56px height, password toggle, caps-lock detection)           */
/* -------------------------------------------------------------------------- */

export interface PillInputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, "size"> {
  icon?: ComponentType<{ className?: string }>;
  allowPasswordToggle?: boolean;
  onCapsLockChange?: (capsOn: boolean) => void;
  containerClassName?: string;
}

export const PillInput = forwardRef<HTMLInputElement, PillInputProps>(function PillInput(
  {
    icon: Icon,
    type = "text",
    allowPasswordToggle = false,
    onCapsLockChange,
    onKeyUp,
    onKeyDown,
    className,
    containerClassName,
    disabled,
    ...props
  },
  ref,
) {
  const [revealed, setRevealed] = useState(false);
  const isPassword = type === "password";
  const resolvedType = isPassword && allowPasswordToggle && revealed ? "text" : type;

  function checkCapsLock(e: KeyboardEvent<HTMLInputElement>) {
    if (onCapsLockChange && typeof e.getModifierState === "function") {
      onCapsLockChange(e.getModifierState("CapsLock"));
    }
  }

  return (
    <div
      className={cn(
        "relative flex items-center h-14 rounded-full border border-[#243261] bg-[#0B122A] px-4 transition-all duration-150",
        "focus-within:border-[#1F6BFF] focus-within:ring-2 focus-within:ring-[#1F6BFF]/40",
        disabled && "opacity-55 cursor-not-allowed",
        containerClassName,
      )}
    >
      {Icon && <Icon className="h-4 w-4 text-[#8B96B8] shrink-0 mr-3" aria-hidden="true" />}
      <input
        ref={ref}
        type={resolvedType}
        disabled={disabled}
        onKeyDown={(e) => {
          checkCapsLock(e);
          onKeyDown?.(e);
        }}
        onKeyUp={(e) => {
          checkCapsLock(e);
          onKeyUp?.(e);
        }}
        className={cn(
          "w-full h-full bg-transparent text-sm text-[#EAF0FF] placeholder:text-[#8B96B8]/75",
          "focus:outline-none disabled:cursor-not-allowed",
          className,
        )}
        {...props}
      />
      {isPassword && allowPasswordToggle && (
        <button
          type="button"
          onClick={() => setRevealed((v) => !v)}
          disabled={disabled}
          aria-label={revealed ? "Hide password" : "Show password"}
          className="ml-2 grid h-8 w-8 shrink-0 place-items-center rounded-full text-[#8B96B8] hover:bg-white/5 hover:text-[#EAF0FF] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#1F6BFF]"
        >
          {revealed ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
        </button>
      )}
    </div>
  );
});

/* -------------------------------------------------------------------------- */
/* EmptyState                                                                 */
/* -------------------------------------------------------------------------- */

export function EmptyState({
  icon: Icon = Inbox,
  title,
  message,
  actionLabel,
  onAction,
  className,
}: {
  icon?: ComponentType<{ className?: string }>;
  title: string;
  message: string;
  actionLabel?: string;
  onAction?: () => void;
  className?: string;
}) {
  return (
    <Card className={cn("p-8 text-center flex flex-col items-center justify-center", className)}>
      <div className="h-11 w-11 rounded-xl border border-border bg-[var(--raised)] grid place-items-center text-muted-foreground mb-3">
        <Icon className="h-5 w-5" />
      </div>
      <h3 className="text-sm font-semibold text-foreground">{title}</h3>
      <p className="mt-1 max-w-md text-xs text-muted-foreground leading-relaxed">{message}</p>
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="mt-4 inline-flex items-center justify-center rounded-lg bg-primary px-3.5 py-2 text-xs font-medium text-primary-foreground hover:bg-primary/90 transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        >
          {actionLabel}
        </button>
      )}
    </Card>
  );
}

/* -------------------------------------------------------------------------- */
/* Skeleton & CountUp helpers                                                 */
/* -------------------------------------------------------------------------- */

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn("animate-pulse rounded-lg bg-[var(--raised)] border border-border/60", className)}
      aria-hidden="true"
    />
  );
}

export function SkeletonCard({ lines = 3, className }: { lines?: number; className?: string }) {
  return (
    <Card className={cn("p-4 space-y-3", className)}>
      <Skeleton className="h-3 w-24" />
      <Skeleton className="h-7 w-32" />
      {Array.from({ length: Math.max(0, lines - 2) }).map((_, i) => (
        <Skeleton key={i} className="h-3 w-full" />
      ))}
    </Card>
  );
}

export function useCountUp(target: number, durationMs = 180): number {
  const [display, setDisplay] = useState(target);

  useEffect(() => {
    if (typeof window === "undefined") return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setDisplay(target);
      return;
    }
    const start = performance.now();
    const from = 0;
    let frame = 0;
    function tick(now: number) {
      const progress = Math.min(1, (now - start) / durationMs);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplay(from + (target - from) * eased);
      if (progress < 1) {
        frame = requestAnimationFrame(tick);
      }
    }
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [target, durationMs]);

  return display;
}
