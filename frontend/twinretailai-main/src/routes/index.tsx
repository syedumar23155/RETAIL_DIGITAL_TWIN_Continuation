import { createFileRoute, Link } from "@tanstack/react-router";
import { useState } from "react";
import {
  Users,
  Crown,
  ShoppingBag,
  Sparkles,
  TrendingUp,
  Activity,
  AlertTriangle,
  Flame,
  Loader2,
  Calendar,
  Layers,
  ArrowUpRight,
} from "lucide-react";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  FunnelChart,
  Funnel,
  LabelList,
} from "recharts";
import {
  GlassCard,
  PageHeader,
  StatCard,
  SectionTitle,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import { useOverview } from "@/hooks/use-overview";
import { useResearch } from "@/hooks/use-research";

export const Route = createFileRoute("/")({
  component: ExecutiveOverview,
});

function LegendDot({ color, label }: { color: string; label: string }) {
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-muted-foreground">
      <span className="w-2.5 h-2.5 rounded-sm" style={{ backgroundColor: color }} />
      {label}
    </span>
  );
}

function ExecutiveOverview() {
  const { data, isLoading, isError, error } = useOverview();
  const { data: research } = useResearch();
  const [activityMetric, setActivityMetric] = useState<"all" | "views" | "carts" | "purchases">(
    "all",
  );

  if (isLoading) {
    return (
      <div className="px-4 sm:px-8 py-8 max-w-[1500px] mx-auto flex items-center justify-center min-h-[400px] text-muted-foreground gap-3">
        <Loader2 className="w-5 h-5 animate-spin text-primary" />
        <span className="text-sm">Loading historical analytics from DuckDB engine…</span>
      </div>
    );
  }

  if (isError || !data) {
    return (
      <div className="px-4 sm:px-8 py-8 max-w-[1500px] mx-auto">
        <GlassCard className="p-6 border-rose-200 bg-rose-50/50">
          <div className="text-rose-900 font-semibold text-sm">
            Could not reach the analytical backend.
          </div>
          <div className="text-xs text-rose-700 mt-1">
            {error instanceof Error ? error.message : "Service unavailable"} — verify that{" "}
            <code className="px-1.5 py-0.5 rounded bg-white font-mono text-[11px] border border-rose-200">
              python -m backend.app
            </code>{" "}
            is running on port 5000.
          </div>
        </GlassCard>
      </div>
    );
  }

  const {
    kpis,
    dailyActivity,
    funnel,
    segments,
    buyProbabilityHistogram,
    insights,
    abandonedHighIntent,
    trendingItems,
    segmentClvMatrix,
  } = data;

  const maxMatrixValue = Math.max(...segmentClvMatrix.values.flat(), 1);
  const topSegment = segments.length
    ? segments.reduce((largest, segment) => (segment.value > largest.value ? segment : largest))
    : null;
  const champion = research?.modelComparison.find((model) => model.champion);
  const predictedShare =
    kpis.totalCustomers > 0 ? (kpis.predictedBuyers / kpis.totalCustomers) * 100 : 0;

  // Clean, deliberate chart palette
  const TEAL_COLOR = "#0f766e";
  const BLUE_COLOR = "#2563eb";
  const EMERALD_COLOR = "#059669";
  const AMBER_COLOR = "#d97706";
  const SLATE_BORDER = "#e2e8f0";

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Page Header */}
      <PageHeader
        eyebrow="Executive Intelligence Overview"
        title="Retail Portfolio Command Center"
        description={`${kpis.totalCustomers.toLocaleString()} customer twins. ${topSegment?.name ?? "No segment"} is the largest cohort at ${topSegment?.pct ?? 0}%; ${predictedShare.toFixed(2)}% are currently classified as probable buyers.`}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <ProvenanceBadge type="OBSERVED" />
            <ProvenanceBadge type="DERIVED" />
            <Chip tone="default">
              <Calendar className="w-3 h-3 text-slate-500" />
              Historical: May 3 – Sep 18, 2015
            </Chip>
            <Chip tone="primary">
              <Layers className="w-3 h-3 text-teal-700" />
              RetailRocket Dataset (DuckDB)
            </Chip>
          </div>
        }
      />

      {/* KPI Metric Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
        <StatCard
          label="Total Customer Twins"
          value={kpis.totalCustomers.toLocaleString()}
          hint="Total unique visitor identities"
          icon={Users}
          accent="primary"
        />
        <StatCard
          label="Observed Buyers"
          value={kpis.buyers.toLocaleString()}
          hint={`${kpis.buyerPct}% ground-truth buyer rate`}
          icon={ShoppingBag}
          accent="emerald"
        />
        <StatCard
          label="High-Value Cohort"
          value={kpis.highValueCount.toLocaleString()}
          hint="CLV tiers HIGH & PREMIUM"
          icon={Crown}
          accent="amber"
        />
        <StatCard
          label="Predicted Buyers"
          value={kpis.predictedBuyers.toLocaleString()}
          hint="Scored by XGBoost V2 threshold"
          icon={Sparkles}
          accent="primary"
        />
        <StatCard
          label="Mean Calibrated P(Buy)"
          value={`${kpis.avgBuyProbability}%`}
          hint="Population mean buy probability"
          icon={TrendingUp}
          accent="violet"
        />
        <StatCard
          label="View-to-Buy Rate"
          value={`${kpis.conversionRate}%`}
          hint="Gross historical transaction rate"
          icon={Activity}
          accent="violet"
        />
        <StatCard
          label="Avg Engagement Score"
          value={kpis.avgEngagementScore.toLocaleString()}
          hint="Weighted: views + 3 × carts"
          icon={Flame}
          accent="amber"
        />
        <StatCard
          label="Model ROC-AUC"
          value={
            research?.modelComparison.find((model) => model.champion)?.rocAuc.toFixed(4) ??
            "Pending"
          }
          hint="Temporal point-in-time XGBoost evaluation"
          icon={Sparkles}
          accent="emerald"
        />
      </div>

      {/* Primary Analytics Section: Daily Activity Trend + Model Insights */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        {/* Trend Area Chart */}
        <GlassCard className="p-5 xl:col-span-2 flex flex-col justify-between">
          <div>
            <SectionTitle
              title="Historical Daily Event Volume"
              subtitle="Daily sequence across 139 observed days in the RetailRocket log"
              right={
                <div className="flex flex-wrap items-center gap-2">
                  <div className="flex items-center rounded border border-border p-0.5 bg-slate-50 text-[11px]">
                    {(["all", "views", "carts", "purchases"] as const).map((m) => (
                      <button
                        key={m}
                        onClick={() => setActivityMetric(m)}
                        className={`px-2 py-0.5 rounded capitalize font-medium transition-colors ${
                          activityMetric === m
                            ? "bg-white text-foreground shadow-2xs font-semibold"
                            : "text-muted-foreground hover:text-foreground"
                        }`}
                      >
                        {m}
                      </button>
                    ))}
                  </div>
                </div>
              }
            />
            <div className="flex items-center gap-4 text-xs mt-1 mb-3">
              {(activityMetric === "all" || activityMetric === "views") && (
                <LegendDot color={TEAL_COLOR} label="Page Views" />
              )}
              {(activityMetric === "all" || activityMetric === "carts") && (
                <LegendDot color={BLUE_COLOR} label="Cart Additions" />
              )}
              {(activityMetric === "all" || activityMetric === "purchases") && (
                <LegendDot color={EMERALD_COLOR} label="Transactions" />
              )}
            </div>
          </div>

          <div className="h-[280px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dailyActivity} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
                <defs>
                  <linearGradient id="areaViews" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={TEAL_COLOR} stopOpacity={0.25} />
                    <stop offset="95%" stopColor={TEAL_COLOR} stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="areaCarts" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={BLUE_COLOR} stopOpacity={0.3} />
                    <stop offset="95%" stopColor={BLUE_COLOR} stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="areaPurchases" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={EMERALD_COLOR} stopOpacity={0.35} />
                    <stop offset="95%" stopColor={EMERALD_COLOR} stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke={SLATE_BORDER} strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="date"
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  axisLine={{ stroke: SLATE_BORDER }}
                  tickFormatter={(val) => {
                    const parts = String(val).split("-");
                    return parts.length >= 3 ? `${parts[1]}/${parts[2]}` : val;
                  }}
                />
                <YAxis
                  stroke="#94a3b8"
                  fontSize={11}
                  tickLine={false}
                  axisLine={{ stroke: SLATE_BORDER }}
                  tickFormatter={(v) => (v >= 1000 ? `${(v / 1000).toFixed(0)}k` : v)}
                />
                <Tooltip contentStyle={tooltipStyle} />
                {(activityMetric === "all" || activityMetric === "views") && (
                  <Area
                    type="monotone"
                    dataKey="views"
                    name="Views"
                    stroke={TEAL_COLOR}
                    strokeWidth={1.75}
                    fill="url(#areaViews)"
                  />
                )}
                {(activityMetric === "all" || activityMetric === "carts") && (
                  <Area
                    type="monotone"
                    dataKey="carts"
                    name="Add-to-Carts"
                    stroke={BLUE_COLOR}
                    strokeWidth={2}
                    fill="url(#areaCarts)"
                  />
                )}
                {(activityMetric === "all" || activityMetric === "purchases") && (
                  <Area
                    type="monotone"
                    dataKey="purchases"
                    name="Transactions"
                    stroke={EMERALD_COLOR}
                    strokeWidth={2}
                    fill="url(#areaPurchases)"
                  />
                )}
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Analytical Findings / Insights */}
        <GlassCard className="p-5 flex flex-col justify-between">
          <SectionTitle
            title="Portfolio Intelligence Insights"
            subtitle="Derived mathematically from customer digital twin state distribution"
          />
          <div className="space-y-2.5 mt-2 overflow-y-auto max-h-[300px] pr-1">
            {insights.map((item, idx) => (
              <div
                key={idx}
                className="p-3 rounded-md border border-border bg-slate-50/60 hover:bg-slate-100/70 transition-colors"
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[11px] font-semibold tracking-wide uppercase text-slate-700">
                    {item.label}
                  </span>
                  <span className="text-xs font-mono font-medium text-slate-900 bg-white px-1.5 py-0.5 rounded border border-slate-200">
                    {item.pct}
                  </span>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">{item.text}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>

      {/* Funnel, Behavioral Segments, and Score Distribution */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        {/* Customer Conversion Funnel */}
        <GlassCard className="p-5">
          <SectionTitle
            title="Behavioral Funnel"
            subtitle="View → Add-to-Cart → Transaction (empirical dropoff)"
          />
          <div className="h-[240px]">
            <ResponsiveContainer width="100%" height="100%">
              <FunnelChart>
                <Tooltip contentStyle={tooltipStyle} />
                <Funnel dataKey="value" data={funnel} isAnimationActive={false}>
                  <LabelList
                    dataKey="name"
                    position="right"
                    fill="#334155"
                    fontSize={11}
                    stroke="none"
                  />
                </Funnel>
              </FunnelChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-2 text-[11px] text-muted-foreground flex justify-between border-t border-border pt-2">
            <span>Overall Visitor-to-Buyer Conversion:</span>
            <span className="font-mono font-semibold text-foreground">
              {kpis.conversionRate.toFixed(3)}%
            </span>
          </div>
        </GlassCard>

        {/* Customer Segments */}
        <GlassCard className="p-5">
          <SectionTitle
            title="Customer Segments"
            subtitle="Behavioral clustering based on RFM and interaction velocity"
          />
          <div className="h-[180px]">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Tooltip contentStyle={tooltipStyle} />
                <Pie
                  data={segments}
                  innerRadius={45}
                  outerRadius={75}
                  dataKey="value"
                  paddingAngle={2}
                  stroke="#ffffff"
                  strokeWidth={1.5}
                >
                  {segments.map((s, i) => (
                    <Cell key={i} fill={s.color} />
                  ))}
                </Pie>
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-3 grid grid-cols-2 gap-1.5 text-xs">
            {segments.map((s) => (
              <div key={s.name} className="flex items-center gap-1.5 text-slate-700">
                <span
                  className="w-2 h-2 rounded-xs shrink-0"
                  style={{ backgroundColor: s.color }}
                />
                <span className="truncate text-[11px]">{s.name}</span>
                <span className="ml-auto font-mono text-[11px] text-slate-900">{s.pct}%</span>
              </div>
            ))}
          </div>
        </GlassCard>

        {/* Calibrated Model Score Distribution */}
        <GlassCard className="p-5">
          <SectionTitle
            title="Model Score Distribution"
            subtitle="Calibrated P(buy) across 1.41M customer twins"
          />
          <div className="h-[220px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={buyProbabilityHistogram}
                margin={{ top: 8, right: 8, left: -20, bottom: 0 }}
              >
                <CartesianGrid stroke={SLATE_BORDER} strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="bin"
                  stroke="#94a3b8"
                  fontSize={10}
                  tickLine={false}
                  axisLine={{ stroke: SLATE_BORDER }}
                  tickFormatter={(v) => `${v}%`}
                />
                <YAxis
                  stroke="#94a3b8"
                  fontSize={10}
                  tickLine={false}
                  axisLine={{ stroke: SLATE_BORDER }}
                  tickFormatter={(v) => (v >= 1000 ? `${(v / 1000).toFixed(0)}k` : v)}
                />
                <Tooltip contentStyle={tooltipStyle} />
                <Bar dataKey="count" name="Customers" fill={TEAL_COLOR} radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-1 text-[11px] text-muted-foreground flex justify-between border-t border-border pt-1.5">
            <span>F1 Decision Threshold:</span>
            <span className="font-mono font-semibold text-foreground">
              {champion ? `${champion.threshold.toFixed(2)}%` : "Pending"}
            </span>
          </div>
        </GlassCard>
      </div>

      {/* Secondary Analysis: Segment × CLV Matrix + High Intent Abandoned + Trending Items */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
        {/* Segment × CLV Matrix */}
        <GlassCard className="p-5 xl:col-span-2">
          <SectionTitle
            title="Segment × CLV Tier Distribution Matrix"
            subtitle="Count of customer digital twins per behavioral segment and computed CLV tier"
          />
          <div className="mt-3 overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left font-semibold text-slate-700 pb-2">Segment</th>
                  {segmentClvMatrix.tiers.map((tier) => (
                    <th key={tier} className="text-center font-semibold text-slate-700 pb-2 px-2">
                      {tier}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60">
                {segmentClvMatrix.segments.map((seg, rowIdx) => (
                  <tr key={seg} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-2 pr-3 font-medium text-slate-800 whitespace-nowrap">
                      {seg}
                    </td>
                    {segmentClvMatrix.values[rowIdx].map((val, colIdx) => {
                      const ratio = val / maxMatrixValue;
                      return (
                        <td key={colIdx} className="px-2 py-1.5">
                          <div
                            className="rounded py-1.5 text-center font-mono text-[11px] font-medium border"
                            style={{
                              backgroundColor: `rgba(15, 118, 110, ${Math.max(0.04, ratio * 0.35)})`,
                              borderColor: `rgba(15, 118, 110, ${Math.max(0.1, ratio * 0.4)})`,
                              color: ratio > 0.4 ? "#042f2e" : "#0f172a",
                            }}
                          >
                            {val.toLocaleString()}
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-3 text-[11px] text-muted-foreground">
            Note: RetailRocket event records omit pricing data. CLV tiers are computed heuristically
            from interaction frequency, cart depth, and transaction history.
          </p>
        </GlassCard>

        {/* Right Column: High Intent Abandoned & Catalog Velocity */}
        <div className="space-y-4">
          {/* High Intent Carts */}
          <GlassCard className="p-4 sm:p-5">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-xs font-semibold tracking-wider uppercase text-slate-700">
                High-Intent Abandoned Carts
              </h3>
              <AlertTriangle className="w-4 h-4 text-rose-600" />
            </div>
            <p className="text-[11px] text-muted-foreground mb-3">
              Carted items without completed checkout. Click to inspect digital twin.
            </p>
            <div className="space-y-2">
              {abandonedHighIntent.map((item) => {
                const rawVisitorId = item.visitorId.replace(/^C-/i, "");
                return (
                  <Link
                    key={item.visitorId}
                    to="/twin"
                    search={{ id: parseInt(rawVisitorId, 10) }}
                    className="flex items-center justify-between p-2 rounded-md border border-border hover:bg-slate-50 hover:border-teal-300 transition-colors group"
                  >
                    <div>
                      <div className="text-xs font-mono font-semibold text-foreground group-hover:text-teal-800 flex items-center gap-1">
                        {item.visitorId}
                        <ArrowUpRight className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                      </div>
                      <div className="text-[10px] text-muted-foreground">{item.segment}</div>
                    </div>
                    <div className="text-right">
                      <span className="text-[11px] font-mono font-semibold text-rose-700 bg-rose-50 px-1.5 py-0.5 rounded border border-rose-200">
                        {(item.risk * 100).toFixed(0)}% Drop
                      </span>
                    </div>
                  </Link>
                );
              })}
            </div>
          </GlassCard>

          {/* Trending Catalog Items */}
          <GlassCard className="p-4 sm:p-5">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-xs font-semibold tracking-wider uppercase text-slate-700">
                High-Velocity Items (Catalog)
              </h3>
              <Flame className="w-4 h-4 text-emerald-600" />
            </div>
            <p className="text-[11px] text-muted-foreground mb-3">
              Most frequently viewed item IDs in the final 7-day evaluation window.
            </p>
            <div className="space-y-1.5">
              {trendingItems.map((item) => (
                <div
                  key={item.itemId}
                  className="flex items-center justify-between p-2 rounded-md border border-border bg-slate-50/50 text-xs"
                >
                  <span className="font-mono font-medium text-slate-800">Item #{item.itemId}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-muted-foreground text-[11px] font-mono">
                      {item.viewsLast7d} views
                    </span>
                    <span className="font-mono text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-1.5 py-0.2 rounded border border-emerald-200">
                      {item.uplift}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
}
