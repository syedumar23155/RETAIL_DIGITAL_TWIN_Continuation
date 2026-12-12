import { cn } from "@/lib/utils";
import type { ReactNode, ComponentType } from "react";
import { Card, Stat, Badge, type BadgeTone } from "@/components/nexora";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";

/** Shared recharts <Tooltip contentStyle={tooltipStyle} /> across all pages. */
export const tooltipStyle = {
  backgroundColor: "var(--card)",
  border: "1px solid var(--border)",
  borderRadius: "10px",
  fontSize: "12px",
  color: "var(--foreground)",
  boxShadow: "0 10px 25px -5px rgb(0 0 0 / 0.35)",
  padding: "8px 12px",
};

export function PageHeader({
  eyebrow,
  title,
  description,
  actions,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-start justify-between gap-4 pb-5 border-b border-border">
      <div className="min-w-0 max-w-3xl">
        {eyebrow && (
          <div className="text-[11px] uppercase tracking-[0.08em] text-[#38BDF8] font-semibold mb-1.5 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-primary" />
            {eyebrow}
          </div>
        )}
        <h1 className="text-2xl md:text-3xl font-bold tracking-[-0.04em] text-foreground">
          {title}
        </h1>
        {description && (
          <p className="mt-1.5 text-sm text-muted-foreground leading-relaxed">{description}</p>
        )}
      </div>
      {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
    </div>
  );
}

/** Flat navy card replacing legacy glassmorphism wrapper so existing routes inherit tokens cleanly. */
export function GlassCard({
  className,
  children,
}: {
  className?: string;
  children: ReactNode;
  glow?: boolean;
}) {
  return <Card className={className}>{children}</Card>;
}

export function StatCard({
  label,
  value,
  delta,
  hint,
  sparkline,
  icon,
  accent = "primary",
}: {
  label: string;
  value: string;
  delta?: number;
  hint?: string;
  sparkline?: number[];
  icon?: ComponentType<{ className?: string }>;
  accent?: "primary" | "violet" | "emerald" | "amber" | "rose";
}) {
  const sparkColorMap: Record<string, string> = {
    primary: "#1F6BFF",
    violet: "#7C5CFF",
    emerald: "#22C55E",
    amber: "#F59E0B",
    rose: "#F43F5E",
  };

  return (
    <Stat
      label={label}
      value={value}
      delta={delta}
      comparison={hint}
      sparkline={sparkline}
      sparkColor={sparkColorMap[accent] ?? "#1F6BFF"}
      icon={icon}
    />
  );
}

export function SectionTitle({
  title,
  subtitle,
  right,
}: {
  title: string;
  subtitle?: string;
  right?: ReactNode;
}) {
  return (
    <div className="flex items-end justify-between gap-4 mb-3">
      <div>
        <h2 className="text-xs font-semibold text-foreground uppercase tracking-[0.08em]">
          {title}
        </h2>
        {subtitle && <p className="text-xs text-muted-foreground mt-0.5">{subtitle}</p>}
      </div>
      {right}
    </div>
  );
}

export function Chip({
  children,
  tone = "default",
  className,
}: {
  children: ReactNode;
  tone?: "default" | "primary" | "violet" | "emerald" | "amber" | "rose";
  className?: string;
}) {
  const toneMap: Record<string, BadgeTone> = {
    default: "default",
    primary: "primary",
    violet: "violet",
    emerald: "success",
    amber: "warning",
    rose: "critical",
  };

  return (
    <Badge tone={toneMap[tone] ?? "default"} className={cn("rounded-md px-2 py-0.5", className)}>
      {children}
    </Badge>
  );
}

export function ProvenanceBadge({
  type,
  className,
}: {
  type: "OBSERVED" | "DERIVED" | "PREDICTED" | "SIMULATED" | "SYNTHETIC" | "ASSUMED";
  className?: string;
}) {
  const definitions: Record<
    typeof type,
    { label: string; explanation: string; tone: BadgeTone }
  > = {
    OBSERVED: {
      label: "Observed",
      explanation: "Empirically present in the source RetailRocket event log.",
      tone: "success",
    },
    DERIVED: {
      label: "Derived",
      explanation: "Computed deterministically from observed data.",
      tone: "violet",
    },
    PREDICTED: {
      label: "Predicted",
      explanation: "Produced by a trained model, not an observed outcome.",
      tone: "primary",
    },
    SIMULATED: {
      label: "Simulated",
      explanation: "Produced by seeded stochastic scenario or policy simulation.",
      tone: "cyan",
    },
    SYNTHETIC: {
      label: "Synthetic",
      explanation: "Hypothetical mobile/store or generated stream data — not real telemetry.",
      tone: "warning",
    },
    ASSUMED: {
      label: "Assumed",
      explanation: "Supplied as a scenario parameter, not learned or causally estimated.",
      tone: "critical",
    },
  };
  const definition = definitions[type];

  return (
    <TooltipProvider delayDuration={300}>
      <Tooltip>
        <TooltipTrigger asChild>
          <span tabIndex={0} aria-label={`${definition.label}: ${definition.explanation}`}>
            <Badge
              tone={definition.tone}
              className={cn(
                "rounded-sm px-1.5 py-0.5 text-[10px] font-semibold tracking-wider uppercase",
                className,
              )}
            >
              {definition.label}
            </Badge>
          </span>
        </TooltipTrigger>
        <TooltipContent side="top" className="max-w-64">
          {definition.explanation}
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
