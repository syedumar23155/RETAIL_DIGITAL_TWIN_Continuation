import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiGet, apiGetValidated, apiPost } from "@/lib/api";
import { twinSchema } from "@/lib/contracts";

export interface TwinRadarPoint {
  trait: string;
  value: number;
}

export interface TwinTimelineEvent {
  time: string;
  date: string;
  event: string;
  itemId: string;
  channel: string;
}

export interface TwinRecommendation {
  itemId: string;
  source: string;
  tag: string;
  reason: string;
  rank: number;
}

export interface TwinFeatureImportance {
  feature: string;
  weight: number;
}

export interface TwinData {
  visitorId: string;
  rawId: number;
  segment: string;
  clvTier: string;
  behaviorType: string;
  funnelPosition: string;
  roiPotential: string;
  engagementLevel: string;
  firstSeen: string | null;
  lastSeen: string | null;
  activeDays: number;
  totalViews: number;
  totalAddToCarts: number;
  totalPurchases: number;
  /** Calibrated purchase probability, exactly as the model produced it. */
  buyProbability: number;
  /** The model's own classification for this customer (1 = predicted buyer). */
  predictedBuyer: number;
  /** F1-optimal decision threshold, in the same calibrated space. */
  decisionThreshold: number;
  /** Observed buyer rate across the whole population, for comparison. */
  populationBuyRate: number;
  engagementPercentile: number;
  /** Rank by total interactions across the whole twin population (1 = most active). */
  activityRank: number | null;
  population: number;
  radar: TwinRadarPoint[];
  timeline: TwinTimelineEvent[];
  recommendations: TwinRecommendation[];
  featureImportance: TwinFeatureImportance[];
  narrative: string;
}

export interface TwinStateVector {
  visitorId: string;
  rawId: number;
  state: {
    identity: {
      customer_id: number;
      customer_segment: string;
      clv_tier: string;
      behavior_type: string;
      engagement_level: string;
    };
    memory: {
      total_views: number;
      total_carts: number;
      total_purchases: number;
      total_events: number;
      total_spend_estimate: number;
      category_affinity: Record<string, number>;
      channel_distribution: Record<string, number>;
      price_sensitivity: number;
    };
    session: {
      session_id: string;
      channel: string;
      cart_items: number[];
      cart_value: number;
      session_event_count: number;
      dwell_time_seconds: number;
      fatigue_score: number;
    };
    journey: {
      current_stage: string;
      step_number: number;
      churn_risk: number;
      stage_history: string[];
    };
    prediction: {
      buy_probability: number;
      predicted_buyer: number;
      next_best_action: string;
      nba_reason: string;
      confidence_score: number;
    };
    eventHistory: Array<{
      event: string;
      channel: string;
      itemid?: number;
      price?: number;
      timestamp: number;
      provenance?: string;
      stage_after?: string;
      buy_prob_after?: number;
    }>;
  };
}

export function useTwin(visitorId: number | null) {
  return useQuery({
    queryKey: ["twin", visitorId],
    queryFn: () => apiGetValidated<TwinData>(`/api/twin/${visitorId}`, twinSchema),
    enabled: visitorId !== null,
    staleTime: 60_000,
    retry: false,
  });
}

export function useTwinState(visitorId: number | null) {
  return useQuery({
    queryKey: ["twin-state", visitorId],
    queryFn: () => apiGet<TwinStateVector>(`/api/twin/${visitorId}/state`),
    enabled: visitorId !== null,
    staleTime: 10_000,
    retry: false,
  });
}

export function useApplyTwinEvent(visitorId: number | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: { channel: string; event: string; itemid?: number; price?: number }) =>
      apiPost<TwinStateVector>(`/api/twin/${visitorId}/event`, payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["twin", visitorId] });
      qc.invalidateQueries({ queryKey: ["twin-state", visitorId] });
    },
  });
}

export function useResetTwin(visitorId: number | null) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => apiPost<TwinStateVector>(`/api/twin/${visitorId}/reset`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["twin", visitorId] });
      qc.invalidateQueries({ queryKey: ["twin-state", visitorId] });
    },
  });
}
