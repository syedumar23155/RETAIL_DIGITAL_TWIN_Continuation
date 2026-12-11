import { cn } from "@/lib/utils";
import type { ReactNode, ComponentType } from "react";
import { ArrowUpRight, ArrowDownRight } from "lucide-react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";

/** Shared recharts <Tooltip contentStyle={tooltipStyle} /> across all pages. */
export const tooltipStyle = {
  backgroundColor: "#ffffff",
  border: "1px solid #e2e8f0",
  borderRadius: "6px",
  fontSize: "12px",
  color: "#0f172a",
  boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.08), 0 2px 4px -2px rgb(0 0 0 / 0.04)",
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
    <div className="flex flex-wrap items-start justify-between gap-4 pb-6 border-b border-border">
      <div className="min-w-0 max-w-3xl">
        {eyebrow && (
          <div className="text-[11px] uppercase tracking-wider text-primary font-semibold mb-1.5 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-primary" />
            {eyebrow}
          </div>
        )}
        <h1 className="text-2xl md:text-3xl font-semibold tracking-tight text-foreground">
          {title}
        </h1>
        {description && (
          <p className="mt-2 text-sm text-muted-foreground leading-relaxed">{description}</p>
        )}
      </div>
      {actions && <div className="flex items-center gap-2 shrink-0">{actions}</div>}
    </div>
  );
}

export function GlassCard({
  className,
  children,
}: {
  className?: string;
  children: ReactNode;
  glow?: boolean;
}) {
  return (
    <div
      className={cn(
        "rounded-lg border border-border bg-card text-card-foreground shadow-xs transition-colors",
        className,
      )}
    >
      {children}
    </div>
  );
}

export function StatCard({
  label,
  value,
  delta,
  hint,
  icon: Icon,
  accent = "primary",
}: {
  label: string;
  value: string;
  delta?: number;
  hint?: string;
  icon?: ComponentType<{ className?: string }>;
  accent?: "primary" | "violet" | "emerald" | "amber" | "rose";
}) {
  const iconToneMap: Record<string, string> = {
    primary: "text-primary bg-primary/10 border-primary/20",
    violet: "text-violet bg-violet/10 border-violet/20",
    emerald: "text-emerald bg-emerald/10 border-emerald/20",
    amber: "text-amber bg-amber/10 border-amber/20",
    rose: "text-rose bg-rose/10 border-rose/20",
  };
  const positive = (delta ?? 0) >= 0;

  return (
    <GlassCard className="p-4 sm:p-5 hover:border-slate-300">
      <div className="flex items-start justify-between gap-2">
        <div className="text-xs font-medium text-muted-foreground tracking-wide uppercase">
          {label}
        </div>
        {Icon && (
          <div
            className={cn(
              "w-8 h-8 rounded-md grid place-items-center border shrink-0",
              iconToneMap[accent] || iconToneMap.primary,
            )}
          >
            <Icon className="w-4 h-4" />
          </div>
        )}
      </div>
      <div className="mt-2 flex items-baseline gap-2">
        <div className="text-2xl sm:text-3xl font-semibold tracking-tight font-display tabular-nums text-foreground">
          {value}
        </div>
        {typeof delta === "number" && (
          <span
            className={cn(
              "inline-flex items-center gap-0.5 text-xs font-medium px-1.5 py-0.5 rounded",
              positive ? "text-emerald-700 bg-emerald-50" : "text-rose-700 bg-rose-50",
            )}
          >
            {positive ? (
              <ArrowUpRight className="w-3.5 h-3.5" />
            ) : (
              <ArrowDownRight className="w-3.5 h-3.5" />
            )}
            {Math.abs(delta).toFixed(1)}%
          </span>
        )}
      </div>
      {hint && <div className="mt-1 text-xs text-muted-foreground">{hint}</div>}
    </GlassCard>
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
        <h2 className="text-sm font-semibold tracking-tight text-foreground uppercase tracking-wider">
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
  const map: Record<string, string> = {
    default: "bg-slate-100 text-slate-700 border-slate-200",
    primary: "bg-teal-50 text-teal-800 border-teal-200",
    violet: "bg-purple-50 text-purple-800 border-purple-200",
    emerald: "bg-emerald-50 text-emerald-800 border-emerald-200",
    amber: "bg-amber-50 text-amber-800 border-amber-200",
    rose: "bg-rose-50 text-rose-800 border-rose-200",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-medium border",
        map[tone] || map.default,
        className,
      )}
    >
      {children}
    </span>
  );
}

export function ProvenanceBadge({
  type,
  className,
}: {
  type: "OBSERVED" | "DERIVED" | "PREDICTED" | "SIMULATED" | "SYNTHETIC" | "ASSUMED";
  className?: string;
}) {
  const definitions: Record<typeof type, { label: string; explanation: string; classes: string }> =
    {
      OBSERVED: {
        label: "Observed",
        explanation: "Empirically present in the source event/data set.",
        classes: "bg-emerald-50 text-emerald-800 border-emerald-200",
      },
      DERIVED: {
        label: "Derived",
        explanation: "Calculated from observed data.",
        classes: "bg-violet-50 text-violet-800 border-violet-200",
      },
      PREDICTED: {
        label: "Predicted",
        explanation: "Produced by a trained model, not an observed outcome.",
        classes: "bg-blue-50 text-blue-800 border-blue-200",
      },
      SIMULATED: {
        label: "Simulated",
        explanation: "Produced by stochastic scenario or policy simulation.",
        classes: "bg-teal-50 text-teal-800 border-teal-200",
      },
      SYNTHETIC: {
        label: "Synthetic",
        explanation: "Hypothetical mobile/store or generated stream data.",
        classes: "bg-amber-50 text-amber-800 border-amber-200",
      },
      ASSUMED: {
        label: "Assumed",
        explanation: "Supplied as a scenario parameter, not learned or estimated.",
        classes: "bg-rose-50 text-rose-800 border-rose-200",
      },
    };
  const definition = definitions[type];

  return (
    <TooltipProvider delayDuration={300}>
      <Tooltip>
        <TooltipTrigger asChild>
          <span
            className={cn(
              "inline-flex items-center px-1.5 py-0.5 rounded-sm text-[10px] font-semibold tracking-wider border",
              definition.classes,
              className,
            )}
            tabIndex={0}
            aria-label={`${definition.label}: ${definition.explanation}`}
          >
            {definition.label}
          </span>
        </TooltipTrigger>
        <TooltipContent side="top" className="max-w-64">
          {definition.explanation}
        </TooltipContent>
      </Tooltip>
    </TooltipProvider>
  );
}
