import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";

export interface DatasetStats {
  digitalTwins: number;
  features: number;
  segments: number;
  recommendations: number;
}

export interface SegmentRow {
  segment: string;
  count: number;
  pct: number;
  avgEngagement: number;
  avgPurchases: number;
  avgIntent: number;
}

export interface FeatureImportanceRow {
  feature: string;
  column: string;
  value: number;
}

export interface ModelComparisonRow {
  model: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  rocAuc: number;
  avgPrecision: number;
  threshold: number;
  champion: boolean;
}

export interface HeuristicBaseline {
  label: string;
  precision: number;
  recall: number;
  f1: number;
}

export interface CrossValidation {
  model: string;
  folds: number;
  foldAuc: number[];
  meanAuc: number;
  stdAuc: number;
}

export interface ConfusionMatrixRow {
  model: string;
  champion: boolean;
  tp: number;
  fp: number;
  fn: number;
  tn: number;
}

export interface RecommenderEvaluation {
  precisionAt10: number;
  recallAt10: number;
  ndcgAt10: number;
  hitRateAt10: number;
  coverage: number;
  customersEvaluated: number;
  customersWithPreHistory: number;
  customersWithCollabSignal: number;
  totalHits: number;
  baselineHitRateAt10: number;
  baselinePrecisionAt10: number;
  upliftPct: number;
}

export interface RecommenderSourceMixRow {
  source: string;
  pct: number;
}

export interface RecommenderScale {
  customersServed: number;
  uniqueItemsRecommended: number;
  totalRecommendationRows: number;
}

export interface PipelineStep {
  step: string;
  detail: string;
}

export interface ResearchFindings {
  contribution: string;
  limitation: string;
  futureWork: string;
}

export interface ResearchData {
  datasetStats: DatasetStats;
  segmentTable: SegmentRow[];
  featureImportance: FeatureImportanceRow[];
  modelComparison: ModelComparisonRow[];
  heuristicBaseline: HeuristicBaseline;
  crossValidation: CrossValidation;
  testSet: {
    size: number;
    buyers: number;
    splitProtocol?: string;
    trainSize?: number;
    validationSize?: number;
  };
  confusionMatrices: ConfusionMatrixRow[];
  recommenderEvaluation: RecommenderEvaluation;
  recommenderSourceMix: RecommenderSourceMixRow[];
  recommenderScale: RecommenderScale;
  pipeline: PipelineStep[];
  findings: ResearchFindings;
}

export function useResearch() {
  return useQuery({
    queryKey: ["research"],
    queryFn: () => apiGet<ResearchData>("/api/research"),
    staleTime: 60_000,
  });
}
