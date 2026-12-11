import { useMemo, useState } from "react";
import { createFileRoute, Link } from "@tanstack/react-router";
import {
  GlassCard,
  PageHeader,
  SectionTitle,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import {
  Target,
  TrendingUp,
  Package,
  Users,
  Layers,
  Sparkles,
  ArrowRight,
  Search,
  RefreshCw,
  Database,
  ArrowUpRight,
} from "lucide-react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";
import { useRecommendations } from "@/hooks/use-recommendations";

export const Route = createFileRoute("/recommendations")({
  component: RecommendationIntelligence,
});

const PIPELINE_STAGES = [
  {
    name: "Popularity Baseline",
    icon: TrendingUp,
    desc: "Global purchase frequency baseline across all catalog items",
  },
  {
    name: "Collaborative Co-occurrence",
    icon: Users,
    desc: "User × item co-occurrence affinity learned from session baskets",
  },
  {
    name: "Segment-Aware Prioritization",
    icon: Layers,
    desc: "Cohort affinity weighting based on customer's behavioral cluster",
  },
  {
    name: "Hybrid Ranking Ensemble",
    icon: Sparkles,
    desc: "Blended scoring with frequency decay and diversity thresholding",
  },
];

function recommendationReason(source: string) {
  switch (source) {
    case "collaborative":
      return "Frequent co-occurrence affinity with items in this visitor's historical journey.";
    case "segment":
      return "High engagement velocity among members of the same behavioral cohort.";
    case "popularity":
      return "Catalog baseline top-transaction item across RetailRocket history.";
    default:
      return "Selected by the hybrid recommendation ranker for this customer twin.";
  }
}

function RecommendationIntelligence() {
  const [visitorInput, setVisitorInput] = useState("1150086");
  const [visitorId, setVisitorId] = useState<number | null>(1150086);

  const { data, isLoading, isError, error, refetch } = useRecommendations(visitorId);

  const sourceDistribution = useMemo(() => {
    if (!data?.recommendations) return [];
    const counts: Record<string, number> = {};
    for (const rec of data.recommendations) {
      const source = rec.tag || rec.source;
      counts[source] = (counts[source] || 0) + 1;
    }
    return Object.entries(counts).map(([source, count]) => ({
      source,
      count,
    }));
  }, [data]);

  const handleSearch = () => {
    const clean = visitorInput.trim().replace(/^C-/i, "");
    const parsed = Number(clean);
    if (!Number.isInteger(parsed) || parsed <= 0) return;
    setVisitorId(parsed);
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") handleSearch();
  };

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="Catalog Personalization Intelligence"
        title="Hybrid Recommendation Ranking Engine"
        description="Generates personalized candidate item slates by synthesizing global purchase popularity, session-level item co-occurrence matrices, and cohort behavioral segment affinity."
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="DERIVED" />
            <Chip tone="primary">
              <Target className="w-3.5 h-3.5" />
              <span>Hybrid Ranker (Offline Fit)</span>
            </Chip>
          </div>
        }
      />

      {/* Customer Lookup & Quick Switcher */}
      <GlassCard className="p-4 sm:p-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex-1 max-w-lg">
            <label
              htmlFor="recVisitorInput"
              className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1.5"
            >
              Select Customer Twin for Recommendation Slate
            </label>
            <div className="flex gap-2">
              <div className="relative flex-1">
                <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-muted-foreground" />
                <input
                  id="recVisitorInput"
                  value={visitorInput}
                  onChange={(e) => setVisitorInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Enter visitor ID (e.g. 1150086, 719708)..."
                  className="w-full h-8 pl-8 pr-3 rounded-md bg-slate-50 border border-border text-xs font-mono focus:bg-white focus:outline-none focus:ring-1 focus:ring-teal-700 transition"
                />
              </div>
              <button
                type="button"
                onClick={handleSearch}
                className="px-3.5 py-1.5 rounded-md bg-teal-800 text-white text-xs font-medium hover:bg-teal-900 transition flex items-center gap-1.5"
              >
                <span>Load Slate</span>
              </button>
              <button
                type="button"
                onClick={() => refetch()}
                disabled={isLoading}
                className="px-3 py-1.5 rounded-md border border-border bg-slate-50 text-slate-700 text-xs font-medium hover:bg-slate-100 transition flex items-center gap-1 disabled:opacity-50"
                title="Refetch recommendations"
                aria-label="Refresh slate"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
              </button>
            </div>
          </div>

          {/* Preset Buttons */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs text-muted-foreground mr-1">Presets:</span>
            {[
              { id: 1150086, label: "Power Buyer (1150086)" },
              { id: 719708, label: "Engaged Browser (719708)" },
              { id: 1150114, label: "Passive Visitor (1150114)" },
            ].map((p) => (
              <button
                key={p.id}
                onClick={() => {
                  setVisitorId(p.id);
                  setVisitorInput(String(p.id));
                }}
                className={`text-xs px-2.5 py-1 rounded border transition-colors ${
                  visitorId === p.id
                    ? "bg-teal-800 text-white border-teal-800"
                    : "bg-slate-50 text-slate-700 border-border hover:bg-slate-100"
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
        </div>
      </GlassCard>

      {/* Loading state */}
      {isLoading && (
        <GlassCard className="p-8 flex items-center justify-center gap-3 text-muted-foreground text-xs">
          <RefreshCw className="w-4 h-4 animate-spin text-teal-700" />
          <span>Generating ranked recommendation slate for customer {visitorId}…</span>
        </GlassCard>
      )}

      {/* Error state */}
      {isError && (
        <GlassCard className="p-6 border-rose-200 bg-rose-50/50">
          <div className="text-sm font-semibold text-rose-900">
            Failed to generate recommendations
          </div>
          <div className="text-xs text-rose-700 mt-1">
            {error instanceof Error ? error.message : "Customer not found or recommender error."}
          </div>
        </GlassCard>
      )}

      {/* Main Content */}
      {data && !isLoading && !isError && (
        <div className="space-y-6">
          {/* Customer Context Strip */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
            <div className="p-4 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                Target Identity
              </span>
              <div className="text-xl font-bold font-mono text-slate-900 mt-1">
                {data.visitorId}
              </div>
              <span className="text-[10px] text-muted-foreground">Raw ID: {data.rawId}</span>
            </div>
            <div className="p-4 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                Behavioral Segment
              </span>
              <div className="text-base font-bold text-teal-800 mt-1.5 truncate">
                {data.segment}
              </div>
              <span className="text-[10px] text-muted-foreground">Behavioral cluster</span>
            </div>
            <div className="p-4 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                Purchase Propensity
              </span>
              <div className="text-xl font-bold font-mono text-slate-900 mt-1">
                {(data.buyProbability * 100).toFixed(2)}%
              </div>
              <span className="text-[10px] text-muted-foreground">Calibrated P(Buy)</span>
            </div>
            <div className="p-4 rounded-md border border-border bg-card">
              <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                Prior Interactions
              </span>
              <div className="text-xl font-bold font-mono text-slate-900 mt-1">
                {data.interactionCount.toLocaleString()}
              </div>
              <span className="text-[10px] text-muted-foreground">Observed event volume</span>
            </div>
          </div>

          {/* Strategy Context Banner */}
          <GlassCard className="p-4 sm:p-5 border-l-4 border-l-teal-700">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <div className="text-[11px] uppercase font-semibold tracking-wider text-teal-800 mb-0.5">
                  Applied Recommendation Strategy
                </div>
                <h3 className="text-lg font-bold text-slate-900">{data.strategy}</h3>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Algorithm automatically selects between collaborative item co-occurrence (for warm
                  histories) and segment popularity fallback (for sparse histories).
                </p>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <Chip tone="primary">{data.dataSource}</Chip>
                <Chip tone="default">{data.recommendations.length} Ranked Items</Chip>
              </div>
            </div>
          </GlassCard>

          {/* Pipeline Architectural Stages */}
          <GlassCard className="p-5">
            <SectionTitle
              title="Hybrid Recommendation Pipeline"
              subtitle="Progressive candidate generation and ranking architecture"
            />
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mt-3">
              {PIPELINE_STAGES.map((stage, idx) => (
                <div
                  key={stage.name}
                  className="p-3.5 rounded-md border border-border bg-slate-50/70 flex flex-col justify-between space-y-2"
                >
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <div className="w-7 h-7 rounded bg-teal-800 text-white grid place-items-center">
                        <stage.icon className="w-3.5 h-3.5" />
                      </div>
                      <span className="text-[10px] font-mono text-muted-foreground font-semibold">
                        Stage {idx + 1}
                      </span>
                    </div>
                    <h4 className="text-xs font-bold text-slate-900">{stage.name}</h4>
                    <p className="text-[11px] text-muted-foreground mt-1 leading-relaxed">
                      {stage.desc}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </GlassCard>

          {/* Recommendations Slate + Source Mix Breakdown */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-5">
            {/* Top Recommendations Slate */}
            <GlassCard className="p-5 xl:col-span-2">
              <div className="flex items-center justify-between mb-3">
                <SectionTitle
                  title="Ranked Candidate Items"
                  subtitle={`Top recommendations generated for customer ${data.visitorId}`}
                />
                <Link
                  to="/twin"
                  search={{ id: data.rawId }}
                  className="text-xs font-semibold text-teal-800 hover:underline flex items-center gap-1"
                >
                  View Digital Twin
                  <ArrowUpRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mt-2">
                {data.recommendations.map((item) => (
                  <div
                    key={`${item.rank}-${item.itemId}`}
                    className="p-3.5 rounded-md border border-border bg-card hover:bg-slate-50/80 transition-colors flex flex-col justify-between space-y-2"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2.5">
                        <div className="w-7 h-7 rounded bg-teal-800 text-white font-mono text-xs font-bold grid place-items-center shrink-0">
                          #{item.rank}
                        </div>
                        <div>
                          <div className="font-mono font-bold text-sm text-slate-900">
                            Item #{item.itemId}
                          </div>
                          <span className="text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
                            Source: {item.source}
                          </span>
                        </div>
                      </div>
                      <Chip tone="default">{item.tag}</Chip>
                    </div>
                    <p className="text-[11px] text-slate-600 leading-relaxed">
                      {recommendationReason(item.source)}
                    </p>
                  </div>
                ))}
              </div>

              {/* Catalog Disclosure Note */}
              <div className="mt-4 p-3 rounded-md bg-amber-50/80 border border-amber-200 flex items-start gap-2 text-xs text-amber-900">
                <Package className="w-4 h-4 text-amber-700 mt-0.5 shrink-0" />
                <div>
                  <strong>Catalog Limitation Notice:</strong> {data.catalogNote} Items are ranked
                  purely by mathematical interaction frequency and co-occurrence without synthetic
                  product names.
                </div>
              </div>
            </GlassCard>

            {/* Source Mix Distribution Chart */}
            <GlassCard className="p-5 flex flex-col justify-between">
              <div>
                <SectionTitle
                  title="Source Distribution Mix"
                  subtitle="Contribution of each algorithm stage to this customer's recommendation slate"
                />
                <div className="h-[220px] mt-2">
                  {sourceDistribution.length > 0 ? (
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={sourceDistribution}
                        layout="vertical"
                        margin={{ top: 8, right: 12, left: 10, bottom: 0 }}
                      >
                        <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" horizontal={false} />
                        <XAxis
                          type="number"
                          allowDecimals={false}
                          stroke="#94a3b8"
                          fontSize={10}
                          tickLine={false}
                          axisLine={{ stroke: "#e2e8f0" }}
                        />
                        <YAxis
                          dataKey="source"
                          type="category"
                          stroke="#475569"
                          fontSize={11}
                          tickLine={false}
                          axisLine={{ stroke: "#e2e8f0" }}
                          width={90}
                        />
                        <Tooltip contentStyle={tooltipStyle} />
                        <Bar dataKey="count" name="Items" fill="#0f766e" radius={[0, 2, 2, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  ) : (
                    <div className="h-full flex items-center justify-center text-xs text-muted-foreground">
                      No distribution data available.
                    </div>
                  )}
                </div>
              </div>

              {/* Recommender Evaluation Benchmarks */}
              <div className="mt-4 pt-3 border-t border-border space-y-2 text-xs">
                <div className="flex items-center justify-between text-slate-700">
                  <span>Recommender HitRate@10:</span>
                  <strong className="font-mono text-slate-900">0.0227 (+12.9% lift)</strong>
                </div>
                <div className="flex items-center justify-between text-slate-700">
                  <span>Baseline Popularity HitRate:</span>
                  <strong className="font-mono text-slate-900">0.0201</strong>
                </div>
                <div className="flex items-center justify-between text-slate-700">
                  <span>Catalog Item Coverage:</span>
                  <strong className="font-mono text-slate-900">92.4%</strong>
                </div>
              </div>
            </GlassCard>
          </div>
        </div>
      )}
    </div>
  );
}
