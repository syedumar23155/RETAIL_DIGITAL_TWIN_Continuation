import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useState, useRef } from "react";
import {
  GlassCard,
  PageHeader,
  SectionTitle,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import {
  useSimulatorSamples,
  useScenario,
  useMonteCarloSimulation,
  useInterventions,
  useReplayStatus,
  useRecentEvents,
  useLearnedJourney,
  useExperimentHistory,
  type ScenarioInput,
  type ChannelKey,
  type ChannelInput,
  type SimulatorData,
  type LearnedJourneyResult,
} from "@/hooks/use-simulator";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ErrorBar,
} from "recharts";
import {
  Eye,
  ShoppingCart,
  RotateCcw,
  Sparkles,
  Target,
  Globe,
  Smartphone,
  Store,
  Layers,
  Play,
  Square,
  Radio,
  Shuffle,
  ChevronRight,
  Database,
  ArrowRight,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";
import { apiPost, API_BASE_URL, getAuthHeaders } from "@/lib/api";

export const Route = createFileRoute("/simulator")({
  component: JourneySimulator,
});

type TabKey = "omnichannel" | "learned" | "markov" | "counterfactual" | "stream";

const CHANNEL_ORDER: ChannelKey[] = ["web", "app", "store"];

const CHANNEL_META: Record<
  ChannelKey,
  { icon: typeof Globe; label: string; provenance: "OBSERVED" | "SYNTHETIC" }
> = {
  web: { icon: Globe, label: "Online Store (Web)", provenance: "OBSERVED" },
  app: { icon: Smartphone, label: "Mobile App Touchpoint", provenance: "SYNTHETIC" },
  store: { icon: Store, label: "In-Store & POS Touchpoint", provenance: "SYNTHETIC" },
};

function useDebounced<T>(value: T, ms = 250): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return debounced;
}

function SamplePathPlayback({ paths }: { paths: LearnedJourneyResult["samplePaths"] }) {
  const [activeStep, setActiveStep] = useState(0);
  const stepCount = Math.max(1, ...paths.map((path) => path.length));

  useEffect(() => {
    setActiveStep(0);
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = window.setInterval(() => {
      setActiveStep((step) => (step + 1) % stepCount);
    }, 700);
    return () => window.clearInterval(timer);
  }, [paths, stepCount]);

  if (paths.length === 0) {
    return <p className="mt-4 text-xs text-muted-foreground">No sample paths were returned.</p>;
  }

  return (
    <div className="mt-5 border-t border-border pt-4">
      <div className="mb-3 flex items-center justify-between gap-3">
        <div className="text-[10px] uppercase tracking-wider font-semibold text-muted-foreground">
          Sampled paths
        </div>
        <ProvenanceBadge type="SIMULATED" />
      </div>
      <div className="space-y-2">
        {paths.slice(0, 5).map((path, pathIndex) => (
          <div
            key={`${pathIndex}-${path.join("-")}`}
            className="flex flex-wrap items-center gap-1.5"
          >
            {path.map((state, stateIndex) => (
              <span
                key={`${state}-${stateIndex}`}
                className={`rounded border px-2 py-1 font-mono text-[10px] motion-safe:transition-colors motion-reduce:transition-none ${
                  stateIndex === activeStep
                    ? "border-primary bg-primary text-primary-foreground"
                    : "border-border bg-background text-muted-foreground"
                }`}
              >
                {state}
              </span>
            ))}
          </div>
        ))}
      </div>
      <p className="mt-3 text-[11px] text-muted-foreground">
        Highlight advances through API-returned sample paths. Reduced-motion settings keep the paths
        static.
      </p>
    </div>
  );
}

function JourneySimulator() {
  const samples = useSimulatorSamples();
  const [activeTab, setActiveTab] = useState<TabKey>("omnichannel");

  const [id, setId] = useState<number | null>(null);
  const [idInput, setIdInput] = useState("");
  const [draft, setDraft] = useState<ScenarioInput | null>(null);
  const committed = useDebounced(draft, 250);

  // Default to the first sample customer once presets load
  useEffect(() => {
    if (id == null && samples.data?.samples.length) {
      setId(samples.data.samples[0].rawId);
    }
  }, [samples.data, id]);

  // Reset draft when customer changes
  useEffect(() => {
    setDraft(null);
  }, [id]);

  // Tab 1: Omnichannel Scenario query
  const scenarioQuery = useScenario(id, committed);
  const scenarioData = scenarioQuery.data;

  const baselineScenario = (d: SimulatorData): ScenarioInput => ({
    channels: {
      web: { views: d.baseline.views, carts: d.baseline.carts },
      app: { views: 0, carts: 0 },
      store: { views: 0, carts: 0 },
    },
  });

  useEffect(() => {
    if (scenarioData && draft == null) setDraft(baselineScenario(scenarioData));
  }, [scenarioData, draft]);

  const setChannel = (key: ChannelKey, patch: Partial<ChannelInput>) =>
    setDraft((d) =>
      d == null ? d : { channels: { ...d.channels, [key]: { ...d.channels[key], ...patch } } },
    );

  const resetScenario = () => {
    if (scenarioData) setDraft(baselineScenario(scenarioData));
  };

  const loadId = () => {
    const n = parseInt(idInput.trim().replace(/^C-/i, ""), 10);
    if (!Number.isNaN(n) && n > 0) setId(n);
  };

  // Tab 2: Monte Carlo Stochastic Simulation options
  const [mcPolicy, setMcPolicy] = useState("NONE");
  const [mcRuns, setMcRuns] = useState(100);
  const [mcSteps, setMcSteps] = useState(15);
  const mcQuery = useMonteCarloSimulation(
    id,
    {
      numSimulations: mcRuns,
      maxSteps: mcSteps,
      intervention: mcPolicy,
    },
    activeTab === "markov",
  );

  const [learnedRuns, setLearnedRuns] = useState(100);
  const [learnedSteps, setLearnedSteps] = useState(15);
  const [learnedSeed, setLearnedSeed] = useState(2026);
  const [learnedGap, setLearnedGap] = useState(1800);
  const [learnedIntervention, setLearnedIntervention] = useState("NONE");
  const learnedQuery = useLearnedJourney(
    id,
    {
      numRuns: learnedRuns,
      maxSteps: learnedSteps,
      seed: learnedSeed,
      sessionGapSeconds: learnedGap,
      intervention: learnedIntervention,
    },
    activeTab === "learned",
  );
  const learnedBaselineQuery = useLearnedJourney(
    id,
    {
      numRuns: learnedRuns,
      maxSteps: learnedSteps,
      seed: learnedSeed,
      sessionGapSeconds: learnedGap,
      intervention: "NONE",
    },
    activeTab === "learned" && learnedIntervention !== "NONE",
  );
  const learnedBaseline =
    learnedIntervention === "NONE" ? learnedQuery.data : learnedBaselineQuery.data;
  const experimentHistoryQuery = useExperimentHistory(activeTab === "learned");

  // Tab 3: Counterfactual Policy Interventions query
  const interventionsQuery = useInterventions(id, activeTab === "counterfactual");

  // Tab 4: SSE Stream & Replay Worker state
  const [sseConnected, setSseConnected] = useState(false);
  const [streamChannelFilter, setStreamChannelFilter] = useState<string>("ALL");
  const [streamProvFilter, setStreamProvFilter] = useState<string>("ALL");
  const [streamEvents, setStreamEvents] = useState<
    Array<{ type: string; timestamp: number; data?: Record<string, unknown> }>
  >([]);
  const eventStreamRef = useRef<AbortController | null>(null);

  const replayStatusQuery = useReplayStatus(activeTab === "stream");
  const recentEventsQuery = useRecentEvents(activeTab === "stream");

  const toggleSse = () => {
    if (eventStreamRef.current) {
      eventStreamRef.current.abort();
      eventStreamRef.current = null;
      setSseConnected(false);
      return;
    }

    const controller = new AbortController();
    eventStreamRef.current = controller;
    void (async () => {
      try {
        const headers = getAuthHeaders();
        headers.Accept = "text/event-stream";
        const response = await fetch(`${API_BASE_URL}/api/stream/events`, {
          headers,
          signal: controller.signal,
        });
        if (!response.ok) {
          throw new Error(`SSE request failed: ${response.status} ${response.statusText}`);
        }
        if (!response.body) {
          throw new Error("SSE response does not support streaming.");
        }

        setSseConnected(true);
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (!controller.signal.aborted) {
          const { done, value } = await reader.read();
          buffer += decoder.decode(value, { stream: !done }).replace(/\r\n/g, "\n");
          let boundary = buffer.indexOf("\n\n");
          while (boundary >= 0) {
            const block = buffer.slice(0, boundary);
            buffer = buffer.slice(boundary + 2);
            const data = block
              .split("\n")
              .filter((line) => line.startsWith("data:"))
              .map((line) => line.slice(5).trimStart())
              .join("\n");
            if (data) {
              try {
                const parsed = JSON.parse(data);
                setStreamEvents((prev) => [parsed, ...prev.slice(0, 49)]);
              } catch {
                // Ignore malformed frames; keep the stream alive.
              }
            }
            boundary = buffer.indexOf("\n\n");
          }
          if (done) break;
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          console.error("SSE connection failed:", err);
        }
      } finally {
        if (eventStreamRef.current === controller) {
          eventStreamRef.current = null;
          setSseConnected(false);
        }
      }
    })();
  };

  useEffect(() => {
    return () => {
      const controller = eventStreamRef.current;
      eventStreamRef.current = null;
      controller?.abort();
    };
  }, []);

  const [replayLoading, setReplayLoading] = useState(false);
  const startReplay = async () => {
    setReplayLoading(true);
    try {
      await apiPost("/api/replay/start", { visitorId: id, speed: 10, limit: 100 });
      replayStatusQuery.refetch();
    } catch (err) {
      console.error(err);
    } finally {
      setReplayLoading(false);
    }
  };

  const stopReplay = async () => {
    setReplayLoading(true);
    try {
      await apiPost("/api/replay/stop");
      replayStatusQuery.refetch();
    } catch (err) {
      console.error(err);
    } finally {
      setReplayLoading(false);
    }
  };

  const bViews = scenarioData?.baseline.views ?? 0;
  const bCarts = scenarioData?.baseline.carts ?? 0;
  const viewsMax = Math.max(50, Math.ceil((bViews * 2) / 10) * 10);
  const cartsMax = Math.max(20, Math.ceil((bCarts * 2) / 5) * 5);

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="Simulation & Scenario Workspace"
        title="Customer Journey Simulation & Policy Lab"
        description="Run counterfactual simulations, evaluate what-if omnichannel scenarios, test stochastic Markov transitions, and monitor real-time event streams."
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="SIMULATED" />
            <Chip tone="default">
              <Shuffle className="w-3.5 h-3.5 text-slate-500" />
              <span>Markov Engine & XGBoost</span>
            </Chip>
          </div>
        }
      />

      {/* Customer Selector & Quick Switcher */}
      <GlassCard className="p-4 sm:p-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex-1 max-w-lg">
            <label
              htmlFor="simVisitorInput"
              className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1.5"
            >
              Active Digital Twin Identity
            </label>
            <div className="flex gap-2">
              <input
                id="simVisitorInput"
                type="text"
                placeholder="Enter visitor ID (e.g. 1150086)..."
                value={idInput}
                onChange={(e) => setIdInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && loadId()}
                className="flex-1 rounded-md border border-border bg-slate-50 px-3 py-1.5 text-xs font-mono focus:bg-white focus:outline-none focus:ring-1 focus:ring-teal-700 transition"
              />
              <button
                onClick={loadId}
                className="px-3.5 py-1.5 rounded-md bg-teal-800 text-white text-xs font-medium hover:bg-teal-900 transition"
              >
                Load Twin
              </button>
            </div>
          </div>

          {/* Sample Presets */}
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-xs text-muted-foreground mr-1">Presets:</span>
            {samples.data?.samples.map((s) => (
              <button
                key={s.rawId}
                onClick={() => {
                  setId(s.rawId);
                  setIdInput(String(s.rawId));
                }}
                className={`text-xs px-2.5 py-1 rounded border transition-colors ${
                  id === s.rawId
                    ? "bg-teal-800 text-white border-teal-800"
                    : "bg-slate-50 text-slate-700 border-border hover:bg-slate-100"
                }`}
              >
                {s.segment} <span className="font-mono text-[11px] opacity-70">({s.rawId})</span>
              </button>
            ))}
          </div>
        </div>
      </GlassCard>

      {/* Simulation Workspace Mode Tabs */}
      <div className="flex flex-wrap items-center gap-1.5 border-b border-border pb-2 text-xs">
        {[
          { key: "omnichannel", label: "1. Omnichannel Scenario Lab", icon: Layers },
          { key: "learned", label: "2. Learned Journey Engine", icon: Shuffle },
          { key: "markov", label: "3. Legacy Monte Carlo", icon: Shuffle },
          { key: "counterfactual", label: "4. Policy Comparison", icon: Target },
          { key: "stream", label: "5. Event Stream & Replay", icon: Radio },
        ].map((tab) => {
          const Icon = tab.icon;
          const active = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as TabKey)}
              className={`flex items-center gap-2 px-3.5 py-2 rounded-md font-medium transition-colors ${
                active
                  ? "bg-teal-800 text-white shadow-2xs font-semibold"
                  : "bg-slate-50 text-slate-700 border border-border hover:bg-slate-100"
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* TAB 1: OMNICHANNEL SCENARIO LAB */}
      {activeTab === "omnichannel" && (
        <div className="space-y-6">
          {scenarioQuery.isLoading && (
            <GlassCard className="p-8 text-center text-xs text-muted-foreground">
              Evaluating omnichannel scenario feature attributionâ€¦
            </GlassCard>
          )}

          {scenarioData && draft && (
            <div className="space-y-5">
              <GlassCard className="overflow-hidden border-primary/20 bg-card p-0">
                <div className="grid grid-cols-1 lg:grid-cols-[1fr_auto_1fr] items-stretch">
                  <div className="p-5 sm:p-6 border-b lg:border-b-0 lg:border-r border-border">
                    <div className="text-[10px] uppercase tracking-[0.18em] font-semibold text-muted-foreground">
                      Baseline policy
                    </div>
                    <div className="mt-3 flex items-end gap-3">
                      <div className="font-mono text-4xl sm:text-5xl font-semibold tracking-tight text-foreground">
                        {(scenarioData.baseline.buyProbability * 100).toFixed(2)}%
                      </div>
                      <div className="pb-1.5 text-xs text-muted-foreground">
                        observed twin probability
                      </div>
                    </div>
                    <div className="mt-5 flex items-center gap-2">
                      {scenarioData.journey.slice(0, 5).map((step, index) => (
                        <div key={`${step.step}-${step.label}`} className="flex items-center gap-2">
                          <div className="h-2 w-2 rounded-full bg-muted-foreground/50" />
                          {index < Math.min(scenarioData.journey.length, 5) - 1 && (
                            <div className="h-px w-8 sm:w-12 bg-border" />
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                  <div className="grid place-items-center px-5 py-4 lg:py-0">
                    <div
                      className={`rounded-full border px-4 py-3 text-center transition-all duration-500 ${
                        scenarioData.delta.percentagePoints >= 0
                          ? "border-emerald-300 bg-emerald-50 text-emerald-800"
                          : "border-rose-300 bg-rose-50 text-rose-800"
                      }`}
                    >
                      <div className="text-[10px] uppercase tracking-wider font-semibold">
                        intervention
                      </div>
                      <div className="mt-1 font-mono text-lg font-bold">
                        {scenarioData.delta.percentagePoints >= 0 ? "+" : ""}
                        {scenarioData.delta.percentagePoints.toFixed(2)} pp
                      </div>
                    </div>
                  </div>
                  <div className="p-5 sm:p-6 border-t lg:border-t-0 lg:border-l border-border">
                    <div className="text-[10px] uppercase tracking-[0.18em] font-semibold text-primary">
                      Intervention policy
                    </div>
                    <div className="mt-3 flex items-end gap-3">
                      <div className="font-mono text-4xl sm:text-5xl font-semibold tracking-tight text-primary transition-all duration-500">
                        {(scenarioData.prediction.buyProbability * 100).toFixed(2)}%
                      </div>
                      <div className="pb-1.5 text-xs text-muted-foreground">
                        re-scored probability
                      </div>
                    </div>
                    <div className="mt-5 text-xs text-muted-foreground">
                      {scenarioData.omnichannel.channelsUsed} touchpoint channels Â·{" "}
                      {scenarioData.omnichannel.totalEvents} simulated events
                    </div>
                  </div>
                </div>
              </GlassCard>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                {/* Left Column: Interactive Channel Controls */}
                <GlassCard className="p-5 flex flex-col justify-between">
                  <div>
                    <div className="flex items-center justify-between pb-3 border-b border-border">
                      <SectionTitle
                        title="Channel Touchpoint Sliders"
                        subtitle="Simulate visits and basket additions across digital and physical touchpoints"
                      />
                      <button
                        onClick={resetScenario}
                        className="text-xs text-teal-800 hover:underline flex items-center gap-1"
                        title="Reset touchpoints to observed web baseline"
                      >
                        <RotateCcw className="w-3 h-3" />
                        <span>Reset</span>
                      </button>
                    </div>

                    <div className="space-y-4 mt-4">
                      {CHANNEL_ORDER.map((chKey) => {
                        const meta = CHANNEL_META[chKey];
                        const Icon = meta.icon;
                        const viewsVal = draft.channels[chKey].views;
                        const cartsVal = draft.channels[chKey].carts;

                        return (
                          <div
                            key={chKey}
                            className="p-3.5 rounded-md border border-border bg-slate-50/60 space-y-3"
                          >
                            <div className="flex items-center justify-between">
                              <div className="flex items-center gap-2">
                                <div className="w-6 h-6 rounded bg-slate-200 grid place-items-center text-slate-700">
                                  <Icon className="w-3.5 h-3.5" />
                                </div>
                                <span className="text-xs font-semibold text-slate-900">
                                  {meta.label}
                                </span>
                              </div>
                              <ProvenanceBadge type={meta.provenance} />
                            </div>

                            {/* Views Slider */}
                            <div>
                              <div className="flex justify-between text-[11px] text-slate-600 mb-1">
                                <span>Page Views / Touchpoints</span>
                                <strong className="font-mono text-slate-900">{viewsVal}</strong>
                              </div>
                              <input
                                type="range"
                                min={0}
                                max={viewsMax}
                                value={viewsVal}
                                onChange={(e) =>
                                  setChannel(chKey, { views: Number(e.target.value) })
                                }
                                className="w-full accent-teal-700 cursor-pointer"
                                aria-label={`${meta.label} views`}
                              />
                            </div>

                            {/* Carts Slider */}
                            <div>
                              <div className="flex justify-between text-[11px] text-slate-600 mb-1">
                                <span>Add-to-Cart Actions</span>
                                <strong className="font-mono text-slate-900">{cartsVal}</strong>
                              </div>
                              <input
                                type="range"
                                min={0}
                                max={cartsMax}
                                value={cartsVal}
                                onChange={(e) =>
                                  setChannel(chKey, { carts: Number(e.target.value) })
                                }
                                className="w-full accent-teal-700 cursor-pointer"
                                aria-label={`${meta.label} carts`}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  <p className="mt-4 text-[10px] text-muted-foreground pt-3 border-t border-border">
                    Online store represents observed RetailRocket history. Mobile App and In-Store
                    touchpoints are hypothetical scenario inputs evaluated by XGBoost V2.
                  </p>
                </GlassCard>

                {/* Middle & Right: Model Outcome & Channel Attribution */}
                <div className="lg:col-span-2 space-y-5">
                  {/* Propensity Delta Comparison Card */}
                  <GlassCard className="p-5">
                    <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-border">
                      <div>
                        <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                          Live Scenario Re-Scoring
                        </span>
                        <h3 className="text-base font-bold text-slate-900">
                          Unified Digital Twin Response
                        </h3>
                      </div>
                      <Chip
                        tone={scenarioData.prediction.predictedBuyer === 1 ? "emerald" : "default"}
                      >
                        {scenarioData.prediction.predictedBuyer === 1
                          ? "Predicted Buyer"
                          : "Predicted Non-Buyer"}
                      </Chip>
                    </div>

                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4">
                      <div className="p-3 rounded-md bg-slate-50 border border-border">
                        <span className="text-[10px] text-muted-foreground uppercase font-semibold block">
                          Baseline P(Buy)
                        </span>
                        <span className="text-xl font-bold font-mono text-slate-700 mt-1 block">
                          {(scenarioData.baseline.buyProbability * 100).toFixed(2)}%
                        </span>
                        <span className="text-[10px] text-muted-foreground">Observed baseline</span>
                      </div>
                      <div className="p-3 rounded-md bg-teal-50/70 border border-teal-200">
                        <span className="text-[10px] text-teal-800 uppercase font-semibold block">
                          Simulated P(Buy)
                        </span>
                        <span className="text-xl font-bold font-mono text-teal-900 mt-1 block">
                          {(scenarioData.prediction.buyProbability * 100).toFixed(2)}%
                        </span>
                        <span className="text-[10px] text-teal-700">Re-scored outcome</span>
                      </div>
                      <div className="p-3 rounded-md bg-slate-50 border border-border">
                        <span className="text-[10px] text-muted-foreground uppercase font-semibold block">
                          Probability Lift
                        </span>
                        <span
                          className={`text-xl font-bold font-mono mt-1 block ${
                            scenarioData.delta.percentagePoints >= 0
                              ? "text-emerald-700"
                              : "text-rose-700"
                          }`}
                        >
                          {scenarioData.delta.percentagePoints >= 0 ? "+" : ""}
                          {scenarioData.delta.percentagePoints.toFixed(2)}%
                        </span>
                        <span className="text-[10px] text-muted-foreground">Percentage points</span>
                      </div>
                      <div className="p-3 rounded-md bg-slate-50 border border-border">
                        <span className="text-[10px] text-muted-foreground uppercase font-semibold block">
                          Decision Threshold
                        </span>
                        <span className="text-xl font-bold font-mono text-slate-900 mt-1 block">
                          {(scenarioData.prediction.threshold * 100).toFixed(2)}%
                        </span>
                        <span className="text-[10px] text-muted-foreground">F1 Cutoff</span>
                      </div>
                    </div>

                    <div className="mt-4 p-3 rounded-md bg-slate-50 border border-border text-xs text-slate-700 leading-relaxed">
                      <strong>Interpretation:</strong> {scenarioData.narrative}
                    </div>
                  </GlassCard>

                  {/* Leave-One-Out Channel Attribution Table */}
                  <GlassCard className="p-5">
                    <SectionTitle
                      title="Leave-One-Out Touchpoint Attribution"
                      subtitle="Calculated by dropping each touchpoint from the feature vector and re-scoring inference with XGBoost"
                    />
                    <div className="overflow-x-auto mt-2">
                      <table className="w-full text-xs">
                        <thead>
                          <tr className="border-b border-border text-muted-foreground">
                            <th className="text-left font-semibold py-2">Touchpoint Channel</th>
                            <th className="text-right font-semibold py-2">Views</th>
                            <th className="text-right font-semibold py-2">Carts</th>
                            <th className="text-right font-semibold py-2">Event Share</th>
                            <th className="text-right font-semibold py-2">Score Without Channel</th>
                            <th className="text-right font-semibold py-2">Attributed Impact</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-border/60">
                          {scenarioData.channels.map((ch) => (
                            <tr key={ch.key} className="hover:bg-slate-50 transition-colors">
                              <td className="py-2.5 font-medium text-slate-800 flex items-center gap-2">
                                <span>{ch.label}</span>
                                <ProvenanceBadge type={ch.observed ? "OBSERVED" : "SYNTHETIC"} />
                              </td>
                              <td className="py-2.5 text-right font-mono text-slate-700">
                                {ch.views}
                              </td>
                              <td className="py-2.5 text-right font-mono text-slate-700">
                                {ch.carts}
                              </td>
                              <td className="py-2.5 text-right font-mono text-slate-700">
                                {ch.sharePct}%
                              </td>
                              <td className="py-2.5 text-right font-mono text-slate-600">
                                {(ch.probabilityWithout * 100).toFixed(2)}%
                              </td>
                              <td className="py-2.5 text-right font-mono font-bold text-teal-800">
                                {ch.attributionPoints >= 0
                                  ? `+${ch.attributionPoints.toFixed(2)}%`
                                  : `${ch.attributionPoints.toFixed(2)}%`}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </GlassCard>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: DATA-TRAINED LEARNED JOURNEY ENGINE */}
      {activeTab === "learned" && (
        <div className="space-y-6">
          <GlassCard className="p-5">
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-3 items-end">
              <div>
                <label
                  htmlFor="learnedRuns"
                  className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                >
                  Monte Carlo runs
                </label>
                <select
                  id="learnedRuns"
                  value={learnedRuns}
                  onChange={(e) => setLearnedRuns(Number(e.target.value))}
                  className="w-full h-9 px-2.5 rounded-md border border-border bg-card text-xs font-mono"
                >
                  <option value={50}>50 runs</option>
                  <option value={100}>100 runs</option>
                  <option value={200}>200 runs</option>
                  <option value={500}>500 runs</option>
                </select>
              </div>
              <div>
                <label
                  htmlFor="learnedSteps"
                  className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                >
                  Maximum steps
                </label>
                <select
                  id="learnedSteps"
                  value={learnedSteps}
                  onChange={(e) => setLearnedSteps(Number(e.target.value))}
                  className="w-full h-9 px-2.5 rounded-md border border-border bg-card text-xs font-mono"
                >
                  <option value={10}>10 steps</option>
                  <option value={15}>15 steps</option>
                  <option value={25}>25 steps</option>
                </select>
              </div>
              <div>
                <label
                  htmlFor="learnedGap"
                  className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                >
                  Session gap
                </label>
                <select
                  id="learnedGap"
                  value={learnedGap}
                  onChange={(e) => setLearnedGap(Number(e.target.value))}
                  className="w-full h-9 px-2.5 rounded-md border border-border bg-card text-xs font-mono"
                >
                  <option value={900}>15 minutes</option>
                  <option value={1800}>30 minutes</option>
                  <option value={3600}>60 minutes</option>
                </select>
              </div>
              <div>
                <label
                  htmlFor="learnedSeed"
                  className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                >
                  Reproducible seed
                </label>
                <input
                  id="learnedSeed"
                  type="number"
                  min={0}
                  max={2147483647}
                  value={learnedSeed}
                  onChange={(e) => setLearnedSeed(Number(e.target.value))}
                  className="w-full h-9 px-2.5 rounded-md border border-border bg-card text-xs font-mono"
                />
              </div>
              <div>
                <label
                  htmlFor="learnedIntervention"
                  className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                >
                  Intervention
                </label>
                <select
                  id="learnedIntervention"
                  value={learnedIntervention}
                  onChange={(e) => setLearnedIntervention(e.target.value)}
                  className="w-full h-9 px-2.5 rounded-md border border-border bg-card text-xs"
                >
                  <option value="NONE">No intervention</option>
                  <option value="RE_ENGAGEMENT">Cart re-engagement</option>
                  <option value="DISCOVERY">Discovery improvement</option>
                  <option value="RECOMMENDATION">Recommendation policy</option>
                </select>
              </div>
            </div>
            <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
              <div className="text-xs text-muted-foreground">
                Matrices are fit from events before{" "}
                <span className="font-mono text-foreground">
                  {learnedQuery.data?.trainCutoff ?? "2015-09-01"}
                </span>
              </div>
              <button
                type="button"
                onClick={() => learnedQuery.refetch()}
                disabled={learnedQuery.isFetching}
                className="h-9 px-4 rounded-md bg-primary text-primary-foreground text-xs font-semibold inline-flex items-center gap-2"
              >
                {learnedQuery.isFetching ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Play className="w-3.5 h-3.5" />
                )}
                Run learned simulation
              </button>
            </div>
          </GlassCard>

          {learnedQuery.isLoading && (
            <GlassCard className="p-10 text-center text-xs text-muted-foreground">
              Fitting session transitions and running seeded Monte Carlo pathsâ€¦
            </GlassCard>
          )}

          {learnedQuery.isError && (
            <GlassCard className="p-5 border-l-4 border-l-rose-600">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <h3 className="text-sm font-semibold">Simulation unavailable</h3>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {learnedQuery.error instanceof Error
                      ? learnedQuery.error.message
                      : "The journey API returned an error."}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => learnedQuery.refetch()}
                  className="h-9 px-3 rounded-md border border-border text-xs font-semibold"
                >
                  Retry
                </button>
              </div>
            </GlassCard>
          )}

          {learnedIntervention !== "NONE" && (
            <GlassCard className="p-4 border-l-4 border-l-amber-500">
              <div className="flex items-start gap-3">
                <AlertCircle className="w-4 h-4 text-amber-700 mt-0.5" />
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="text-xs font-semibold text-amber-900">
                      Hypothetical assumption
                    </h3>
                    <ProvenanceBadge type="ASSUMED" />
                  </div>
                  <p className="mt-1 text-xs text-muted-foreground">
                    This policy parameter is not causal or empirically estimated. Its result is
                    scenario analysis only.
                  </p>
                </div>
              </div>
            </GlassCard>
          )}

          {learnedQuery.data && (
            <div className="space-y-5">
              <div className="rounded-md border border-amber-300 bg-amber-50 px-4 py-3 text-xs text-amber-950">
                <div className="flex items-center gap-2 font-semibold">
                  <ProvenanceBadge type="SIMULATED" />
                  Hypothetical scenario analysis
                </div>
                <p className="mt-1">
                  These seeded paths are model output. An intervention comparison uses the same
                  visitor, run count, horizon, session gap, and seed; it does not estimate causal
                  impact.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <GlassCard className="p-5 border-l-4 border-l-slate-500">
                  <div className="flex items-center justify-between gap-2">
                    <div className="text-[10px] uppercase tracking-wider font-semibold text-muted-foreground">
                      Baseline conversion
                    </div>
                    <ProvenanceBadge type="SIMULATED" />
                  </div>
                  {learnedBaseline ? (
                    <>
                      <div className="mt-2 font-mono text-3xl font-semibold text-foreground">
                        {(learnedBaseline.metrics.conversionProbability * 100).toFixed(1)}%
                      </div>
                      <div className="mt-1 text-xs text-muted-foreground">
                        95% interval {(learnedBaseline.metrics.conversionCiLow * 100).toFixed(1)}â€“
                        {(learnedBaseline.metrics.conversionCiHigh * 100).toFixed(1)}%
                      </div>
                    </>
                  ) : (
                    <div className="mt-3 text-xs text-muted-foreground">
                      {learnedBaselineQuery.isLoading
                        ? "Running matching baseline pathsâ€¦"
                        : "Baseline comparison unavailable."}
                    </div>
                  )}
                </GlassCard>
                <GlassCard className="p-5 border-l-4 border-l-emerald-600">
                  <div className="text-[10px] uppercase tracking-wider font-semibold text-muted-foreground">
                    Scenario conversion
                  </div>
                  <div className="mt-2 font-mono text-3xl font-semibold text-emerald-700">
                    {(learnedQuery.data.metrics.conversionProbability * 100).toFixed(1)}%
                  </div>
                  <div className="mt-1 text-xs text-muted-foreground">
                    95% interval {(learnedQuery.data.metrics.conversionCiLow * 100).toFixed(1)}â€“
                    {(learnedQuery.data.metrics.conversionCiHigh * 100).toFixed(1)}%
                  </div>
                </GlassCard>
                <GlassCard className="p-5 border-l-4 border-l-rose-600">
                  <div className="text-[10px] uppercase tracking-wider font-semibold text-muted-foreground">
                    Inferred abandonment
                  </div>
                  <div className="mt-2 font-mono text-3xl font-semibold text-rose-700">
                    {(learnedQuery.data.metrics.abandonmentProbability * 100).toFixed(1)}%
                  </div>
                  <div className="mt-1 text-xs text-muted-foreground">
                    {learnedQuery.data.outcomes.abandoned} of {learnedQuery.data.numRuns} paths
                  </div>
                </GlassCard>
                <GlassCard className="p-5">
                  <div className="flex items-center justify-between gap-2">
                    <div className="text-[10px] uppercase tracking-wider font-semibold text-muted-foreground">
                      Difference vs baseline
                    </div>
                    <ProvenanceBadge type="SIMULATED" />
                  </div>
                  {learnedBaseline ? (
                    <>
                      <div className="mt-2 font-mono text-3xl font-semibold text-foreground">
                        {(
                          (learnedQuery.data.metrics.conversionProbability -
                            learnedBaseline.metrics.conversionProbability) *
                          100
                        ).toFixed(1)}
                        <span className="text-base"> pp</span>
                      </div>
                      <div className="mt-1 text-xs text-muted-foreground">
                        Seed {learnedQuery.data.seed} Â· {learnedQuery.data.backoff}
                      </div>
                      <p className="mt-3 text-xs text-muted-foreground">
                        {learnedIntervention === "NONE"
                          ? "The baseline run samples likely journeys from transitions learned before the displayed cutoff."
                          : `Under the stated assumed ${learnedQuery.data.intervention.name.toLowerCase()} parameter, the model's simulated conversion frequency is ${Math.abs((learnedQuery.data.metrics.conversionProbability - learnedBaseline.metrics.conversionProbability) * 100).toFixed(1)} percentage points ${learnedQuery.data.metrics.conversionProbability >= learnedBaseline.metrics.conversionProbability ? "above" : "below"} its matched baseline. This is not a causal estimate.`}
                      </p>
                    </>
                  ) : (
                    <div className="mt-3 text-xs text-muted-foreground">Waiting for baseline.</div>
                  )}
                </GlassCard>
              </div>

              <GlassCard className="p-5">
                <SectionTitle
                  title="Simulated outcome distribution"
                  subtitle={`${learnedQuery.data.numRuns} paths; outcome counts sum to the run count`}
                  right={<ProvenanceBadge type="SIMULATED" />}
                />
                <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
                  {(
                    [
                      ["Simulated transaction state", learnedQuery.data.outcomes.converted],
                      ["Inferred exit", learnedQuery.data.outcomes.abandoned],
                      ["Horizon reached", learnedQuery.data.outcomes.horizonReached],
                    ] as const
                  ).map(([label, count]) => (
                    <div key={label}>
                      <div className="flex items-baseline justify-between gap-3 text-xs">
                        <span className="text-muted-foreground">{label}</span>
                        <span className="font-mono font-semibold">
                          {count} ({((count / learnedQuery.data.numRuns) * 100).toFixed(1)}%)
                        </span>
                      </div>
                      <div
                        className="mt-2 h-1.5 overflow-hidden rounded bg-muted"
                        role="img"
                        aria-label={`${label}: ${count} of ${learnedQuery.data.numRuns} simulated paths`}
                      >
                        <div
                          className="h-full bg-primary motion-safe:transition-[width] motion-reduce:transition-none"
                          style={{ width: `${(count / learnedQuery.data.numRuns) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
                <p className="mt-3 text-[11px] text-muted-foreground">
                  â€œPurchaseâ€ maps to historical transaction events. Exits are inferred when a
                  session ends without a transaction; neither simulated outcome is an observed
                  future event.
                </p>
              </GlassCard>

              <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
                <GlassCard className="p-5">
                  <SectionTitle
                    title="Learned transition matrix"
                    subtitle="Laplace-smoothed first-order probabilities from pre-cutoff sessions"
                    right={<ProvenanceBadge type="DERIVED" />}
                  />
                  <div className="overflow-x-auto">
                    <table className="w-full text-xs">
                      <thead>
                        <tr className="border-b border-border text-muted-foreground">
                          <th className="py-2 text-left">From</th>
                          {["Browse", "Cart", "Purchase", "Exit"].map((state) => (
                            <th key={state} className="py-2 text-right font-mono">
                              {state}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {["Browse", "Cart", "Purchase", "Exit"].map((from) => (
                          <tr key={from} className="border-b border-border/60">
                            <td className="py-2 font-mono font-semibold">{from}</td>
                            {["Browse", "Cart", "Purchase", "Exit"].map((to) => (
                              <td key={to} className="py-2 text-right font-mono">
                                {(
                                  (learnedQuery.data?.transitionMatrix[from]?.[to] ?? 0) * 100
                                ).toFixed(1)}
                                %
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </GlassCard>

                <GlassCard className="p-5">
                  <SectionTitle
                    title="Most frequent simulated paths"
                    subtitle="Sample paths are stochastic model output, not observed journeys"
                    right={<ProvenanceBadge type="SIMULATED" />}
                  />
                  <div className="space-y-2">
                    {learnedQuery.data.pathFrequency.slice(0, 8).map((path) => (
                      <div key={path.path} className="flex items-center gap-3 text-xs">
                        <div className="flex-1 min-w-0">
                          <div className="truncate font-mono">{path.path}</div>
                        </div>
                        <div className="font-mono text-muted-foreground w-16 text-right">
                          {(path.frequency * 100).toFixed(1)}%
                        </div>
                      </div>
                    ))}
                  </div>
                  <SamplePathPlayback paths={learnedQuery.data.samplePaths} />
                </GlassCard>
              </div>

              <GlassCard className="p-5">
                <SectionTitle
                  title="Experiment history"
                  subtitle="Recent configuration and seed records saved locally"
                  right={<ProvenanceBadge type="DERIVED" />}
                />
                {experimentHistoryQuery.data?.experiments.length ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-xs">
                      <thead>
                        <tr className="border-b border-border text-muted-foreground">
                          <th className="py-2 text-left">Visitor</th>
                          <th className="py-2 text-right">Runs</th>
                          <th className="py-2 text-right">Seed</th>
                          <th className="py-2 text-right">Gap</th>
                          <th className="py-2 text-right">Policy</th>
                        </tr>
                      </thead>
                      <tbody>
                        {experimentHistoryQuery.data.experiments.map((experiment) => (
                          <tr
                            key={`${experiment.config.visitorId}-${experiment.createdAtEpochMs}`}
                            className="border-b border-border/60"
                          >
                            <td className="py-2 font-mono">C-{experiment.config.visitorId}</td>
                            <td className="py-2 text-right font-mono">
                              {experiment.config.numRuns}
                            </td>
                            <td className="py-2 text-right font-mono">{experiment.config.seed}</td>
                            <td className="py-2 text-right font-mono">
                              {experiment.config.sessionGapSeconds}s
                            </td>
                            <td className="py-2 text-right">{experiment.config.intervention}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="py-6 text-xs text-muted-foreground">
                    No experiment records yet.
                  </div>
                )}
              </GlassCard>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: MARKOV MONTE CARLO STOCHASTIC SIMULATION */}
      {activeTab === "markov" && (
        <div className="space-y-6">
          {/* Controls & Parameters */}
          <GlassCard className="p-5">
            <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 flex-1">
                <div>
                  <label
                    htmlFor="mcPolicySelect"
                    className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                  >
                    Simulation Policy Intervention
                  </label>
                  <select
                    id="mcPolicySelect"
                    value={mcPolicy}
                    onChange={(e) => setMcPolicy(e.target.value)}
                    aria-label="Simulation policy intervention"
                    className="w-full h-8 px-2.5 rounded-md border border-border bg-slate-50 text-xs font-medium focus:outline-none focus:ring-1 focus:ring-teal-700"
                  >
                    <option value="NONE">Baseline (No Intervention)</option>
                    <option value="FREE_SHIPPING_NUDGE">Free Shipping Nudge</option>
                    <option value="DISCOUNT_10PCT">10% Discount Incentive</option>
                    <option value="PERSONALIZED_RECOMMENDATION">
                      Personalized Recommendations
                    </option>
                  </select>
                </div>
                <div>
                  <label
                    htmlFor="mcRunsSelect"
                    className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                  >
                    Monte Carlo Iterations (Runs)
                  </label>
                  <select
                    id="mcRunsSelect"
                    value={mcRuns}
                    onChange={(e) => setMcRuns(Number(e.target.value))}
                    aria-label="Monte Carlo iterations"
                    className="w-full h-8 px-2.5 rounded-md border border-border bg-slate-50 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-teal-700"
                  >
                    <option value={50}>50 stochastic paths</option>
                    <option value={100}>100 stochastic paths</option>
                    <option value={200}>200 stochastic paths</option>
                    <option value={500}>500 stochastic paths</option>
                  </select>
                </div>
                <div>
                  <label
                    htmlFor="mcMaxStepsSelect"
                    className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1"
                  >
                    Maximum Path Horizon (Steps)
                  </label>
                  <select
                    id="mcMaxStepsSelect"
                    value={mcSteps}
                    onChange={(e) => setMcSteps(Number(e.target.value))}
                    aria-label="Maximum path horizon"
                    className="w-full h-8 px-2.5 rounded-md border border-border bg-slate-50 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-teal-700"
                  >
                    <option value={10}>10 max steps</option>
                    <option value={15}>15 max steps</option>
                    <option value={25}>25 max steps</option>
                  </select>
                </div>
              </div>
              <button
                onClick={() => mcQuery.refetch()}
                disabled={mcQuery.isFetching}
                className="px-4 py-2 rounded-md bg-teal-800 text-white text-xs font-medium hover:bg-teal-900 transition flex items-center gap-1.5 shrink-0"
              >
                {mcQuery.isFetching ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Play className="w-3.5 h-3.5" />
                )}
                <span>Run Monte Carlo</span>
              </button>
            </div>
          </GlassCard>

          {mcQuery.isLoading && (
            <GlassCard className="p-10 text-center text-xs text-muted-foreground">
              Running stochastic Markov path sampling across {mcRuns} Monte Carlo journeysâ€¦
            </GlassCard>
          )}

          {mcQuery.data && (
            <div className="space-y-6">
              {/* Outcome Distributions */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                <GlassCard className="p-5 border-l-4 border-l-emerald-600">
                  <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                    Conversion Rate (Simulated)
                  </span>
                  <div className="text-3xl font-bold font-mono text-emerald-700 mt-1">
                    {(mcQuery.data.metrics.purchaseProbability * 100).toFixed(1)}%
                  </div>
                  <span className="text-xs text-slate-600 mt-1 block">
                    {mcQuery.data.outcomeDistribution.converted} of {mcQuery.data.numSimulations}{" "}
                    simulated journeys transacted
                    {mcQuery.data.metrics.ciLow != null && mcQuery.data.metrics.ciHigh != null && (
                      <span className="block font-mono text-[11px] text-emerald-800 mt-0.5">
                        95% CI: [{(mcQuery.data.metrics.ciLow * 100).toFixed(1)}%,{" "}
                        {(mcQuery.data.metrics.ciHigh * 100).toFixed(1)}%]
                      </span>
                    )}
                  </span>
                </GlassCard>
                <GlassCard className="p-5 border-l-4 border-l-rose-600">
                  <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                    Session Abandonment Rate
                  </span>
                  <div className="text-3xl font-bold font-mono text-rose-700 mt-1">
                    {(mcQuery.data.metrics.abandonmentProbability * 100).toFixed(1)}%
                  </div>
                  <span className="text-xs text-slate-600 mt-1 block">
                    {mcQuery.data.outcomeDistribution.abandoned} journeys ended in session exit
                  </span>
                </GlassCard>
                <GlassCard className="p-5 border-l-4 border-l-slate-400">
                  <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
                    Horizon Reached Rate
                  </span>
                  <div className="text-3xl font-bold font-mono text-slate-800 mt-1">
                    {(mcQuery.data.metrics.horizonProbability * 100).toFixed(1)}%
                  </div>
                  <span className="text-xs text-slate-600 mt-1 block">
                    Avg step length: {mcQuery.data.metrics.avgJourneySteps} steps (exec:{" "}
                    {mcQuery.data.executionTimeMs} ms)
                  </span>
                </GlassCard>
              </div>

              {/* State Transition Matrix & Directed Graph */}
              {mcQuery.data.transitionMatrix && (
                <GlassCard className="p-5">
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                    <SectionTitle
                      title={`Markov State Transition Graph (${mcQuery.data.customerSegment})`}
                      subtitle="Empirical state transition probabilities P(next_state | current_state) calibrated from RetailRocket sequences"
                    />
                    <ProvenanceBadge type="DERIVED" />
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 items-center">
                    <div className="overflow-x-auto">
                      <table className="w-full text-xs border border-border rounded">
                        <thead>
                          <tr className="bg-slate-50 border-b border-border text-muted-foreground">
                            <th className="text-left py-2 px-2.5 font-semibold">From \ To</th>
                            {["view", "addtocart", "transaction", "session_end"].map((st) => (
                              <th key={st} className="text-right py-2 px-2 font-mono font-semibold">
                                {st}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-border/60">
                          {Object.entries(mcQuery.data.transitionMatrix).map(
                            ([fromSt, targets]) => (
                              <tr key={fromSt} className="hover:bg-slate-50/70">
                                <td className="py-2 px-2.5 font-mono font-semibold text-slate-800">
                                  {fromSt}
                                </td>
                                {["view", "addtocart", "transaction", "session_end"].map((toSt) => {
                                  const p = targets[toSt] ?? 0;
                                  return (
                                    <td
                                      key={toSt}
                                      className={`py-2 px-2 text-right font-mono ${
                                        p >= 0.3
                                          ? "font-bold text-teal-800 bg-teal-50/50"
                                          : p > 0
                                            ? "text-slate-700"
                                            : "text-slate-300"
                                      }`}
                                    >
                                      {(p * 100).toFixed(1)}%
                                    </td>
                                  );
                                })}
                              </tr>
                            ),
                          )}
                        </tbody>
                      </table>
                    </div>
                    <div className="p-3 rounded-md border border-border bg-slate-50/60">
                      <svg viewBox="0 0 360 170" className="w-full h-40">
                        <defs>
                          <marker
                            id="arrow"
                            markerWidth="6"
                            markerHeight="6"
                            refX="5"
                            refY="3"
                            orient="auto"
                          >
                            <path d="M0,0 L6,3 L0,6 Z" fill="#0f766e" />
                          </marker>
                        </defs>
                        <line
                          x1="85"
                          y1="50"
                          x2="145"
                          y2="50"
                          stroke="#0f766e"
                          strokeWidth="2"
                          markerEnd="url(#arrow)"
                        />
                        <line
                          x1="215"
                          y1="50"
                          x2="275"
                          y2="50"
                          stroke="#059669"
                          strokeWidth="2"
                          markerEnd="url(#arrow)"
                        />
                        <line
                          x1="55"
                          y1="70"
                          x2="145"
                          y2="125"
                          stroke="#dc2626"
                          strokeWidth="1.5"
                          strokeDasharray="4,2"
                          markerEnd="url(#arrow)"
                        />
                        <line
                          x1="180"
                          y1="70"
                          x2="180"
                          y2="115"
                          stroke="#dc2626"
                          strokeWidth="1.5"
                          strokeDasharray="4,2"
                          markerEnd="url(#arrow)"
                        />
                        <rect
                          x="15"
                          y="30"
                          width="70"
                          height="40"
                          rx="6"
                          fill="#ffffff"
                          stroke="#0f766e"
                          strokeWidth="1.5"
                        />
                        <text
                          x="50"
                          y="54"
                          textAnchor="middle"
                          fontSize="11"
                          fontWeight="600"
                          fill="#0f172a"
                        >
                          view
                        </text>
                        <rect
                          x="145"
                          y="30"
                          width="70"
                          height="40"
                          rx="6"
                          fill="#f0fdfa"
                          stroke="#0f766e"
                          strokeWidth="1.5"
                        />
                        <text
                          x="180"
                          y="54"
                          textAnchor="middle"
                          fontSize="11"
                          fontWeight="600"
                          fill="#134e4a"
                        >
                          addtocart
                        </text>
                        <rect
                          x="275"
                          y="30"
                          width="75"
                          height="40"
                          rx="6"
                          fill="#ecfdf5"
                          stroke="#059669"
                          strokeWidth="1.5"
                        />
                        <text
                          x="312"
                          y="54"
                          textAnchor="middle"
                          fontSize="11"
                          fontWeight="600"
                          fill="#065f46"
                        >
                          transaction
                        </text>
                        <rect
                          x="135"
                          y="120"
                          width="90"
                          height="36"
                          rx="6"
                          fill="#fef2f2"
                          stroke="#dc2626"
                          strokeWidth="1.5"
                        />
                        <text
                          x="180"
                          y="142"
                          textAnchor="middle"
                          fontSize="11"
                          fontWeight="600"
                          fill="#991b1b"
                        >
                          session_end
                        </text>
                        <text
                          x="115"
                          y="42"
                          textAnchor="middle"
                          fontSize="9"
                          fill="#0f766e"
                          fontFamily="monospace"
                        >
                          {((mcQuery.data.transitionMatrix.view?.addtocart ?? 0) * 100).toFixed(1)}%
                        </text>
                        <text
                          x="245"
                          y="42"
                          textAnchor="middle"
                          fontSize="9"
                          fill="#059669"
                          fontFamily="monospace"
                        >
                          {(
                            (mcQuery.data.transitionMatrix.addtocart?.transaction ?? 0) * 100
                          ).toFixed(1)}
                          %
                        </text>
                        <text
                          x="88"
                          y="108"
                          textAnchor="middle"
                          fontSize="9"
                          fill="#dc2626"
                          fontFamily="monospace"
                        >
                          {((mcQuery.data.transitionMatrix.view?.session_end ?? 0) * 100).toFixed(
                            1,
                          )}
                          %
                        </text>
                        <text
                          x="202"
                          y="98"
                          textAnchor="middle"
                          fontSize="9"
                          fill="#dc2626"
                          fontFamily="monospace"
                        >
                          {(
                            (mcQuery.data.transitionMatrix.addtocart?.session_end ?? 0) * 100
                          ).toFixed(1)}
                          %
                        </text>
                      </svg>
                    </div>
                  </div>
                </GlassCard>
              )}

              {/* Sample Journey Paths */}
              <GlassCard className="p-5">
                <SectionTitle
                  title="Stochastic Markov Journey Sequences (Sample Paths)"
                  subtitle="Step-by-step sequential event transitions sampled from the customer's state machine"
                />
                <div className="space-y-3 mt-3">
                  {mcQuery.data.sampleJourneys.map((journey, jIdx) => (
                    <div
                      key={jIdx}
                      className="p-3.5 rounded-md border border-border bg-slate-50/60 text-xs space-y-2"
                    >
                      <div className="flex items-center justify-between font-medium">
                        <span className="text-slate-700 font-semibold">
                          Simulated Journey #{jIdx + 1} ({journey.stepsCount} steps)
                        </span>
                        {journey.converted ? (
                          <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                            CONVERTED
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded bg-rose-100 text-rose-800 text-[10px] font-bold">
                            ABANDONED
                          </span>
                        )}
                      </div>
                      <div className="flex flex-wrap items-center gap-1.5 text-[11px] pt-1">
                        {journey.steps.map((step, sIdx) => (
                          <div key={sIdx} className="flex items-center gap-1">
                            <span
                              className={`px-2 py-0.5 rounded font-mono font-medium border ${
                                step.event === "transaction"
                                  ? "bg-emerald-100 text-emerald-800 border-emerald-300"
                                  : step.event === "addtocart"
                                    ? "bg-teal-100 text-teal-800 border-teal-300"
                                    : step.event === "session_end"
                                      ? "bg-slate-200 text-slate-700 border-slate-300"
                                      : "bg-white text-slate-700 border-slate-200"
                              }`}
                            >
                              {step.event}
                            </span>
                            {sIdx < journey.steps.length - 1 && (
                              <ChevronRight className="w-3 h-3 text-slate-400" />
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </GlassCard>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: COUNTERFACTUAL POLICY COMPARISON */}
      {activeTab === "counterfactual" && (
        <div className="space-y-6">
          <GlassCard className="p-5">
            <SectionTitle
              title="Counterfactual Policy Evaluation Matrix"
              subtitle="Comparing baseline organic trajectory against 3 counterfactual intervention policies calibrated on RetailRocket transitions"
            />
            {interventionsQuery.isLoading && (
              <div className="py-10 text-center text-xs text-muted-foreground">
                Computing counterfactual simulations across all intervention policiesâ€¦
              </div>
            )}
            {interventionsQuery.data && (
              <div className="space-y-5 mt-3">
                {/* Baseline vs Intervention Chart with 95% CI Error Bars */}
                <div className="h-[240px] w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={interventionsQuery.data.comparison.map((row) => {
                        const pct = +(row.purchaseProbability * 100).toFixed(2);
                        const low = row.ciLow != null ? +(row.ciLow * 100).toFixed(2) : pct;
                        const high = row.ciHigh != null ? +(row.ciHigh * 100).toFixed(2) : pct;
                        return {
                          name: row.name,
                          policy: row.policy,
                          pct,
                          error: [+(pct - low).toFixed(2), +(high - pct).toFixed(2)],
                        };
                      })}
                      margin={{ top: 12, right: 20, left: 0, bottom: 8 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                      <XAxis dataKey="name" tick={{ fontSize: 11, fill: "#475569" }} />
                      <YAxis unit="%" tick={{ fontSize: 11, fill: "#475569" }} />
                      <Tooltip contentStyle={tooltipStyle} />
                      <Bar dataKey="pct" name="Simulated P(Buy) %" radius={[4, 4, 0, 0]}>
                        {interventionsQuery.data.comparison.map((row) => (
                          <Cell
                            key={row.policy}
                            fill={row.policy === "NONE" ? "#64748b" : "#0f766e"}
                          />
                        ))}
                        <ErrorBar dataKey="error" width={6} strokeWidth={1.5} stroke="#0f172a" />
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border text-muted-foreground">
                        <th className="text-left font-semibold py-2">Policy Intervention</th>
                        <th className="text-right font-semibold py-2">Simulated P(Buy)</th>
                        <th className="text-right font-semibold py-2">95% Wilson CI</th>
                        <th className="text-right font-semibold py-2">Simulated Lift (Î”)</th>
                        <th className="text-right font-semibold py-2">Abandonment Rate</th>
                        <th className="text-right font-semibold py-2">Mean Journey Steps</th>
                        <th className="text-right font-semibold py-2">Provenance</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border/60">
                      {interventionsQuery.data.comparison.map((row) => (
                        <tr
                          key={row.policy}
                          className={`hover:bg-slate-50 transition-colors ${
                            row.policy === "NONE" ? "bg-slate-50/50" : ""
                          }`}
                        >
                          <td className="py-3 font-semibold text-slate-900">
                            {row.name}
                            {row.policy === "NONE" && (
                              <span className="ml-2 text-[10px] text-muted-foreground font-normal">
                                (Organic Baseline)
                              </span>
                            )}
                          </td>
                          <td className="py-3 text-right font-mono font-bold text-slate-900">
                            {(row.purchaseProbability * 100).toFixed(2)}%
                          </td>
                          <td className="py-3 text-right font-mono text-slate-600 text-[11px]">
                            {row.ciLow != null && row.ciHigh != null
                              ? `[${(row.ciLow * 100).toFixed(1)}%, ${(row.ciHigh * 100).toFixed(1)}%]`
                              : "â€”"}
                          </td>
                          <td className="py-3 text-right font-mono font-bold">
                            {row.policy === "NONE" ? (
                              <span className="text-slate-400">â€”</span>
                            ) : (
                              <span
                                className={
                                  row.simulatedLift >= 0 ? "text-emerald-700" : "text-rose-700"
                                }
                              >
                                {row.simulatedLift >= 0 ? "+" : ""}
                                {row.simulatedLift.toFixed(2)}%
                                {row.liftCiLow != null && row.liftCiHigh != null && (
                                  <span className="block text-[10px] font-normal text-muted-foreground">
                                    CI [{row.liftCiLow.toFixed(1)}%, {row.liftCiHigh.toFixed(1)}%]
                                  </span>
                                )}
                              </span>
                            )}
                          </td>
                          <td className="py-3 text-right font-mono text-slate-700">
                            {(row.abandonmentProbability * 100).toFixed(2)}%
                          </td>
                          <td className="py-3 text-right font-mono text-slate-700">
                            {row.avgSteps.toFixed(1)}
                          </td>
                          <td className="py-3 text-right">
                            <ProvenanceBadge type="SIMULATED" />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
            <div className="mt-4 p-3 rounded-md bg-slate-50 border border-border text-xs text-slate-600">
              <strong>Methodological Notice:</strong>{" "}
              {interventionsQuery.data?.scientificNote ||
                "Counterfactual projections are simulated mathematical comparisons, not causal real-world empirical measurements."}
            </div>
          </GlassCard>
        </div>
      )}

      {/* TAB 4: EVENT STREAM & HISTORICAL REPLAY */}
      {activeTab === "stream" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {/* Live SSE Stream Connection */}
            <GlassCard className="p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between pb-3 border-b border-border">
                  <SectionTitle
                    title="Real-Time Event Stream (SSE)"
                    subtitle="Direct Server-Sent Events stream from /api/stream/events"
                  />
                  <button
                    onClick={toggleSse}
                    className={`px-3 py-1.5 rounded-md text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                      sseConnected
                        ? "bg-rose-100 text-rose-800 border border-rose-300 hover:bg-rose-200"
                        : "bg-teal-800 text-white hover:bg-teal-900"
                    }`}
                  >
                    <Radio className={`w-3.5 h-3.5 ${sseConnected ? "animate-pulse" : ""}`} />
                    <span>{sseConnected ? "Disconnect SSE" : "Connect Live SSE"}</span>
                  </button>
                </div>

                <div className="my-3 flex items-center gap-2 text-xs">
                  <span
                    className={`w-2.5 h-2.5 rounded-full ${sseConnected ? "bg-emerald-600" : "bg-slate-300"}`}
                  />
                  <span className="font-semibold text-slate-800">
                    Status: {sseConnected ? "Connected (Receiving Live Feed)" : "Disconnected"}
                  </span>
                </div>

                {/* Stream Filters */}
                <div className="mb-2 flex flex-wrap items-center gap-2 text-[11px]">
                  <select
                    value={streamChannelFilter}
                    onChange={(e) => setStreamChannelFilter(e.target.value)}
                    aria-label="Filter stream by channel"
                    className="h-7 px-2 rounded border border-border bg-slate-50 text-xs"
                  >
                    <option value="ALL">All Channels</option>
                    <option value="WEB">WEB</option>
                    <option value="MOBILE_APP">MOBILE_APP</option>
                    <option value="PHYSICAL_STORE">PHYSICAL_STORE</option>
                  </select>
                  <select
                    value={streamProvFilter}
                    onChange={(e) => setStreamProvFilter(e.target.value)}
                    aria-label="Filter stream by provenance"
                    className="h-7 px-2 rounded border border-border bg-slate-50 text-xs"
                  >
                    <option value="ALL">All Provenance</option>
                    <option value="OBSERVED">OBSERVED</option>
                    <option value="SYNTHETIC">SYNTHETIC</option>
                  </select>
                </div>

                {/* Event log feed */}
                <div className="rounded-md border border-border bg-slate-50 p-2.5 h-[220px] overflow-y-auto font-mono text-[11px] space-y-1.5">
                  {(() => {
                    const combined =
                      streamEvents.length > 0
                        ? streamEvents.map((e) => ({
                            eventId: String((e.data as Record<string, unknown>)?.eventId ?? e.type),
                            visitorId: (e.data as Record<string, unknown>)?.customerId ?? "â€”",
                            event: String(
                              (e.data as Record<string, unknown>)?.eventType ?? e.type ?? "EVENT",
                            ),
                            channel: String((e.data as Record<string, unknown>)?.channel ?? "WEB"),
                            provenance: String(
                              (e.data as Record<string, unknown>)?.provenance ?? "OBSERVED",
                            ),
                            itemId: (e.data as Record<string, unknown>)?.itemId,
                          }))
                        : (recentEventsQuery.data?.events ?? []);
                    const filtered = combined.filter(
                      (ev) =>
                        (streamChannelFilter === "ALL" || ev.channel === streamChannelFilter) &&
                        (streamProvFilter === "ALL" || ev.provenance === streamProvFilter),
                    );
                    if (filtered.length === 0) {
                      return (
                        <div className="text-muted-foreground text-center py-10">
                          {sseConnected
                            ? "Connected. Waiting for matching events..."
                            : "Click 'Connect Live SSE' or start replay to view filtered events."}
                        </div>
                      );
                    }
                    return filtered.map((evt, idx) => (
                      <div
                        key={`${evt.eventId}-${idx}`}
                        className="p-2 rounded bg-white border border-slate-200 text-slate-800 flex items-center justify-between gap-2"
                      >
                        <div className="truncate">
                          <span className="text-teal-800 font-bold mr-2">[{evt.channel}]</span>
                          <span className="font-semibold mr-2">{evt.event}</span>
                          <span className="text-slate-500">
                            C-{String(evt.visitorId)} {evt.itemId ? `Â· Item #${evt.itemId}` : ""}
                          </span>
                        </div>
                        <ProvenanceBadge
                          type={
                            (evt.provenance as
                              "OBSERVED" | "SYNTHETIC" | "DERIVED" | "SIMULATED") || "OBSERVED"
                          }
                        />
                      </div>
                    ));
                  })()}
                </div>
              </div>
              <p className="mt-3 text-[10px] text-muted-foreground pt-2 border-t border-border">
                The authenticated stream uses the session Bearer token in the request header.
              </p>
            </GlassCard>

            {/* Replay Controls & In-Memory Pipeline Status */}
            <GlassCard className="p-5 flex flex-col justify-between">
              <div>
                <SectionTitle
                  title="Historical Event Replay Worker"
                  subtitle="Worker reading chronological events from DuckDB and publishing to active stream"
                />

                <div className="p-3 rounded-md bg-slate-50 border border-border space-y-2 mt-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-600">Replay Status:</span>
                    <strong className="font-mono text-slate-900">
                      {replayStatusQuery.data?.running ? "RUNNING" : "STOPPED"}
                    </strong>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-slate-600">Events Processed:</span>
                    <strong className="font-mono text-slate-900">
                      {replayStatusQuery.data?.eventsProcessed ?? 0} events
                    </strong>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-slate-600">Replay Speed:</span>
                    <strong className="font-mono text-slate-900">
                      {replayStatusQuery.data?.speed ?? 10}x
                    </strong>
                  </div>
                </div>

                {/* Start / Stop Buttons */}
                <div className="flex items-center gap-2 mt-4">
                  <button
                    onClick={startReplay}
                    disabled={replayLoading || replayStatusQuery.data?.running}
                    className="px-3.5 py-1.5 rounded-md bg-teal-800 text-white text-xs font-medium hover:bg-teal-900 transition flex items-center gap-1.5 disabled:opacity-50"
                  >
                    <Play className="w-3.5 h-3.5" />
                    <span>Start Replay</span>
                  </button>
                  <button
                    onClick={stopReplay}
                    disabled={replayLoading || !replayStatusQuery.data?.running}
                    className="px-3.5 py-1.5 rounded-md border border-border bg-slate-100 text-slate-800 text-xs font-medium hover:bg-slate-200 transition flex items-center gap-1.5 disabled:opacity-50"
                  >
                    <Square className="w-3.5 h-3.5" />
                    <span>Stop Replay</span>
                  </button>
                </div>
              </div>

              {/* Recent Buffer Stats */}
              <div className="mt-4 pt-3 border-t border-border grid grid-cols-2 gap-2 text-xs">
                <div className="p-2 rounded bg-slate-50 border border-slate-200 text-center">
                  <span className="text-[10px] uppercase text-muted-foreground block">
                    Observed Events
                  </span>
                  <strong className="font-mono text-slate-900">
                    {recentEventsQuery.data?.totalObserved ?? 0}
                  </strong>
                </div>
                <div className="p-2 rounded bg-slate-50 border border-slate-200 text-center">
                  <span className="text-[10px] uppercase text-muted-foreground block">
                    Pipeline Latency
                  </span>
                  <strong className="font-mono text-slate-900">
                    {recentEventsQuery.data?.lastLatencyMs ?? 0} ms
                  </strong>
                </div>
              </div>
            </GlassCard>
          </div>
        </div>
      )}
    </div>
  );
}
