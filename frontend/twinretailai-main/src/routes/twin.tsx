import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useMemo, useState } from "react";
import {
  Search,
  User,
  Sparkles,
  TrendingUp,
  ShoppingBag,
  Clock,
  Package,
  Info,
  Activity,
  Target,
  Eye,
  ShoppingCart,
  CreditCard,
  RefreshCw,
  ArrowUpRight,
  Database,
  Brain,
  Layers,
  ChevronRight,
} from "lucide-react";
import {
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  RadialBarChart,
  RadialBar,
  PolarAngleAxis as RechartsPolarAngleAxis,
  Tooltip,
} from "recharts";

import {
  GlassCard,
  PageHeader,
  SectionTitle,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import { useTwin, useTwinState, useApplyTwinEvent, useResetTwin } from "@/hooks/use-twin";
import { useSimulatorSamples } from "@/hooks/use-simulator";

export const Route = createFileRoute("/twin")({
  validateSearch: (search: Record<string, unknown>): { id?: number } => {
    const raw = search.id;
    const n = typeof raw === "string" ? parseInt(raw, 10) : typeof raw === "number" ? raw : NaN;
    return Number.isFinite(n) && n > 0 ? { id: n } : {};
  },
  component: TwinExplorer,
});

function formatPercent(value: number) {
  const pct = value * 100;
  if (pct >= 10) return `${pct.toFixed(1)}%`;
  if (pct >= 1) return `${pct.toFixed(2)}%`;
  if (pct >= 0.1) return `${pct.toFixed(3)}%`;
  return `${pct.toFixed(4)}%`;
}

function formatDate(value: string | null) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

function eventIcon(event: string) {
  const lower = event.toLowerCase();
  if (lower.includes("purchase") || lower.includes("transaction")) return CreditCard;
  if (lower.includes("cart")) return ShoppingCart;
  return Eye;
}

function TwinExplorer() {
  const { id: searchId } = Route.useSearch();
  const [q, setQ] = useState(searchId ? `C-${searchId}` : "");
  const [selectedVisitorId, setSelectedVisitorId] = useState<number | null>(searchId ?? null);
  const samples = useSimulatorSamples();

  useEffect(() => {
    if (searchId) {
      setSelectedVisitorId(searchId);
      setQ(`C-${searchId}`);
    }
  }, [searchId]);

  useEffect(() => {
    if (selectedVisitorId == null && samples.data?.samples.length) {
      const first = samples.data.samples[0];
      setSelectedVisitorId(first.rawId);
      setQ(`C-${first.rawId}`);
    }
  }, [samples.data, selectedVisitorId]);

  const { data, isLoading, isError, error } = useTwin(selectedVisitorId);
  const { data: twinStateData } = useTwinState(selectedVisitorId);
  const applyEventMutation = useApplyTwinEvent(selectedVisitorId);
  const resetTwinMutation = useResetTwin(selectedVisitorId);

  const [simChannel, setSimChannel] = useState("mobile");
  const [simEvent, setSimEvent] = useState("addtocart");
  const [simItemId, setSimItemId] = useState("");

  useEffect(() => {
    if (!simItemId && data?.recommendations[0]?.itemId) {
      setSimItemId(data.recommendations[0].itemId.replace(/^ITEM-/i, ""));
    }
  }, [data, simItemId]);

  const handleResolveTwin = () => {
    const rawId = q.trim().replace(/^C-/i, "");
    if (!/^\d+$/.test(rawId)) return;
    setSelectedVisitorId(Number(rawId));
  };

  const handleSearchKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") handleResolveTwin();
  };

  const selectRepresentative = (id: number) => {
    setQ(`C-${id}`);
    setSelectedVisitorId(id);
  };

  const radarData = useMemo(() => {
    if (!data) return [];
    return data.radar.map((point) => ({
      trait: point.trait,
      value: point.value,
      fullMark: 100,
    }));
  }, [data]);

  const probabilityData = useMemo(() => {
    if (!data) return [];
    return [
      {
        name: "Probability",
        value: data.buyProbability * 100,
      },
    ];
  }, [data]);

  const maxFeatureWeight = useMemo(() => {
    if (!data?.featureImportance?.length) return 1;
    return Math.max(...data.featureImportance.map((item) => item.weight), 1);
  }, [data]);

  const TEAL_ACCENT = "#0f766e";

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="Digital Twin Explorer"
        title="Individual Customer Digital Twin Dossier"
        description="Unified identity profile combining empirical observed events from RetailRocket with calibrated XGBoost V2 propensity models, behavioral segmentation, and personalized hybrid recommendations."
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="OBSERVED" />
            <ProvenanceBadge type="DERIVED" />
          </div>
        }
      />

      {/* Lookup Bar & Representative Presets */}
      <div className="space-y-3">
        <GlassCard className="p-2 sm:p-2.5 flex items-center gap-2">
          <Search className="w-4 h-4 text-muted-foreground ml-2 shrink-0" />
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            onKeyDown={handleSearchKeyDown}
            placeholder="Search any visitor ID..."
            aria-label="Visitor ID"
            className="flex-1 bg-transparent px-2 py-1 text-xs sm:text-sm focus:outline-none placeholder:text-muted-foreground"
          />
          <button
            onClick={handleResolveTwin}
            disabled={isLoading}
            className="px-3.5 py-1.5 rounded-md bg-teal-800 text-white text-xs font-medium hover:bg-teal-900 transition-colors disabled:opacity-50 inline-flex items-center gap-1.5 shrink-0"
          >
            {isLoading ? (
              <>
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                <span>Resolving...</span>
              </>
            ) : (
              <>
                <Target className="w-3.5 h-3.5" />
                <span>Resolve Twin</span>
              </>
            )}
          </button>
        </GlassCard>

        {/* API-derived representative customers */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
          {samples.data?.samples.map((c) => {
            const active = selectedVisitorId === c.rawId;
            return (
              <button
                key={c.rawId}
                onClick={() => selectRepresentative(c.rawId)}
                className={`p-2.5 rounded-md border text-left transition-colors flex items-center gap-2.5 ${
                  active
                    ? "border-teal-700 bg-teal-50/80 shadow-2xs"
                    : "border-border bg-card hover:bg-slate-50"
                }`}
              >
                <div
                  className={`w-7 h-7 rounded grid place-items-center shrink-0 ${
                    active ? "bg-teal-800 text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  {c.segment.toLowerCase().includes("buyer") ? (
                    <Sparkles className="w-3.5 h-3.5" />
                  ) : c.carts > 0 ? (
                    <ShoppingCart className="w-3.5 h-3.5" />
                  ) : (
                    <Eye className="w-3.5 h-3.5" />
                  )}
                </div>
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-foreground truncate">{c.segment}</div>
                  <div className="text-[10px] text-muted-foreground font-mono truncate">
                    C-{c.rawId}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Loading State */}
      {isLoading && (
        <GlassCard className="p-8 flex items-center justify-center gap-3 text-muted-foreground">
          <RefreshCw className="w-4 h-4 animate-spin text-primary" />
          <span className="text-xs">Resolving customer twin profile from analytical engine…</span>
        </GlassCard>
      )}

      {/* Error State */}
      {isError && (
        <GlassCard className="p-6 border-rose-200 bg-rose-50/60">
          <div className="flex items-start gap-3">
            <Info className="w-4 h-4 text-rose-700 mt-0.5 shrink-0" />
            <div>
              <div className="text-sm font-semibold text-rose-900">
                Customer Profile Resolution Failed
              </div>
              <div className="text-xs text-rose-700 mt-1">
                Visitor ID <code className="font-mono">{q}</code> was not found in the Digital Twin
                index.
              </div>
              <div className="text-[11px] font-mono text-rose-800 mt-2">
                {error instanceof Error ? error.message : "404 Not Found"}
              </div>
            </div>
          </div>
        </GlassCard>
      )}

      {/* Loaded Customer Twin */}
      {!isLoading && !isError && data && (
        <div className="space-y-6">
          {/* Identity & Prediction Overview */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            {/* Customer Dossier Card */}
            <GlassCard className="p-5 lg:col-span-2 flex flex-col justify-between">
              <div>
                <div className="flex flex-wrap items-start justify-between gap-4 pb-4 border-b border-border">
                  <div className="flex items-start gap-3">
                    <div className="w-12 h-12 rounded-lg bg-teal-800 text-white grid place-items-center font-bold text-base shrink-0">
                      C
                    </div>
                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <h2 className="text-xl font-bold font-mono tracking-tight text-foreground">
                          {data.visitorId}
                        </h2>
                        <Chip tone="primary">{data.segment}</Chip>
                        <Chip tone="amber">CLV: {data.clvTier}</Chip>
                        <Chip tone="violet">{data.behaviorType}</Chip>
                      </div>
                      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 mt-2 text-xs text-muted-foreground">
                        <span>
                          Active Days:{" "}
                          <strong className="text-foreground">{data.activeDays}</strong>
                        </span>
                        <span>•</span>
                        <span>
                          Engagement:{" "}
                          <strong className="text-foreground">{data.engagementLevel}</strong>
                        </span>
                        <span>•</span>
                        <span>
                          Funnel: <strong className="text-foreground">{data.funnelPosition}</strong>
                        </span>
                        {data.activityRank && (
                          <>
                            <span>•</span>
                            <span>
                              Rank:{" "}
                              <strong className="text-foreground">
                                #{data.activityRank.toLocaleString()}
                              </strong>{" "}
                              of {data.population.toLocaleString()}
                            </span>
                          </>
                        )}
                      </div>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                      Raw Identifier
                    </span>
                    <span className="font-mono text-sm font-semibold text-slate-800">
                      {data.rawId}
                    </span>
                  </div>
                </div>

                {/* Key Metrics Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4">
                  <div className="p-3 rounded-md border border-border bg-slate-50/70">
                    <div className="text-[10px] uppercase font-semibold text-muted-foreground">
                      Observed Views
                    </div>
                    <div className="text-xl font-bold font-mono text-foreground mt-1">
                      {data.totalViews.toLocaleString()}
                    </div>
                    <div className="text-[10px] text-muted-foreground mt-0.5">Empirical events</div>
                  </div>
                  <div className="p-3 rounded-md border border-border bg-slate-50/70">
                    <div className="text-[10px] uppercase font-semibold text-muted-foreground">
                      Add-To-Carts
                    </div>
                    <div className="text-xl font-bold font-mono text-foreground mt-1">
                      {data.totalAddToCarts.toLocaleString()}
                    </div>
                    <div className="text-[10px] text-muted-foreground mt-0.5">Cart actions</div>
                  </div>
                  <div className="p-3 rounded-md border border-border bg-slate-50/70">
                    <div className="text-[10px] uppercase font-semibold text-muted-foreground">
                      Purchases
                    </div>
                    <div className="text-xl font-bold font-mono text-emerald-700 mt-1">
                      {data.totalPurchases.toLocaleString()}
                    </div>
                    <div className="text-[10px] text-muted-foreground mt-0.5">Ground-truth</div>
                  </div>
                  <div className="p-3 rounded-md border border-border bg-slate-50/70">
                    <div className="text-[10px] uppercase font-semibold text-muted-foreground">
                      Activity Percentile
                    </div>
                    <div className="text-xl font-bold font-mono text-foreground mt-1">
                      {data.engagementPercentile.toFixed(1)}%
                    </div>
                    <div className="text-[10px] text-muted-foreground mt-0.5">Population rank</div>
                  </div>
                </div>
              </div>

              {/* Observed Active Dates */}
              <div className="grid grid-cols-2 gap-3 mt-4 pt-3 border-t border-border text-xs text-muted-foreground">
                <div>
                  <span className="text-[10px] uppercase tracking-wider block">
                    First Observed:
                  </span>
                  <span className="font-mono text-slate-800 font-medium">
                    {formatDate(data.firstSeen)}
                  </span>
                </div>
                <div>
                  <span className="text-[10px] uppercase tracking-wider block">Last Observed:</span>
                  <span className="font-mono text-slate-800 font-medium">
                    {formatDate(data.lastSeen)}
                  </span>
                </div>
              </div>
            </GlassCard>

            {/* Calibrated Model Probability Score Card */}
            <GlassCard className="p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between pb-3 border-b border-border">
                  <div>
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-700">
                      Purchase Intent Propensity
                    </h3>
                    <p className="text-[11px] text-muted-foreground">
                      Calibrated XGBoost V2 model output
                    </p>
                  </div>
                  <Brain className="w-4 h-4 text-teal-700" />
                </div>

                <div className="my-4 text-center">
                  <div className="inline-block relative">
                    <div className="text-3xl sm:text-4xl font-bold font-mono text-slate-900 tracking-tight">
                      {formatPercent(data.buyProbability)}
                    </div>
                    <div className="text-[11px] font-semibold text-muted-foreground tracking-wide uppercase mt-1">
                      Calibrated P(Buy)
                    </div>
                  </div>
                </div>

                {/* Score vs Threshold Benchmarks */}
                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between p-2 rounded bg-slate-50 border border-slate-200">
                    <span className="text-slate-600">Model Classification:</span>
                    <span
                      className={`font-mono font-semibold px-2 py-0.5 rounded text-[11px] ${
                        data.predictedBuyer === 1
                          ? "bg-emerald-100 text-emerald-800"
                          : "bg-slate-200 text-slate-700"
                      }`}
                    >
                      {data.predictedBuyer === 1 ? "PREDICTED BUYER" : "NON-BUYER"}
                    </span>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded bg-slate-50 border border-slate-200">
                    <span className="text-slate-600">F1 Decision Threshold:</span>
                    <span className="font-mono font-medium text-slate-800">
                      {(data.decisionThreshold * 100).toFixed(2)}%
                    </span>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded bg-slate-50 border border-slate-200">
                    <span className="text-slate-600">Population Base Rate:</span>
                    <span className="font-mono font-medium text-slate-800">
                      {(data.populationBuyRate * 100).toFixed(2)}%
                    </span>
                  </div>
                  {twinStateData?.state && (
                    <div className="flex items-center justify-between p-2 rounded bg-slate-50 border border-slate-200">
                      <span className="text-slate-600">State Confidence:</span>
                      <span className="font-mono font-medium text-teal-800">
                        {(twinStateData.state.prediction.confidence_score * 100).toFixed(1)}%
                      </span>
                    </div>
                  )}
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-border text-[11px] text-muted-foreground leading-relaxed">
                P(Buy) represents the model's calibrated probability that this customer converts,
                independent of past transactions.
              </div>
            </GlassCard>
          </div>

          {/* Natural Language Behavioral Narrative */}
          <GlassCard className="p-4 sm:p-5 border-l-4 border-l-teal-700">
            <div className="flex items-start gap-3">
              <Sparkles className="w-4 h-4 text-teal-700 mt-0.5 shrink-0" />
              <div>
                <h4 className="text-xs font-semibold uppercase tracking-wider text-teal-900">
                  Digital Twin Interpretation & Assessment
                </h4>
                <p className="mt-1 text-xs text-slate-700 leading-relaxed">{data.narrative}</p>
              </div>
            </div>
          </GlassCard>

          {/* Live Stateful Twin Vector S_t & Event Injection */}
          {twinStateData?.state && (
            <GlassCard className="p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-border">
                <SectionTitle
                  title="Live Stateful Digital Twin Vector S_t = ⟨I, M, C, J, P⟩"
                  subtitle="Mutable per-customer state vector updated via S_(t+1) = U(S_t, e_t)"
                />
                <div className="flex items-center gap-2">
                  <ProvenanceBadge type="DERIVED" />
                  <button
                    onClick={() => resetTwinMutation.mutate()}
                    disabled={resetTwinMutation.isPending}
                    className="px-2.5 py-1 rounded border border-border bg-slate-50 hover:bg-slate-100 text-[11px] font-medium text-slate-700 inline-flex items-center gap-1"
                  >
                    <RefreshCw
                      className={`w-3 h-3 ${resetTwinMutation.isPending ? "animate-spin" : ""}`}
                    />
                    <span>Reset to Baseline</span>
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div className="p-3 rounded-md border border-border bg-slate-50/70">
                  <span className="text-[10px] uppercase font-semibold text-muted-foreground block">
                    Journey Stage (J)
                  </span>
                  <span className="text-sm font-bold font-mono text-teal-900 mt-1 block">
                    {twinStateData.state.journey.current_stage}
                  </span>
                  <span className="text-[10px] text-muted-foreground">
                    Step #{twinStateData.state.journey.step_number}
                  </span>
                </div>
                <div className="p-3 rounded-md border border-border bg-slate-50/70">
                  <span className="text-[10px] uppercase font-semibold text-muted-foreground block">
                    Active Session (C)
                  </span>
                  <span className="text-sm font-bold font-mono text-slate-900 mt-1 block">
                    {twinStateData.state.session.channel.toUpperCase()} ·{" "}
                    {twinStateData.state.session.cart_items.length} cart
                  </span>
                  <span className="text-[10px] text-muted-foreground">
                    Cart value: ${twinStateData.state.session.cart_value.toFixed(2)}
                  </span>
                </div>
                <div className="p-3 rounded-md border border-border bg-slate-50/70">
                  <span className="text-[10px] uppercase font-semibold text-muted-foreground block">
                    Churn Risk (J)
                  </span>
                  <span className="text-sm font-bold font-mono text-rose-700 mt-1 block">
                    {(twinStateData.state.journey.churn_risk * 100).toFixed(1)}%
                  </span>
                  <span className="text-[10px] text-muted-foreground">
                    Fatigue: {twinStateData.state.session.fatigue_score.toFixed(2)}
                  </span>
                </div>
                <div className="p-3 rounded-md border border-teal-200 bg-teal-50/60">
                  <span className="text-[10px] uppercase font-semibold text-teal-800 block">
                    Next-Best Action
                  </span>
                  <span className="text-xs font-bold font-mono text-teal-900 mt-1 block truncate">
                    {twinStateData.state.prediction.next_best_action}
                  </span>
                  <span
                    className="text-[10px] text-teal-700 line-clamp-1"
                    title={twinStateData.state.prediction.nba_reason}
                  >
                    {twinStateData.state.prediction.nba_reason}
                  </span>
                </div>
              </div>

              {/* Interactive Event Injection Bar */}
              <div className="p-3 rounded-md border border-border bg-slate-50/80 flex flex-wrap items-end gap-3 text-xs">
                <div>
                  <label className="text-[10px] uppercase font-semibold text-muted-foreground block mb-1">
                    Channel (Synthetic)
                  </label>
                  <select
                    value={simChannel}
                    onChange={(e) => setSimChannel(e.target.value)}
                    aria-label="Simulated event channel"
                    className="h-8 px-2.5 rounded border border-border bg-white text-xs"
                  >
                    <option value="web">Web</option>
                    <option value="mobile">Mobile App (SYNTHETIC)</option>
                    <option value="store">Physical Store (SYNTHETIC)</option>
                  </select>
                </div>
                <div>
                  <label className="text-[10px] uppercase font-semibold text-muted-foreground block mb-1">
                    Event Type
                  </label>
                  <select
                    value={simEvent}
                    onChange={(e) => setSimEvent(e.target.value)}
                    aria-label="Simulated event type"
                    className="h-8 px-2.5 rounded border border-border bg-white text-xs"
                  >
                    <option value="view">view</option>
                    <option value="addtocart">addtocart</option>
                    <option value="shelf_scan">shelf_scan (store)</option>
                    <option value="transaction">transaction / POS checkout</option>
                  </select>
                </div>
                <div>
                  <label className="text-[10px] uppercase font-semibold text-muted-foreground block mb-1">
                    Item ID
                  </label>
                  <input
                    type="text"
                    value={simItemId}
                    onChange={(e) => setSimItemId(e.target.value)}
                    aria-label="Simulated item ID"
                    className="h-8 w-24 px-2.5 rounded border border-border bg-white font-mono text-xs"
                  />
                </div>
                <button
                  onClick={() =>
                    applyEventMutation.mutate({
                      channel: simChannel,
                      event: simEvent,
                      ...(Number.isFinite(Number(simItemId)) && Number(simItemId) > 0
                        ? { itemid: Number(simItemId) }
                        : {}),
                    })
                  }
                  disabled={applyEventMutation.isPending}
                  className="h-8 px-3.5 rounded bg-teal-800 text-white font-medium hover:bg-teal-900 transition inline-flex items-center gap-1.5"
                >
                  <Activity className="w-3.5 h-3.5" />
                  <span>
                    {applyEventMutation.isPending ? "Mutating..." : "Apply Event (S_t → S_t+1)"}
                  </span>
                </button>
                <ProvenanceBadge type="SYNTHETIC" />
              </div>

              {/* Per-Customer State Transition Timeline */}
              {(twinStateData.state.eventHistory.length > 0 ||
                twinStateData.state.journey.stage_history.length > 0) && (
                <div>
                  <div className="text-[11px] font-semibold uppercase tracking-wider text-muted-foreground mb-2">
                    State Mutation Timeline ({twinStateData.state.eventHistory.length} live events)
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {twinStateData.state.eventHistory.slice(-8).map((ev, idx) => (
                      <div
                        key={idx}
                        className="px-2.5 py-1.5 rounded border border-border bg-white text-[11px] flex items-center gap-1.5"
                      >
                        <span className="font-mono font-semibold text-teal-900">
                          {ev.stage_after || twinStateData.state.journey.current_stage}
                        </span>
                        <span className="text-[10px] text-muted-foreground">
                          ({ev.channel}:{ev.event})
                        </span>
                        {ev.buy_prob_after != null && (
                          <span className="font-mono text-[10px] text-slate-600">
                            P={(ev.buy_prob_after * 100).toFixed(1)}%
                          </span>
                        )}
                        <ProvenanceBadge
                          type={
                            (ev.provenance as "OBSERVED" | "SYNTHETIC" | "DERIVED" | "SIMULATED") ||
                            "SYNTHETIC"
                          }
                        />
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </GlassCard>
          )}

          {/* Behavioral Radar & Global Feature Importance */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {/* Radar Profile */}
            <GlassCard className="p-5">
              <SectionTitle
                title="Customer Behavioral Trait Dimensions"
                subtitle="Relative trait intensity scores indexed across population distributions (0–100)"
              />
              <div className="h-[280px]">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={radarData}>
                    <PolarGrid stroke="#e2e8f0" />
                    <PolarAngleAxis dataKey="trait" tick={{ fill: "#475569", fontSize: 11 }} />
                    <PolarRadiusAxis
                      angle={30}
                      domain={[0, 100]}
                      tick={{ fill: "#94a3b8", fontSize: 10 }}
                    />
                    <Radar
                      name="Customer Trait"
                      dataKey="value"
                      stroke={TEAL_ACCENT}
                      fill={TEAL_ACCENT}
                      fillOpacity={0.2}
                      strokeWidth={2}
                    />
                    <Tooltip contentStyle={tooltipStyle} />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
              <div className="grid grid-cols-3 gap-2 mt-2">
                {data.radar.map((pt) => (
                  <div
                    key={pt.trait}
                    className="p-2 rounded border border-border bg-slate-50 text-center"
                  >
                    <div className="text-[10px] text-muted-foreground uppercase">{pt.trait}</div>
                    <div className="font-mono font-semibold text-xs text-slate-800 mt-0.5">
                      {pt.value.toFixed(1)}
                    </div>
                  </div>
                ))}
              </div>
            </GlassCard>

            {/* Model Feature Importance */}
            <GlassCard className="p-5">
              <SectionTitle
                title="Model Feature Contributions"
                subtitle="Global feature weights informing the XGBoost V2 propensity score"
              />
              <div className="space-y-3 mt-4">
                {data.featureImportance.map((f) => {
                  const pctWidth = (f.weight / maxFeatureWeight) * 100;
                  return (
                    <div key={f.feature} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-700">{f.feature}</span>
                        <span className="font-mono text-muted-foreground font-semibold">
                          {(f.weight * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="h-1.5 w-full bg-slate-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-teal-700 rounded-full"
                          style={{ width: `${pctWidth}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
              <p className="mt-5 text-[11px] text-muted-foreground pt-3 border-t border-border">
                Weights represent global model gain importance across the trained ensemble, ensuring
                transparent reasoning behind scoring factors.
              </p>
            </GlassCard>
          </div>

          {/* Observed Event History Timeline Table */}
          <GlassCard className="p-5">
            <div className="flex items-center justify-between mb-2">
              <SectionTitle
                title="Empirical Event Sequence (Observed Timeline)"
                subtitle="Chronological log of real RetailRocket web events for this visitor"
              />
              <ProvenanceBadge type="OBSERVED" />
            </div>

            {data.timeline.length === 0 ? (
              <div className="py-8 text-center text-xs text-muted-foreground">
                No recorded event history exists for this visitor identity.
              </div>
            ) : (
              <div className="overflow-x-auto mt-2">
                <table className="w-full text-xs">
                  <thead>
                    <tr className="border-b border-border text-muted-foreground">
                      <th className="text-left font-semibold py-2">Event Type</th>
                      <th className="text-left font-semibold py-2">Item ID</th>
                      <th className="text-left font-semibold py-2">Channel</th>
                      <th className="text-left font-semibold py-2">Date</th>
                      <th className="text-right font-semibold py-2">Timestamp</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border/60">
                    {data.timeline.map((evt, idx) => {
                      const Icon = eventIcon(evt.event);
                      return (
                        <tr key={idx} className="hover:bg-slate-50/70 transition-colors">
                          <td className="py-2.5">
                            <div className="flex items-center gap-2">
                              <div className="w-6 h-6 rounded bg-slate-100 grid place-items-center text-slate-700">
                                <Icon className="w-3.5 h-3.5" />
                              </div>
                              <span className="font-medium text-slate-800 capitalize">
                                {evt.event}
                              </span>
                            </div>
                          </td>
                          <td className="py-2.5 font-mono text-slate-700">Item #{evt.itemId}</td>
                          <td className="py-2.5 text-muted-foreground">
                            {evt.channel || "Web (Online Store)"}
                          </td>
                          <td className="py-2.5 text-slate-700 font-mono text-[11px]">
                            {evt.date}
                          </td>
                          <td className="py-2.5 text-right font-mono text-slate-600 text-[11px]">
                            {evt.time}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </GlassCard>

          {/* Ranked Personalized Recommendations */}
          <GlassCard className="p-5">
            <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
              <SectionTitle
                title="Personalized Catalog Recommendations"
                subtitle="Ranked candidate items generated by the Hybrid Recommender (Collaborative + Segment + Popularity)"
              />
              <ProvenanceBadge type="DERIVED" />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 mt-3">
              {data.recommendations.map((rec) => (
                <div
                  key={`${rec.rank}-${rec.itemId}`}
                  className="p-3.5 rounded-md border border-border bg-slate-50/50 hover:bg-slate-100/60 transition-colors flex flex-col justify-between space-y-2"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="w-6 h-6 rounded bg-teal-800 text-white font-mono text-xs font-semibold grid place-items-center">
                        #{rec.rank}
                      </span>
                      <div>
                        <div className="font-mono font-semibold text-xs text-foreground">
                          Item #{rec.itemId}
                        </div>
                        <span className="text-[10px] text-muted-foreground uppercase tracking-wider">
                          {rec.tag}
                        </span>
                      </div>
                    </div>
                    <Chip tone="default">{rec.source}</Chip>
                  </div>
                  <p className="text-[11px] text-slate-600 leading-relaxed">{rec.reason}</p>
                </div>
              ))}
            </div>

            <div className="mt-4 p-3 rounded-md bg-amber-50/80 border border-amber-200 flex items-start gap-2 text-xs text-amber-900">
              <Package className="w-4 h-4 text-amber-700 mt-0.5 shrink-0" />
              <div>
                <strong>Catalog Integrity Notice:</strong> RetailRocket tracks items by anonymous
                numerical item IDs without publishing product titles, categories, or prices.
                Recommended items reflect empirical co-occurrence and cohort ranking without
                fabricated catalog attributes.
              </div>
            </div>
          </GlassCard>
        </div>
      )}
    </div>
  );
}
