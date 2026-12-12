import { useQuery, useMutation, useQueryClient, keepPreviousData } from "@tanstack/react-query";
import { apiGet, apiPost, apiPostValidated } from "@/lib/api";
import { simulatorSchema } from "@/lib/contracts";

/** The 8 leakage-free features the XGBoost V2 model actually consumes. */
export interface ScenarioFeatures {
  total_views: number;
  total_addtocarts: number;
  view_to_cart_rate: number;
  cart_rate_flag: number;
  engagement_score_clean: number;
  total_events_clean: number;
  activity_ratio: number;
  engagement_percentile_clean: number;
}

export type ChannelKey = "web" | "app" | "store";

export interface ChannelInput {
  views: number;
  carts: number;
}

export interface ChannelBreakdown {
  key: ChannelKey;
  label: string;
  medium: "Digital" | "Physical";
  description: string;
  views: number;
  carts: number;
  events: number;
  sharePct: number;
  probabilityWithout: number;
  attributionPoints: number;
  observed: boolean;
}

export interface OmnichannelSummary {
  channelsUsed: number;
  isOmnichannel: boolean;
  totalEvents: number;
  digitalEvents: number;
  physicalEvents: number;
  digitalSharePct: number;
  physicalSharePct: number;
  simulatedChannels: string[];
  modelNote: string;
  dataNote: string;
}

export interface JourneyStep {
  step: number;
  channel: ChannelKey;
  label: string;
  medium: string;
  action: string;
}

export interface SimulatorData {
  visitorId: string;
  rawId: number;
  segment: string;
  behaviorType: string;
  funnelPosition: string;
  strategy: string;
  baseline: {
    views: number;
    carts: number;
    purchases: number;
    buyProbability: number;
  };
  scenario: {
    views: number;
    carts: number;
    purchases: number;
    features: ScenarioFeatures;
  };
  prediction: {
    buyProbability: number;
    predictedBuyer: number;
    threshold: number;
  };
  delta: {
    probability: number;
    percentagePoints: number;
    impact: string;
  };
  channels: ChannelBreakdown[];
  omnichannel: OmnichannelSummary;
  journey: JourneyStep[];
  journeySimulated: boolean;
  recommendations: {
    itemId: string;
    rank: number;
    tag: string;
    source: string;
  }[];
  narrative: string;
  model: {
    name: string;
    type: string;
    threshold: number;
    features: string[];
  };
  dataSource: string;
  catalogNote: string;
}

export interface SampleCustomer {
  visitorId: string;
  rawId: number;
  segment: string;
  buyProbability: number;
  views: number;
  carts: number;
  purchases: number;
}

export interface ScenarioInput {
  channels: Record<ChannelKey, ChannelInput>;
}

/* ---------------- Monte Carlo Stochastic Simulation Types ---------------- */

export interface MonteCarloJourneyStep {
  step: number;
  channel: string;
  event: string;
  itemId?: number;
  timestamp?: number;
}

export interface MonteCarloSamplePath {
  stepsCount: number;
  converted: boolean;
  abandoned: boolean;
  steps: MonteCarloJourneyStep[];
}

export interface MonteCarloJourneyResult {
  visitorId: string;
  rawId: number;
  customerSegment: string;
  clvTier: string;
  baselineBuyProbability: number;
  numSimulations: number;
  maxSteps: number;
  executionTimeMs: number;
  outcomeDistribution: {
    converted: number;
    abandoned: number;
    horizonReached: number;
  };
  metrics: {
    purchaseProbability: number;
    ciLow?: number;
    ciHigh?: number;
    confidenceLevel?: number;
    abandonmentProbability: number;
    horizonProbability: number;
    avgJourneySteps: number;
    medianJourneySteps: number;
    minJourneySteps: number;
    maxJourneySteps: number;
  };
  intervention: {
    policy: string;
    name: string;
    description: string;
    provenance: string;
  };
  transitionMatrix: Record<string, Record<string, number>>;
  sampleJourneys: MonteCarloSamplePath[];
  provenance: {
    baselineTransitionMatrix: string;
    simulationMethodology: string;
    interventionEffect: string;
  };
}

/* ---------------- Counterfactual Policy Comparison Types ---------------- */

export interface PolicyComparisonRow {
  policy: string;
  name: string;
  purchaseProbability: number;
  ciLow?: number;
  ciHigh?: number;
  abandonmentProbability: number;
  avgSteps: number;
  simulatedLift: number;
  liftCiLow?: number;
  liftCiHigh?: number;
  provenance: string;
}

export interface InterventionsComparisonResult {
  visitorId: string;
  rawId: number;
  numSimulations: number;
  comparison: PolicyComparisonRow[];
  scientificNote: string;
  provenance: string;
}

/* ---------------- Replay & Stream Types ---------------- */

export interface ReplayStatus {
  running: boolean;
  visitorId?: number | null;
  speed: number;
  eventsProcessed: number;
  totalAvailable?: number;
  lastEvent?: unknown;
}

export interface RecentEventsResponse {
  count: number;
  totalProcessed: number;
  totalObserved: number;
  totalSynthetic: number;
  lastLatencyMs: number;
  events: Array<{
    eventId: string;
    visitorId: number;
    event: string;
    channel: string;
    provenance: string;
    timestamp: number;
    itemId?: number;
  }>;
}

export interface LearnedJourneyResult {
  visitorId: string;
  rawId: number;
  customerSegment: string;
  seed: number;
  numRuns: number;
  maxSteps: number;
  sessionGapSeconds: number;
  trainCutoff: string;
  backoff: string;
  outcomes: {
    converted: number;
    abandoned: number;
    horizonReached: number;
  };
  metrics: {
    conversionProbability: number;
    abandonmentProbability: number;
    horizonProbability: number;
    conversionCiLow: number;
    conversionCiHigh: number;
    confidenceLevel: number;
    avgStepsToTerminal: number;
    medianStepsToTerminal: number;
  };
  stageDistribution: Record<string, number>;
  pathFrequency: Array<{ path: string; count: number; frequency: number }>;
  samplePaths: string[][];
  transitionMatrix: Record<string, Record<string, number>>;
  intervention: {
    key: string;
    name: string;
    description: string;
    provenance: "DERIVED" | "ASSUMED";
    parameters: Record<string, Record<string, number>>;
  };
  provenance: {
    method: "Derived";
    simulation: "Simulated";
    intervention: "DERIVED" | "ASSUMED";
  };
}

export interface ExperimentHistoryRecord {
  config: {
    visitorId: number;
    numRuns: number;
    maxSteps: number;
    seed: number;
    sessionGapSeconds: number;
    trainCutoff: string;
    intervention: string;
  };
  data: { database: string };
  results: LearnedJourneyResult;
  createdAtEpochMs: number;
}

export function useLearnedJourney(
  visitorId: number | null,
  config: {
    numRuns: number;
    maxSteps: number;
    seed: number;
    sessionGapSeconds: number;
    intervention: string;
  },
  enabled = true,
) {
  return useQuery({
    queryKey: ["learned-journey", visitorId, config],
    queryFn: () => apiPost<LearnedJourneyResult>(`/api/simulator/${visitorId}/journey/v2`, config),
    enabled: enabled && visitorId !== null,
  });
}

export function useExperimentHistory(enabled = true) {
  return useQuery({
    queryKey: ["simulation-experiments"],
    queryFn: () =>
      apiGet<{ count: number; experiments: ExperimentHistoryRecord[] }>(
        "/api/simulator/experiments?limit=10",
      ),
    enabled,
  });
}

/* ---------------- Queries ---------------- */

export function useSimulatorSamples() {
  return useQuery({
    queryKey: ["simulator-samples"],
    queryFn: () => apiGet<{ samples: SampleCustomer[] }>("/api/simulator/samples"),
    staleTime: Infinity,
  });
}

export function useScenario(visitorId: number | null, scenario: ScenarioInput | null) {
  return useQuery({
    queryKey: ["simulator", visitorId, scenario ? JSON.stringify(scenario.channels) : "base"],
    queryFn: () =>
      apiPostValidated<SimulatorData>(
        `/api/simulator/${visitorId}`,
        scenario ?? {},
        simulatorSchema,
      ),
    enabled: visitorId !== null,
    placeholderData: keepPreviousData,
    retry: false,
  });
}

export function useMonteCarloSimulation(
  visitorId: number | null,
  options: {
    numSimulations: number;
    maxSteps: number;
    intervention: string;
    seed?: number;
  },
  enabled = true,
) {
  return useQuery({
    queryKey: [
      "monte-carlo",
      visitorId,
      options.numSimulations,
      options.maxSteps,
      options.intervention,
      options.seed,
    ],
    queryFn: () => apiPost<MonteCarloJourneyResult>(`/api/simulator/${visitorId}/journey`, options),
    enabled: enabled && visitorId !== null,
    staleTime: 30_000,
  });
}

export function useInterventions(visitorId: number | null, enabled = true) {
  return useQuery({
    queryKey: ["interventions", visitorId],
    queryFn: () =>
      apiGet<InterventionsComparisonResult>(`/api/simulator/${visitorId}/interventions`),
    enabled: enabled && visitorId !== null,
    staleTime: 60_000,
  });
}

export function useReplayStatus(polling = false) {
  return useQuery({
    queryKey: ["replay-status"],
    queryFn: () => apiGet<ReplayStatus>("/api/replay/status"),
    refetchInterval: polling ? 2000 : false,
  });
}

export function useRecentEvents(polling = false) {
  return useQuery({
    queryKey: ["recent-events"],
    queryFn: () => apiGet<RecentEventsResponse>("/api/events/recent?limit=25"),
    refetchInterval: polling ? 3000 : false,
  });
}
