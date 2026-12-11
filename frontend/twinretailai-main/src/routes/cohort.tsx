import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import {
  GlassCard,
  PageHeader,
  SectionTitle,
  StatCard,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import {
  useCohortOptions,
  useCohort,
  type CohortFilters,
  type CohortDistRow,
} from "@/hooks/use-cohort";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";
import {
  RotateCcw,
  Users,
  Gauge,
  BadgeCheck,
  ShoppingBag,
  ArrowUpRight,
  Loader2,
  SlidersHorizontal,
} from "lucide-react";

export const Route = createFileRoute("/cohort")({
  component: CohortExplorer,
});

type Tone = "primary" | "violet" | "emerald" | "amber" | "rose" | "default";

const SEGMENT_TONE: Record<string, Tone> = {
  "Power Buyer": "emerald",
  Buyer: "primary",
  "Engaged Browser": "violet",
  "Window Shopper": "amber",
  "Passive Visitor": "rose",
};

const CLV_TONE: Record<string, Tone> = {
  PREMIUM: "emerald",
  HIGH: "primary",
  MEDIUM: "amber",
  LOW: "rose",
};

const BEHAVIOR_TONE: Record<string, Tone> = {
  LOYAL: "emerald",
  RESEARCHER: "primary",
  IMPULSE: "violet",
  EXPLORER: "amber",
  CASUAL: "rose",
};

const BAR_COLOR: Record<Tone, string> = {
  primary: "#0f766e",
  violet: "#7c3aed",
  emerald: "#059669",
  amber: "#d97706",
  rose: "#dc2626",
  default: "#64748b",
};

const DEFAULT_FILTERS: CohortFilters = {
  segment: "all",
  clvTier: "all",
  behavior: "all",
  minProb: 0,
  maxProb: 1,
};

function useDebounced<T>(value: T, ms = 250): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return debounced;
}

function fmt(n: number) {
  return n.toLocaleString();
}

function CohortExplorer() {
  const options = useCohortOptions();
  const [filters, setFilters] = useState<CohortFilters>(DEFAULT_FILTERS);
  const committed = useDebounced(filters, 250);
  const q = useCohort(committed);
  const data = q.data;

  const set = (patch: Partial<CohortFilters>) => setFilters((f) => ({ ...f, ...patch }));
  const isDirty =
    filters.segment !== "all" ||
    filters.clvTier !== "all" ||
    filters.behavior !== "all" ||
    filters.minProb !== 0 ||
    filters.maxProb !== 1;

  const minPct = Math.round(filters.minProb * 100);
  const maxPct = Math.round(filters.maxProb * 100);
  const updating = q.isFetching && !q.isLoading;

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="Cohort Intelligence Explorer"
        title="Slice & Filter Customer Digital Twin Cohorts"
        description="Multi-dimensional filtering across 1,407,580 customer twins using behavioral segments, heuristic CLV tiers, behavioral taxonomy, and calibrated XGBoost purchase intent probabilities."
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="DERIVED" />
            <button
              onClick={() => setFilters(DEFAULT_FILTERS)}
              disabled={!isDirty}
              className="px-3 py-1.5 rounded-md border border-border bg-card text-xs font-medium hover:bg-slate-100 disabled:opacity-40 transition-colors inline-flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Reset Filters</span>
            </button>
          </div>
        }
      />

      {/* Filter Controls Panel */}
      <GlassCard className="p-5">
        <div className="flex items-center justify-between pb-3 mb-4 border-b border-border">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-700">
            <SlidersHorizontal className="w-4 h-4 text-teal-700" />
            <span>Interactive Cohort Filters</span>
            {updating && <Loader2 className="w-3.5 h-3.5 text-teal-700 animate-spin ml-2" />}
          </div>
          {isDirty && (
            <span className="text-xs text-teal-800 bg-teal-50 border border-teal-200 px-2 py-0.5 rounded font-medium">
              Filtered subset active
            </span>
          )}
        </div>

        <div className="space-y-4">
          <PillGroup
            label="Customer Behavioral Segment"
            value={filters.segment}
            options={options.data?.segments ?? []}
            allCount={options.data?.population}
            onSelect={(v) => set({ segment: v })}
          />
          <PillGroup
            label="Heuristic Lifetime Value (CLV Tier)"
            value={filters.clvTier}
            options={options.data?.clvTiers ?? []}
            allCount={options.data?.population}
            onSelect={(v) => set({ clvTier: v })}
          />
          <PillGroup
            label="Behavioral Shopping Archetype"
            value={filters.behavior}
            options={options.data?.behaviors ?? []}
            allCount={options.data?.population}
            onSelect={(v) => set({ behavior: v })}
          />

          {/* Model Probability Range Sliders */}
          <div className="pt-2 border-t border-border/60">
            <div className="flex items-center justify-between mb-2">
              <span className="text-[11px] uppercase font-semibold tracking-wider text-muted-foreground">
                Calibrated Model Probability Filter P(Buy)
              </span>
              <span className="font-mono text-xs font-bold text-slate-900 bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
                {minPct}% – {maxPct}%
              </span>
            </div>
            <div className="grid sm:grid-cols-2 gap-4">
              <div className="p-3 rounded-md bg-slate-50 border border-border">
                <div className="flex items-center justify-between text-xs mb-1.5 text-slate-600 font-medium">
                  <span>Minimum Threshold</span>
                  <span className="font-mono font-bold text-slate-900">{minPct}%</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={100}
                  step={1}
                  value={minPct}
                  onChange={(e) => set({ minProb: Math.min(Number(e.target.value), maxPct) / 100 })}
                  aria-label="Minimum probability"
                  className="w-full accent-teal-700 cursor-pointer"
                />
              </div>
              <div className="p-3 rounded-md bg-slate-50 border border-border">
                <div className="flex items-center justify-between text-xs mb-1.5 text-slate-600 font-medium">
                  <span>Maximum Threshold</span>
                  <span className="font-mono font-bold text-slate-900">{maxPct}%</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={100}
                  step={1}
                  value={maxPct}
                  onChange={(e) => set({ maxProb: Math.max(Number(e.target.value), minPct) / 100 })}
                  aria-label="Maximum probability"
                  className="w-full accent-teal-700 cursor-pointer"
                />
              </div>
            </div>
          </div>
        </div>
      </GlassCard>

      {/* Cohort Results */}
      {q.isError ? (
        <GlassCard className="p-6 border-rose-200 bg-rose-50/50 text-center">
          <div className="text-sm font-semibold text-rose-900">Cohort query failed</div>
          <div className="text-xs text-rose-700 mt-1">Verify backend database connection.</div>
        </GlassCard>
      ) : !data ? (
        <GlassCard className="p-10 flex items-center justify-center gap-3 text-muted-foreground text-xs">
          <Loader2 className="w-4 h-4 animate-spin text-teal-700" />
          <span>Computing cohort analytics in DuckDB…</span>
        </GlassCard>
      ) : data.cohortSize === 0 ? (
        <GlassCard className="p-12 text-center">
          <Users className="w-8 h-8 text-muted-foreground mx-auto mb-2 opacity-50" />
          <div className="text-sm font-semibold text-foreground">
            Zero customer twins match this filter combination
          </div>
          <div className="text-xs text-muted-foreground mt-1 max-w-md mx-auto">
            The selected combination of segment, CLV tier, and probability range does not contain
            any historical visitors. Reset or loosen the filters to evaluate a larger cohort.
          </div>
          <button
            onClick={() => setFilters(DEFAULT_FILTERS)}
            className="mt-4 px-3 py-1.5 rounded bg-teal-800 text-white text-xs font-medium hover:bg-teal-900"
          >
            Reset to full population
          </button>
        </GlassCard>
      ) : (
        <div className={`space-y-6 ${updating ? "opacity-75 transition-opacity" : ""}`}>
          {/* Headline Stats Strip */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
            <StatCard
              label="Filtered Cohort Size"
              value={fmt(data.cohortSize)}
              hint={`${data.cohortPct}% of ${fmt(data.population)} total twins`}
              icon={Users}
              accent="primary"
            />
            <StatCard
              label="Mean Calibrated P(Buy)"
              value={`${(data.summary!.avgBuyProbability * 100).toFixed(2)}%`}
              hint={`Cohort median: ${(data.summary!.medianBuyProbability * 100).toFixed(2)}%`}
              icon={Gauge}
              accent="violet"
            />
            <StatCard
              label="Predicted Buyers"
              value={fmt(data.summary!.predictedBuyers)}
              hint={`${data.summary!.predictedBuyerRate}% of cohort (threshold 21.35%)`}
              icon={BadgeCheck}
              accent="emerald"
            />
            <StatCard
              label="Observed Buyers"
              value={fmt(data.summary!.actualBuyers)}
              hint={`${data.summary!.actualBuyerRate}% · ${fmt(data.summary!.totalPurchases)} purchases`}
              icon={ShoppingBag}
              accent="amber"
            />
          </div>

          {/* Interaction Means */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <div className="p-3.5 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                Avg Page Views
              </span>
              <div className="text-xl font-bold font-mono text-slate-800 mt-0.5">
                {fmt(data.summary!.avgViews)}
              </div>
            </div>
            <div className="p-3.5 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                Avg Cart Additions
              </span>
              <div className="text-xl font-bold font-mono text-slate-800 mt-0.5">
                {data.summary!.avgCarts.toFixed(2)}
              </div>
            </div>
            <div className="p-3.5 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                Avg Transactions
              </span>
              <div className="text-xl font-bold font-mono text-emerald-700 mt-0.5">
                {data.summary!.avgPurchases.toFixed(3)}
              </div>
            </div>
            <div className="p-3.5 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                View-to-Cart Ratio
              </span>
              <div className="text-xl font-bold font-mono text-slate-800 mt-0.5">
                {data.summary!.avgViewToCart.toFixed(1)}%
              </div>
            </div>
          </div>

          {/* Model Score Histogram */}
          <GlassCard className="p-5">
            <SectionTitle
              title="Cohort Purchase Probability Distribution"
              subtitle={`Frequency distribution of model scores across the ${fmt(data.cohortSize)} twins in this cohort`}
            />
            <div className="h-[220px] mt-2">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={data.probHistogram}
                  margin={{ top: 8, right: 8, left: -10, bottom: 0 }}
                >
                  <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" vertical={false} />
                  <XAxis
                    dataKey="label"
                    stroke="#94a3b8"
                    fontSize={10}
                    tickLine={false}
                    axisLine={{ stroke: "#e2e8f0" }}
                  />
                  <YAxis
                    stroke="#94a3b8"
                    fontSize={10}
                    tickLine={false}
                    axisLine={{ stroke: "#e2e8f0" }}
                    allowDecimals={false}
                    tickFormatter={(v) => (v >= 1000 ? `${(v / 1000).toFixed(0)}k` : v)}
                  />
                  <Tooltip contentStyle={tooltipStyle} />
                  <Bar dataKey="count" name="Customers" fill="#0f766e" radius={[2, 2, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </GlassCard>

          {/* Category Distributions */}
          <div className="grid md:grid-cols-3 gap-5">
            <DistCard title="Cohort by Segment" rows={data.bySegment} toneMap={SEGMENT_TONE} />
            <DistCard title="Cohort by CLV Tier" rows={data.byClvTier} toneMap={CLV_TONE} />
            <DistCard title="Cohort by Archetype" rows={data.byBehavior} toneMap={BEHAVIOR_TONE} />
          </div>

          {/* High Intent Sample Customers */}
          <GlassCard className="p-5">
            <SectionTitle
              title="Representative High-Intent Customer Twins (Sample)"
              subtitle="Real customer twins from this cohort ranked by calibrated purchase probability. Click any visitor to open their complete digital twin dossier."
            />
            <div className="overflow-x-auto mt-3">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-border text-muted-foreground">
                    <th className="text-left font-semibold py-2">Customer ID</th>
                    <th className="text-left font-semibold py-2">Segment</th>
                    <th className="text-left font-semibold py-2">CLV Tier</th>
                    <th className="text-left font-semibold py-2">Archetype</th>
                    <th className="text-right font-semibold py-2">Calibrated P(Buy)</th>
                    <th className="text-right font-semibold py-2">Views</th>
                    <th className="text-right font-semibold py-2">Carts</th>
                    <th className="text-right font-semibold py-2">Purchases</th>
                    <th className="py-2 text-right">Inspect</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/60">
                  {data.sample.map((r) => (
                    <tr key={r.rawId} className="hover:bg-slate-50/80 transition-colors group">
                      <td className="py-2.5">
                        <Link
                          to="/twin"
                          search={{ id: r.rawId }}
                          className="font-mono font-semibold text-teal-800 hover:underline flex items-center gap-1"
                        >
                          {r.visitorId}
                        </Link>
                      </td>
                      <td className="py-2.5">
                        <Chip tone={SEGMENT_TONE[r.segment] ?? "default"}>{r.segment}</Chip>
                      </td>
                      <td className="py-2.5 text-slate-600 font-medium">{r.clvTier}</td>
                      <td className="py-2.5 text-slate-600 font-medium">{r.behavior}</td>
                      <td className="py-2.5 text-right font-mono font-bold text-slate-900">
                        {(r.buyProbability * 100).toFixed(2)}%
                      </td>
                      <td className="py-2.5 text-right font-mono text-slate-600">{fmt(r.views)}</td>
                      <td className="py-2.5 text-right font-mono text-slate-600">{fmt(r.carts)}</td>
                      <td className="py-2.5 text-right font-mono font-semibold text-emerald-700">
                        {fmt(r.purchases)}
                      </td>
                      <td className="py-2.5 text-right">
                        <Link
                          to="/twin"
                          search={{ id: r.rawId }}
                          className="p-1 rounded text-muted-foreground hover:text-teal-800 inline-flex"
                          title="Open in Digital Twin Explorer"
                          aria-label={`Open twin ${r.visitorId}`}
                        >
                          <ArrowUpRight className="w-4 h-4" />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </GlassCard>
        </div>
      )}
    </div>
  );
}

function PillGroup({
  label,
  value,
  options,
  allCount,
  onSelect,
}: {
  label: string;
  value: string;
  options: { label: string; count: number }[];
  allCount?: number;
  onSelect: (v: string) => void;
}) {
  return (
    <div>
      <div className="text-[11px] uppercase font-semibold tracking-wider text-muted-foreground mb-1.5">
        {label}
      </div>
      <div className="flex flex-wrap gap-1.5">
        <button
          onClick={() => onSelect("all")}
          className={`px-2.5 py-1 rounded text-xs font-medium border transition-colors ${
            value === "all"
              ? "bg-teal-800 text-white border-teal-800 shadow-2xs"
              : "bg-slate-50 text-slate-700 border-border hover:bg-slate-100"
          }`}
        >
          All{" "}
          {allCount != null && (
            <span className="opacity-70 font-mono text-[11px]">({allCount.toLocaleString()})</span>
          )}
        </button>
        {options.map((o) => (
          <button
            key={o.label}
            onClick={() => onSelect(value === o.label ? "all" : o.label)}
            className={`px-2.5 py-1 rounded text-xs font-medium border transition-colors ${
              value === o.label
                ? "bg-teal-800 text-white border-teal-800 shadow-2xs"
                : "bg-slate-50 text-slate-700 border-border hover:bg-slate-100"
            }`}
          >
            {o.label}{" "}
            <span className="opacity-70 font-mono text-[11px]">({o.count.toLocaleString()})</span>
          </button>
        ))}
      </div>
    </div>
  );
}

function DistCard({
  title,
  rows,
  toneMap,
}: {
  title: string;
  rows: CohortDistRow[];
  toneMap: Record<string, Tone>;
}) {
  const max = Math.max(1, ...rows.map((r) => r.pct));
  return (
    <GlassCard className="p-4 sm:p-5">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-700 mb-3">
        {title}
      </h3>
      {rows.length === 0 ? (
        <div className="text-xs text-muted-foreground">No records in this cohort.</div>
      ) : (
        <div className="space-y-2.5">
          {rows.map((r) => {
            const tone = toneMap[r.label] ?? "default";
            const barFill = BAR_COLOR[tone] || BAR_COLOR.default;
            return (
              <div key={r.label}>
                <div className="flex items-center justify-between text-xs mb-1">
                  <span className="font-medium text-slate-800 truncate">{r.label}</span>
                  <span className="font-mono text-muted-foreground text-[11px]">
                    {r.count.toLocaleString()} · {r.pct}%
                  </span>
                </div>
                <div className="h-1.5 rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${Math.max(2, (r.pct / max) * 100)}%`,
                      backgroundColor: barFill,
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </GlassCard>
  );
}
