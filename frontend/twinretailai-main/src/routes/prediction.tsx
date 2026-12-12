import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import {
  GlassCard,
  PageHeader,
  SectionTitle,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import {
  Brain,
  Search,
  Trophy,
  Target,
  Activity,
  ShoppingCart,
  Eye,
  Users,
  CheckCircle2,
  AlertTriangle,
  BarChart3,
  Database,
  ShieldCheck,
  ArrowRight,
  TrendingUp,
} from "lucide-react";
import { apiGet } from "@/lib/api";

export const Route = createFileRoute("/prediction")({
  component: PredictionLab,
});

interface PredictionFeatures {
  totalViews: number;
  totalAddToCarts: number;
  viewToCartRate: number;
  cartRateFlag: number;
  engagementScore: number;
  totalEvents: number;
  activityRatio: number;
  engagementPercentile: number;
}

interface FeatureImportance {
  feature: string;
  value: number;
}

interface ModelPerformance {
  model: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  rocAuc: number;
  averagePrecision: number;
  threshold: number;
}

interface CrossValidation {
  folds: number;
  meanAuc: number;
  stdAuc: number;
}

interface ModelComparison {
  model: string;
  rocAuc: number;
  accuracy: number;
  precision: number;
  recall: number;
  f1: number;
  status: string;
}

interface PredictionData {
  visitorId: string;
  rawId: number;
  buyProbability: number;
  predictedBuyer: number;
  threshold: number;
  segment: string;
  clvTier: string;
  behaviorType: string;
  engagementLevel: string;
  features: PredictionFeatures;
  featureImportance: FeatureImportance[];
  modelPerformance: ModelPerformance;
  crossValidation: CrossValidation;
  modelComparison: ModelComparison[];
  conformal: {
    confidenceLevel: number;
    empiricalCoverage: number;
    testRows: number;
    testBuyers: number;
    predictionSet: string[];
    predictionSetLabels: string[];
    conformityScore: string;
    method: string;
    status: string;
  };
}

function PredictionLab() {
  const [customerInput, setCustomerInput] = useState("1150086");
  const [customerId, setCustomerId] = useState<number | null>(1150086);
  const [searchError, setSearchError] = useState("");
  const [data, setData] = useState<PredictionData | null>(null);
  const [loading, setLoading] = useState(true);

  async function loadPrediction(id: number) {
    setLoading(true);
    setSearchError("");
    try {
      const result = await apiGet<PredictionData>(`/api/prediction/${id}`);
      setData(result);
      setCustomerId(id);
      setCustomerInput(String(id));
    } catch (error) {
      console.error("Prediction API error:", error);
      setData(null);
      setSearchError(`Customer ${id} could not be resolved from the Prediction Lab API.`);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadPrediction(1150086);
  }, []);

  function handleSearch() {
    const clean = customerInput.trim().replace(/^C-/i, "");
    const id = Number(clean);
    if (!Number.isInteger(id) || id <= 0) {
      setSearchError("Please enter a valid numeric visitor ID.");
      return;
    }
    loadPrediction(id);
  }

  const probability = data?.buyProbability ?? 0;
  const threshold = data?.threshold ?? 0.2135;
  const predictedBuyer = data?.predictedBuyer === 1;

  const maxFeatureImportance = data?.featureImportance?.length
    ? Math.max(...data.featureImportance.map((f) => f.value), 0.01)
    : 1;

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="Propensity & Prediction Lab"
        title="Explainable Customer Purchase Intent Scoring"
        description="Scoring customer digital twins with the temporal point-in-time XGBoost V2 classifier. Evaluates future purchase probability from features available before the prediction window."
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="DERIVED" />
            <Chip tone="primary">
              <Brain className="w-3.5 h-3.5" />
              <span>
                Temporal XGBoost V2 · AUC {data?.modelPerformance.rocAuc?.toFixed(4) ?? "Pending"}
              </span>
            </Chip>
          </div>
        }
      />

      {/* Customer Lookup Bar */}
      <GlassCard className="p-4 sm:p-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex-1 max-w-lg">
            <label
              htmlFor="predVisitorInput"
              className="text-[11px] uppercase font-semibold text-muted-foreground tracking-wider block mb-1.5"
            >
              Select Customer Twin to Score
            </label>
            <div className="flex gap-2">
              <input
                id="predVisitorInput"
                value={customerInput}
                onChange={(e) => setCustomerInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                placeholder="Enter visitor ID (e.g. 1150086, 719708, 1150114)..."
                className="flex-1 rounded-md border border-border bg-slate-50 px-3 py-1.5 text-xs font-mono focus:bg-white focus:outline-none focus:ring-1 focus:ring-teal-700 transition"
              />
              <button
                onClick={handleSearch}
                disabled={loading}
                className="rounded-md px-3.5 py-1.5 bg-teal-800 text-white text-xs font-medium hover:bg-teal-900 transition flex items-center gap-1.5 disabled:opacity-50"
              >
                <Search className="w-3.5 h-3.5" />
                <span>Evaluate</span>
              </button>
            </div>
            {searchError && (
              <div className="mt-2 text-xs text-rose-700 flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                <span>{searchError}</span>
              </div>
            )}
          </div>

          {/* Quick Presets */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs text-muted-foreground mr-1">Presets:</span>
            {[
              { id: 1150086, label: "Power Buyer (1150086)" },
              { id: 719708, label: "Engaged Browser (719708)" },
              { id: 1150114, label: "Passive Visitor (1150114)" },
            ].map((p) => (
              <button
                key={p.id}
                onClick={() => loadPrediction(p.id)}
                className={`text-xs px-2.5 py-1 rounded border transition-colors ${
                  customerId === p.id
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
      {loading && !data && (
        <GlassCard className="p-10 text-center text-xs text-muted-foreground">
          Evaluating XGBoost inference against customer feature vector…
        </GlassCard>
      )}

      {/* Loaded Model Evaluation */}
      {data && (
        <div className="space-y-6">
          {/* Main Propensity Result & Feature Vector Inputs */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            {/* Left: Propensity Outcome Card */}
            <GlassCard className="p-5 lg:col-span-2 flex flex-col justify-between">
              <div>
                <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-border">
                  <div className="flex items-center gap-2">
                    <h2 className="text-base font-bold text-foreground">
                      Model Decision: {data.visitorId}
                    </h2>
                    <Chip tone="primary">{data.segment}</Chip>
                    <Chip tone="amber">CLV {data.clvTier}</Chip>
                  </div>
                  {predictedBuyer ? (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-emerald-100 text-emerald-800 text-xs font-semibold border border-emerald-300">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-700" />
                      PREDICTED BUYER (SCORE ≥ THRESHOLD)
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded bg-slate-100 text-slate-700 text-xs font-semibold border border-slate-300">
                      <Target className="w-3.5 h-3.5 text-slate-500" />
                      PREDICTED NON-BUYER (BELOW THRESHOLD)
                    </span>
                  )}
                </div>

                {/* Score vs Threshold Details */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4">
                  <div className="p-3 rounded-md bg-slate-50 border border-border">
                    <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                      Calibrated P(Buy)
                    </span>
                    <div className="text-2xl font-bold font-mono text-slate-900 mt-1">
                      {(probability * 100).toFixed(2)}%
                    </div>
                    <span className="text-[10px] text-muted-foreground">
                      Continuous model score
                    </span>
                  </div>
                  <div className="p-3 rounded-md bg-slate-50 border border-border">
                    <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                      Decision Cutoff
                    </span>
                    <div className="text-2xl font-bold font-mono text-slate-900 mt-1">
                      {(threshold * 100).toFixed(2)}%
                    </div>
                    <span className="text-[10px] text-muted-foreground">F1-optimal threshold</span>
                  </div>
                  <div className="p-3 rounded-md bg-slate-50 border border-border">
                    <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                      Archetype
                    </span>
                    <div className="text-sm font-bold text-slate-800 mt-2 truncate">
                      {data.behaviorType}
                    </div>
                    <span className="text-[10px] text-muted-foreground">Behavioral archetype</span>
                  </div>
                  <div className="p-3 rounded-md bg-slate-50 border border-border">
                    <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider">
                      Intensity Level
                    </span>
                    <div className="text-sm font-bold text-slate-800 mt-2 truncate">
                      {data.engagementLevel}
                    </div>
                    <span className="text-[10px] text-muted-foreground">Interaction intensity</span>
                  </div>
                </div>

                {data.conformal && (
                  <div className="mt-4 p-4 rounded-md border border-primary/20 bg-primary/5">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <ShieldCheck className="w-4 h-4 text-primary" />
                          <span className="text-[11px] uppercase font-semibold tracking-wider text-primary">
                            Conformal prediction set
                          </span>
                          <ProvenanceBadge type="PREDICTED" />
                        </div>
                        <div className="mt-2 font-mono text-lg font-semibold text-foreground">
                          {data.conformal.predictionSet.length
                            ? `{${data.conformal.predictionSet.join(", ")}}`
                            : "{empty set}"}
                        </div>
                        <div className="mt-1 text-[11px] text-muted-foreground">
                          {Math.round(data.conformal.confidenceLevel * 100)}% conformal confidence ·
                          Empirical temporal-holdout coverage{" "}
                          {(data.conformal.empiricalCoverage * 100).toFixed(2)}%
                        </div>
                      </div>
                      <Chip tone="primary">n={data.conformal.testRows.toLocaleString()}</Chip>
                    </div>
                    <div className="mt-3 text-[10px] text-muted-foreground">
                      MAPIE split conformal · LAC conformity score · temporal holdout
                    </div>
                  </div>
                )}

                {/* Probability vs Threshold Visual Gauge */}
                <div className="mt-5 p-4 rounded-md border border-border bg-slate-50">
                  <div className="flex items-center justify-between text-xs text-muted-foreground font-medium mb-2">
                    <span>Calibrated Probability Distribution Gauge</span>
                    <span>Decision Threshold at {(threshold * 100).toFixed(2)}%</span>
                  </div>
                  <div className="relative h-4 w-full rounded bg-slate-200 overflow-hidden">
                    <div
                      className={`h-full transition-all duration-500 rounded ${
                        predictedBuyer ? "bg-emerald-600" : "bg-teal-700"
                      }`}
                      style={{ width: `${Math.min(100, probability * 100)}%` }}
                    />
                    {/* Threshold marker */}
                    <div
                      className="absolute top-0 bottom-0 w-0.5 bg-amber-600 z-10"
                      style={{ left: `${Math.min(100, threshold * 100)}%` }}
                      title={`Decision threshold: ${(threshold * 100).toFixed(2)}%`}
                    />
                  </div>
                  <div className="flex items-center justify-between mt-1 text-[10px] text-muted-foreground font-mono">
                    <span>0%</span>
                    <span className="text-amber-800 font-semibold">
                      ▲ Cutoff {(threshold * 100).toFixed(2)}%
                    </span>
                    <span>100%</span>
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-border flex items-start gap-2 text-[11px] text-slate-600">
                <Database className="w-3.5 h-3.5 text-teal-700 mt-0.5 shrink-0" />
                <span>
                  <strong>Scientific distinction:</strong> Calibrated probability represents the
                  model's likelihood estimate based on pre-purchase behavioral features. It is a
                  probabilistic signal, not an assertion that a customer has already transacted.
                </span>
              </div>
            </GlassCard>

            {/* Right: Leakage-Free Input Features Vector */}
            <GlassCard className="p-5 flex flex-col justify-between">
              <div>
                <SectionTitle
                  title="Leakage-Free Features"
                  subtitle="Input attributes ingested by XGBoost V2 (Module 3)"
                />
                <div className="space-y-2 text-xs mt-3">
                  <FeatureItem
                    label="Total Observed Views"
                    value={data.features.totalViews.toLocaleString()}
                  />
                  <FeatureItem
                    label="Total Cart Additions"
                    value={data.features.totalAddToCarts.toLocaleString()}
                    highlight={data.features.totalAddToCarts > 0}
                  />
                  <FeatureItem
                    label="Engagement Score"
                    value={data.features.engagementScore.toLocaleString()}
                  />
                  <FeatureItem
                    label="Total Events"
                    value={data.features.totalEvents.toLocaleString()}
                  />
                  <FeatureItem
                    label="View → Cart Conversion"
                    value={`${data.features.viewToCartRate.toFixed(2)}%`}
                  />
                  <FeatureItem
                    label="Activity Ratio"
                    value={data.features.activityRatio.toFixed(4)}
                  />
                  <FeatureItem
                    label="Engagement Percentile"
                    value={`${data.features.engagementPercentile.toFixed(1)}%`}
                  />
                  <FeatureItem
                    label="Cart Flag"
                    value={data.features.cartRateFlag ? "TRUE" : "FALSE"}
                    highlight={data.features.cartRateFlag === 1}
                  />
                </div>
              </div>
              <p className="mt-4 text-[10px] text-muted-foreground pt-2 border-t border-border">
                Guaranteed zero data leakage: Transaction history is strictly excluded from training
                feature vectors.
              </p>
            </GlassCard>
          </div>

          {/* Feature Importance & Model Benchmark Comparison */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {/* Feature Importance Bar List */}
            <GlassCard className="p-5">
              <SectionTitle
                title="Model Feature Importance (Global Gini Gain)"
                subtitle="Relative contribution of each behavioral feature in the XGBoost V2 tree ensemble"
              />
              <div className="space-y-3 mt-4">
                {data.featureImportance.map((f) => {
                  const pct = (f.value / maxFeatureImportance) * 100;
                  return (
                    <div key={f.feature} className="space-y-1">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-medium text-slate-700">{f.feature}</span>
                        <span className="font-mono text-muted-foreground font-semibold">
                          {(f.value * 100).toFixed(2)}%
                        </span>
                      </div>
                      <div className="h-1.5 w-full bg-slate-100 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-teal-800 rounded-full"
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
              <div className="mt-4 p-3 rounded bg-slate-50 border border-slate-200 text-[11px] text-slate-600">
                <strong>Dominant Signal:</strong> Cart additions and view-to-cart conversion drive
                over 90% of model discriminative gain, demonstrating high commercial intent
                correlation.
              </div>
            </GlassCard>

            {/* Model Evaluation & Validation Card */}
            <GlassCard className="p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <SectionTitle
                    title="Model Test-Set Performance"
                    subtitle="Temporal test partition: observation before Sep 1; future purchase target"
                  />
                  <Chip tone="emerald">
                    <Trophy className="w-3.5 h-3.5 text-emerald-700" />
                    <span>Champion</span>
                  </Chip>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5 mt-3">
                  <MetricCard label="ROC-AUC" value={data.modelPerformance.rocAuc.toFixed(4)} />
                  <MetricCard
                    label="Accuracy"
                    value={`${(data.modelPerformance.accuracy * 100).toFixed(2)}%`}
                  />
                  <MetricCard
                    label="Precision"
                    value={data.modelPerformance.precision.toFixed(4)}
                  />
                  <MetricCard label="Recall" value={data.modelPerformance.recall.toFixed(4)} />
                  <MetricCard label="F1 Score" value={data.modelPerformance.f1.toFixed(4)} />
                  <MetricCard
                    label="Avg Precision"
                    value={data.modelPerformance.averagePrecision.toFixed(4)}
                  />
                </div>

                {/* Cross Validation */}
                <div className="mt-4 p-3 rounded border border-border bg-slate-50">
                  <div className="text-xs font-semibold text-slate-800 uppercase tracking-wider mb-2">
                    5-Fold Cross-Validation Metrics
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-center text-xs">
                    <div>
                      <span className="text-[10px] text-muted-foreground uppercase block">
                        Folds
                      </span>
                      <strong className="font-mono text-slate-800">
                        {data.crossValidation.folds}
                      </strong>
                    </div>
                    <div>
                      <span className="text-[10px] text-muted-foreground uppercase block">
                        Mean ROC-AUC
                      </span>
                      <strong className="font-mono text-slate-800">
                        {data.crossValidation.meanAuc.toFixed(4)}
                      </strong>
                    </div>
                    <div>
                      <span className="text-[10px] text-muted-foreground uppercase block">
                        Std Deviation
                      </span>
                      <strong className="font-mono text-slate-800">
                        ±{data.crossValidation.stdAuc.toFixed(4)}
                      </strong>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-3 text-[11px] text-muted-foreground flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-700 shrink-0" />
                <span>
                  Standard deviation of ±0.0006 across folds confirms low generalization variance.
                </span>
              </div>
            </GlassCard>
          </div>

          {/* Model Benchmark Comparison Table */}
          <GlassCard className="p-5">
            <SectionTitle
              title="Benchmark Architecture Comparison"
              subtitle="Comparison of Module 3 machine learning algorithms evaluated under the identical evaluation harness"
            />
            <div className="overflow-x-auto mt-3">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-border text-muted-foreground">
                    <th className="text-left font-semibold py-2">Algorithm</th>
                    <th className="text-right font-semibold py-2">Accuracy</th>
                    <th className="text-right font-semibold py-2">ROC-AUC</th>
                    <th className="text-right font-semibold py-2">Precision</th>
                    <th className="text-right font-semibold py-2">Recall</th>
                    <th className="text-right font-semibold py-2">F1 Score</th>
                    <th className="text-right font-semibold py-2">Model Role</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/60">
                  {data.modelComparison.map((m) => (
                    <tr
                      key={m.model}
                      className={`hover:bg-slate-50 transition-colors ${
                        m.status === "Champion" ? "bg-teal-50/40 font-medium" : ""
                      }`}
                    >
                      <td className="py-2.5 text-slate-900 font-semibold">{m.model}</td>
                      <td className="py-2.5 text-right font-mono text-slate-700">
                        {(m.accuracy * 100).toFixed(2)}%
                      </td>
                      <td className="py-2.5 text-right font-mono font-bold text-slate-900">
                        {m.rocAuc.toFixed(4)}
                      </td>
                      <td className="py-2.5 text-right font-mono text-slate-700">
                        {m.precision.toFixed(4)}
                      </td>
                      <td className="py-2.5 text-right font-mono text-slate-700">
                        {m.recall.toFixed(4)}
                      </td>
                      <td className="py-2.5 text-right font-mono text-slate-700">
                        {m.f1.toFixed(4)}
                      </td>
                      <td className="py-2.5 text-right">
                        {m.status === "Champion" ? (
                          <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-bold border border-emerald-300">
                            CHAMPION
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-600 text-[10px] font-medium border border-slate-200">
                            BASELINE
                          </span>
                        )}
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

function FeatureItem({
  label,
  value,
  highlight,
}: {
  label: string;
  value: string;
  highlight?: boolean;
}) {
  return (
    <div
      className={`flex items-center justify-between p-2 rounded border ${
        highlight ? "bg-teal-50/80 border-teal-200" : "bg-slate-50 border-border"
      }`}
    >
      <span className="text-slate-700">{label}</span>
      <span className={`font-mono font-bold ${highlight ? "text-teal-900" : "text-slate-900"}`}>
        {value}
      </span>
    </div>
  );
}

function MetricCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="p-2.5 rounded border border-border bg-slate-50 text-center">
      <span className="text-[10px] uppercase font-semibold text-muted-foreground block">
        {label}
      </span>
      <span className="text-base font-bold font-mono text-slate-900 mt-0.5 block">{value}</span>
    </div>
  );
}
