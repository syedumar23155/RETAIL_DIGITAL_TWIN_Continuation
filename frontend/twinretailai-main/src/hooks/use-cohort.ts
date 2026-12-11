import { useQuery, keepPreviousData } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";

/** A categorical filter dimension with its full-population count. */
export interface CohortOption {
  label: string;
  count: number;
  pct: number;
}

export interface CohortOptions {
  population: number;
  segments: CohortOption[];
  clvTiers: CohortOption[];
  behaviors: CohortOption[];
  buyProbability: { min: number; max: number; median: number };
}

export interface CohortSummary {
  avgViews: number;
  avgCarts: number;
  avgPurchases: number;
  avgBuyProbability: number;
  medianBuyProbability: number;
  avgViewToCart: number;
  totalPurchases: number;
  predictedBuyers: number;
  predictedBuyerRate: number;
  actualBuyers: number;
  actualBuyerRate: number;
}

export interface CohortDistRow {
  label: string;
  count: number;
  pct: number;
}

export interface CohortHistogramBin {
  label: string;
  rangeStart: number;
  count: number;
}

export interface CohortSampleRow {
  visitorId: string;
  rawId: number;
  segment: string;
  clvTier: string;
  behavior: string;
  buyProbability: number;
  views: number;
  carts: number;
  purchases: number;
}

export interface CohortData {
  population: number;
  cohortSize: number;
  cohortPct: number;
  filters: {
    segment: string;
    clvTier: string;
    behavior: string;
    minProb: number;
    maxProb: number;
  };
  summary: CohortSummary | null;
  bySegment: CohortDistRow[];
  byClvTier: CohortDistRow[];
  byBehavior: CohortDistRow[];
  probHistogram: CohortHistogramBin[];
  sample: CohortSampleRow[];
}

export interface CohortFilters {
  segment: string; // "all" or a segment label
  clvTier: string; // "all" or a tier
  behavior: string; // "all" or a behavior
  minProb: number; // 0..1
  maxProb: number; // 0..1
}

/** Filterable dimensions and their population counts — loaded once. */
export function useCohortOptions() {
  return useQuery({
    queryKey: ["cohort-options"],
    queryFn: () => apiGet<CohortOptions>("/api/cohort/options"),
    staleTime: Infinity,
  });
}

/** Live cohort analytics for the current filter combination. */
export function useCohort(filters: CohortFilters) {
  const params = new URLSearchParams({
    segment: filters.segment,
    clvTier: filters.clvTier,
    behavior: filters.behavior,
    minProb: String(filters.minProb),
    maxProb: String(filters.maxProb),
  });
  return useQuery({
    queryKey: [
      "cohort",
      filters.segment,
      filters.clvTier,
      filters.behavior,
      filters.minProb,
      filters.maxProb,
    ],
    queryFn: () => apiGet<CohortData>(`/api/cohort?${params.toString()}`),
    placeholderData: keepPreviousData,
    staleTime: 60_000,
  });
}
