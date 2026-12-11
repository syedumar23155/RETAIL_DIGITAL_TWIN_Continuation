import { createFileRoute } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import {
  GlassCard,
  PageHeader,
  SectionTitle,
  Chip,
  ProvenanceBadge,
  tooltipStyle,
} from "@/components/premium";
import {
  FlaskConical,
  Database,
  Award,
  Network,
  BookOpen,
  Lightbulb,
  Layers,
  Loader2,
  AlertTriangle,
  GitBranch,
  ListChecks,
  Sparkles,
  Users,
  ShieldCheck,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Cell,
  LabelList,
} from "recharts";
import { useResearch } from "@/hooks/use-research";
import type { ModelComparisonRow } from "@/hooks/use-research";

export const Route = createFileRoute("/research")({
  component: ResearchObservatory,
});

const METRIC_OPTIONS: {
  key: keyof ModelComparisonRow;
  label: string;
  fmt: (v: number) => string;
  desc: string;
}[] = [
  {
    key: "rocAuc",
    label: "ROC-AUC",
    fmt: (v) => v.toFixed(4),
    desc: "Discriminative accuracy across all thresholds for the temporal champion",
  },
  {
    key: "accuracy",
    label: "Accuracy",
    fmt: (v) => `${(v * 100).toFixed(2)}%`,
    desc: "Overall classification accuracy on holdout test partition",
  },
  {
    key: "f1",
    label: "F1 Score",
    fmt: (v) => v.toFixed(4),
    desc: "Harmonic mean of precision and recall (calibrated threshold 21.35%)",
  },
  {
    key: "precision",
    label: "Precision",
    fmt: (v) => v.toFixed(4),
    desc: "Fraction of predicted buyers who actually transacted",
  },
  {
    key: "recall",
    label: "Recall",
    fmt: (v) => v.toFixed(4),
    desc: "Fraction of ground-truth buyers correctly captured",
  },
];

const MODEL_COLORS: Record<string, string> = {
  XGBoost: "#0f766e",
  "Gradient Boosting": "#2563eb",
  "Random Forest": "#7c3aed",
  "Logistic Regression": "#d97706",
};

function ResearchObservatory() {
  const { data, isLoading, isError, error } = useResearch();

  const [metric, setMetric] = useState<keyof ModelComparisonRow>("rocAuc");
  const [confusionModel, setConfusionModel] = useState<string | null>(null);
  const [activeStep, setActiveStep] = useState(0);

  const metricOption = METRIC_OPTIONS.find((m) => m.key === metric)!;

  const metricChartData = useMemo(() => {
    if (!data) return [];
    return [...data.modelComparison]
      .sort((a, b) => (b[metric] as number) - (a[metric] as number))
      .map((m) => ({
        name: m.model,
        value: m[metric] as number,
        champion: m.champion,
      }));
  }, [data, metric]);

  const featureChartData = useMemo(() => {
    if (!data) return [];
    return [...data.featureImportance]
      .sort((a, b) => b.value - a.value)
      .map((f) => ({ name: f.feature, value: Math.round(f.value * 100) }));
  }, [data]);

  const selectedConfusion = useMemo(() => {
    if (!data) return null;
    const modelName = confusionModel ?? data.modelComparison.find((m) => m.champion)?.model;
    return data.confusionMatrices.find((c) => c.model === modelName) ?? null;
  }, [data, confusionModel]);

  if (isLoading) {
    return (
      <div className="px-4 sm:px-8 py-8 max-w-[1500px] mx-auto flex items-center justify-center min-h-[400px] text-muted-foreground gap-3">
        <Loader2 className="w-5 h-5 animate-spin text-teal-700" />
        <span className="text-xs">Loading empirical benchmarks and research artifacts…</span>
      </div>
    );
  }

  if (isError || !data) {
    return (
      <div className="px-4 sm:px-8 py-8 max-w-[1500px] mx-auto">
        <GlassCard className="p-6 border-rose-200 bg-rose-50/50">
          <div className="text-rose-900 font-semibold text-sm">
            Could not load research observatory data.
          </div>
          <div className="text-xs text-rose-700 mt-1">
            {error instanceof Error ? error.message : "Service error"} — confirm backend is running
            on port 5000.
          </div>
        </GlassCard>
      </div>
    );
  }

  const {
    datasetStats,
    segmentTable,
    modelComparison,
    heuristicBaseline,
    crossValidation,
    testSet,
    recommenderEvaluation,
    recommenderSourceMix,
    recommenderScale,
    pipeline,
    findings,
  } = data;

  const champion = modelComparison.find((m) => m.champion) ?? modelComparison[0];

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="Model Observatory & Empirical Research"
        title="Scientific Benchmarks, Cross-Validation & Methodology"
        description={`Temporal point-in-time evaluation (${testSet.size.toLocaleString()} test customers, ${testSet.buyers.toLocaleString()} future buyers).`}
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="DERIVED" />
            <Chip tone="primary">
              <FlaskConical className="w-3.5 h-3.5" />
              <span>Reproducible Research Suite</span>
            </Chip>
          </div>
        }
      />

      {/* Dataset Statistics Strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
        <div className="p-4 rounded-md border border-border bg-card text-center">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Digital Twin Entities
          </span>
          <div className="text-2xl font-bold font-mono text-slate-900 mt-1">
            {datasetStats.digitalTwins.toLocaleString()}
          </div>
          <span className="text-[10px] text-muted-foreground">Unique customer twins</span>
        </div>
        <div className="p-4 rounded-md border border-border bg-card text-center">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Extracted Features
          </span>
          <div className="text-2xl font-bold font-mono text-slate-900 mt-1">
            {datasetStats.features}
          </div>
          <span className="text-[10px] text-muted-foreground">Behavioral dimensions</span>
        </div>
        <div className="p-4 rounded-md border border-border bg-card text-center">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Behavioral Cohorts
          </span>
          <div className="text-2xl font-bold font-mono text-slate-900 mt-1">
            {datasetStats.segments}
          </div>
          <span className="text-[10px] text-muted-foreground">RFM behavioral clusters</span>
        </div>
        <div className="p-4 rounded-md border border-border bg-card text-center">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Recommendation Cache
          </span>
          <div className="text-2xl font-bold font-mono text-teal-800 mt-1">
            {datasetStats.recommendations.toLocaleString()}+
          </div>
          <span className="text-[10px] text-muted-foreground">Pre-computed candidates</span>
        </div>
      </div>

      {/* Architectural Pipeline Explorer */}
      <GlassCard className="p-5">
        <SectionTitle
          title="Digital Twin Architecture Pipeline"
          subtitle="Click any stage to inspect its data processing methodology and responsibilities"
        />
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2 mt-3">
          {pipeline.map((p, idx) => {
            const active = idx === activeStep;
            return (
              <button
                key={p.step}
                onClick={() => setActiveStep(idx)}
                className={`p-2.5 rounded-md border text-center transition-colors ${
                  active
                    ? "bg-teal-800 text-white border-teal-800 shadow-2xs font-semibold"
                    : "bg-slate-50 text-slate-700 border-border hover:bg-slate-100"
                }`}
              >
                <div className="text-[10px] opacity-70 uppercase font-mono">Stage {idx + 1}</div>
                <div className="text-xs font-semibold truncate mt-0.5">{p.step}</div>
              </button>
            );
          })}
        </div>
        <div className="mt-3 p-3 rounded-md bg-slate-50 border border-border text-xs text-slate-700 leading-relaxed">
          <strong className="text-slate-900">{pipeline[activeStep].step}:</strong>{" "}
          {pipeline[activeStep].detail}
        </div>
      </GlassCard>

      {/* Feature Importance & Model Benchmarks */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Feature Importance */}
        <GlassCard className="p-5">
          <SectionTitle
            title="XGBoost Feature Gain (Gini Importance)"
            subtitle="Relative percentage contribution of each feature in the tree split decisions"
          />
          <div className="h-[300px] mt-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={featureChartData}
                layout="vertical"
                margin={{ left: 10, right: 30, top: 4, bottom: 4 }}
              >
                <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" horizontal={false} />
                <XAxis
                  type="number"
                  domain={[0, 100]}
                  stroke="#94a3b8"
                  fontSize={10}
                  tickLine={false}
                  axisLine={{ stroke: "#e2e8f0" }}
                />
                <YAxis
                  type="category"
                  dataKey="name"
                  stroke="#475569"
                  fontSize={11}
                  tickLine={false}
                  axisLine={{ stroke: "#e2e8f0" }}
                  width={140}
                />
                <Tooltip contentStyle={tooltipStyle} formatter={(v: number) => [`${v}%`, "Gain"]} />
                <Bar dataKey="value" fill="#0f766e" radius={[0, 2, 2, 0]}>
                  <LabelList
                    dataKey="value"
                    position="right"
                    formatter={(v: number) => `${v}%`}
                    fontSize={10}
                    fill="#334155"
                  />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </GlassCard>

        {/* Model Benchmark Comparison */}
        <GlassCard className="p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-border">
              <SectionTitle
                title="Classifier Benchmark Performance"
                subtitle={
                  testSet.splitProtocol ??
                  `Temporal test partition (${testSet.size.toLocaleString()} customers, ${testSet.buyers.toLocaleString()} buyers)`
                }
              />
              <Chip tone="emerald">
                <Award className="w-3.5 h-3.5 text-emerald-700" />
                <span>Champion: {champion.model}</span>
              </Chip>
            </div>

            {/* Metric Switcher */}
            <div className="flex flex-wrap gap-1.5 mt-3 mb-2">
              {METRIC_OPTIONS.map((opt) => (
                <button
                  key={opt.key}
                  onClick={() => setMetric(opt.key)}
                  className={`px-2.5 py-1 rounded text-xs font-medium border transition-colors ${
                    metric === opt.key
                      ? "bg-teal-800 text-white border-teal-800 shadow-2xs"
                      : "bg-slate-50 text-slate-700 border-border hover:bg-slate-100"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
            <p className="text-[11px] text-muted-foreground mb-3">{metricOption.desc}</p>

            {/* Metric Comparison Chart */}
            <div className="h-[160px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={metricChartData}
                  margin={{ top: 8, right: 12, left: -10, bottom: 0 }}
                >
                  <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" vertical={false} />
                  <XAxis
                    dataKey="name"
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
                  />
                  <Tooltip
                    contentStyle={tooltipStyle}
                    formatter={(v: number) => metricOption.fmt(v)}
                  />
                  <Bar dataKey="value" radius={[2, 2, 0, 0]}>
                    {metricChartData.map((entry) => (
                      <Cell key={entry.name} fill={MODEL_COLORS[entry.name] ?? "#0f766e"} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="mt-3 p-2.5 rounded bg-slate-50 border border-dashed border-slate-300 flex items-center justify-between text-xs text-slate-700">
            <span>Heuristic Non-ML Baseline ({heuristicBaseline.label}):</span>
            <span className="font-mono font-bold text-slate-900">
              F1 {heuristicBaseline.f1.toFixed(4)}
            </span>
          </div>
        </GlassCard>
      </div>

      {/* Cross-Validation Stability & Confusion Matrix */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Stratified 5-Fold Cross Validation */}
        <GlassCard className="p-5">
          <SectionTitle
            title="Cross-Validation Stability (5-Fold Stratified)"
            subtitle={`${crossValidation.model} evaluated with stratified k-fold cross validation`}
          />
          <div className="h-[180px] mt-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={crossValidation.foldAuc.map((auc, i) => ({ fold: `Fold ${i + 1}`, auc }))}
                margin={{ top: 8, right: 12, left: 0, bottom: 0 }}
              >
                <CartesianGrid stroke="#e2e8f0" strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="fold"
                  stroke="#94a3b8"
                  fontSize={10}
                  tickLine={false}
                  axisLine={{ stroke: "#e2e8f0" }}
                />
                <YAxis
                  domain={[0.95, 1.0]}
                  stroke="#94a3b8"
                  fontSize={10}
                  tickLine={false}
                  axisLine={{ stroke: "#e2e8f0" }}
                />
                <Tooltip contentStyle={tooltipStyle} formatter={(v: number) => v.toFixed(4)} />
                <Bar dataKey="auc" name="ROC-AUC" fill="#059669" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-3 pt-3 border-t border-border flex flex-wrap items-center justify-between text-xs text-slate-700">
            <span>
              Mean AUC:{" "}
              <strong className="font-mono text-slate-900">
                {crossValidation.meanAuc.toFixed(4)}
              </strong>
            </span>
            <span>
              Std Dev:{" "}
              <strong className="font-mono text-slate-900">
                ±{crossValidation.stdAuc.toFixed(4)}
              </strong>
            </span>
            <span className="text-emerald-700 font-medium">
              Extremely low variance confirms stability
            </span>
          </div>
        </GlassCard>

        {/* Confusion Matrix */}
        <GlassCard className="p-5">
          <div className="flex items-center justify-between pb-2 border-b border-border">
            <SectionTitle
              title="Confusion Matrix"
              subtitle={`Test partition: ${testSet.size.toLocaleString()} customers, ${testSet.buyers.toLocaleString()} empirical buyers`}
            />
            <div className="flex gap-1">
              {modelComparison.map((m) => (
                <button
                  key={m.model}
                  onClick={() => setConfusionModel(m.model)}
                  className={`px-2 py-0.5 rounded text-[11px] border font-medium transition-colors ${
                    (confusionModel ?? champion.model) === m.model
                      ? "bg-teal-800 text-white border-teal-800"
                      : "bg-slate-50 text-slate-600 border-border hover:bg-slate-100"
                  }`}
                >
                  {m.model}
                </button>
              ))}
            </div>
          </div>

          {selectedConfusion && (
            <div className="mt-3 space-y-3">
              <div className="grid grid-cols-2 gap-2 text-center text-xs">
                <div className="p-3 rounded-md bg-emerald-50 border border-emerald-200">
                  <div className="text-xl font-bold font-mono text-emerald-900">
                    {selectedConfusion.tp.toLocaleString()}
                  </div>
                  <div className="text-[10px] uppercase font-semibold text-emerald-800 mt-1">
                    True Positive (TP)
                  </div>
                </div>
                <div className="p-3 rounded-md bg-amber-50 border border-amber-200">
                  <div className="text-xl font-bold font-mono text-amber-900">
                    {selectedConfusion.fp.toLocaleString()}
                  </div>
                  <div className="text-[10px] uppercase font-semibold text-amber-800 mt-1">
                    False Positive (FP)
                  </div>
                </div>
                <div className="p-3 rounded-md bg-rose-50 border border-rose-200">
                  <div className="text-xl font-bold font-mono text-rose-900">
                    {selectedConfusion.fn.toLocaleString()}
                  </div>
                  <div className="text-[10px] uppercase font-semibold text-rose-800 mt-1">
                    False Negative (FN)
                  </div>
                </div>
                <div className="p-3 rounded-md bg-slate-50 border border-slate-200">
                  <div className="text-xl font-bold font-mono text-slate-800">
                    {selectedConfusion.tn.toLocaleString()}
                  </div>
                  <div className="text-[10px] uppercase font-semibold text-slate-600 mt-1">
                    True Negative (TN)
                  </div>
                </div>
              </div>
              <p className="text-[11px] text-muted-foreground leading-relaxed">
                Reconstructed from calibrated test-set predictions. High recall ensures the majority
                of true buyers are captured despite significant class imbalance (0.83% base rate).
              </p>
            </div>
          )}
        </GlassCard>
      </div>

      {/* Recommendation Engine Evaluation (Temporal Holdout) */}
      <GlassCard className="p-5">
        <SectionTitle
          title="Recommendation Engine Evaluation (Temporal Holdout: Sep 2015)"
          subtitle="Trained on May–August 2015 events and evaluated on real September transactions"
        />
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 mt-3">
          <div className="p-3 rounded border border-border bg-slate-50 text-center">
            <span className="text-[10px] uppercase text-muted-foreground font-semibold block">
              Precision@10
            </span>
            <strong className="text-lg font-mono text-slate-900 mt-0.5 block">
              {recommenderEvaluation.precisionAt10.toFixed(4)}
            </strong>
          </div>
          <div className="p-3 rounded border border-border bg-slate-50 text-center">
            <span className="text-[10px] uppercase text-muted-foreground font-semibold block">
              Recall@10
            </span>
            <strong className="text-lg font-mono text-slate-900 mt-0.5 block">
              {recommenderEvaluation.recallAt10.toFixed(4)}
            </strong>
          </div>
          <div className="p-3 rounded border border-border bg-slate-50 text-center">
            <span className="text-[10px] uppercase text-muted-foreground font-semibold block">
              NDCG@10
            </span>
            <strong className="text-lg font-mono text-slate-900 mt-0.5 block">
              {recommenderEvaluation.ndcgAt10.toFixed(4)}
            </strong>
          </div>
          <div className="p-3 rounded border border-teal-200 bg-teal-50 text-center">
            <span className="text-[10px] uppercase text-teal-800 font-semibold block">
              HitRate@10
            </span>
            <strong className="text-lg font-mono text-teal-900 mt-0.5 block">
              {recommenderEvaluation.hitRateAt10.toFixed(4)}
            </strong>
          </div>
          <div className="p-3 rounded border border-border bg-slate-50 text-center">
            <span className="text-[10px] uppercase text-muted-foreground font-semibold block">
              Catalog Coverage
            </span>
            <strong className="text-lg font-mono text-slate-900 mt-0.5 block">
              {(recommenderEvaluation.coverage * 100).toFixed(1)}%
            </strong>
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-4 mt-4 pt-3 border-t border-border">
          <div className="p-3 rounded bg-slate-50 border border-border text-xs space-y-1">
            <div className="font-semibold text-slate-800">Lift Over Global Popularity Baseline</div>
            <div className="text-emerald-700 font-mono font-bold text-sm">
              +{recommenderEvaluation.upliftPct}% HitRate@10 improvement
            </div>
            <p className="text-[11px] text-muted-foreground">
              Baseline HitRate@10: {recommenderEvaluation.baselineHitRateAt10.toFixed(4)} vs Hybrid:{" "}
              {recommenderEvaluation.hitRateAt10.toFixed(4)}.
            </p>
          </div>
          <div className="p-3 rounded bg-slate-50 border border-border text-xs space-y-1">
            <div className="font-semibold text-slate-800">Recommender Serving Scale</div>
            <div className="font-mono text-slate-900">
              {recommenderScale.customersServed.toLocaleString()} customers served ·{" "}
              {recommenderScale.uniqueItemsRecommended.toLocaleString()} unique items
            </div>
            <p className="text-[11px] text-muted-foreground">
              Evaluated across {recommenderEvaluation.customersEvaluated.toLocaleString()} active
              September test customers.
            </p>
          </div>
        </div>
      </GlassCard>

      {/* Behavioral Segment Summary Table */}
      <GlassCard className="p-5">
        <SectionTitle
          title="Empirical Behavioral Segment Benchmarks"
          subtitle="Observed interaction volumes and calibrated intent metrics per customer segment"
        />
        <div className="overflow-x-auto mt-2">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-border text-muted-foreground">
                <th className="text-left font-semibold py-2">Customer Segment</th>
                <th className="text-right font-semibold py-2">Customer Count</th>
                <th className="text-right font-semibold py-2">Population Share</th>
                <th className="text-right font-semibold py-2">Mean Engagement</th>
                <th className="text-right font-semibold py-2">Mean Transactions</th>
                <th className="text-right font-semibold py-2">Mean Calibrated Intent</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/60">
              {segmentTable.map((row) => (
                <tr key={row.segment} className="hover:bg-slate-50 transition-colors">
                  <td className="py-2.5 font-semibold text-slate-900">{row.segment}</td>
                  <td className="py-2.5 text-right font-mono text-slate-700">
                    {row.count.toLocaleString()}
                  </td>
                  <td className="py-2.5 text-right font-mono text-slate-700">{row.pct}%</td>
                  <td className="py-2.5 text-right font-mono text-slate-700">
                    {row.avgEngagement}
                  </td>
                  <td className="py-2.5 text-right font-mono text-slate-700">{row.avgPurchases}</td>
                  <td className="py-2.5 text-right font-mono font-bold text-teal-800">
                    {row.avgIntent}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </GlassCard>

      {/* Research Findings & Scientific Notes */}
      <GlassCard className="p-5">
        <SectionTitle
          title="Methodological Contributions & Study Limitations"
          subtitle="Academic research notes and system boundaries"
        />
        <div className="grid md:grid-cols-3 gap-4 mt-3 text-xs">
          <div className="p-3.5 rounded-md border border-border bg-slate-50/60 space-y-1.5">
            <div className="font-semibold text-teal-900 flex items-center gap-1.5">
              <Lightbulb className="w-3.5 h-3.5 text-teal-700" />
              <span>Core Contribution</span>
            </div>
            <p className="text-slate-600 leading-relaxed">{findings.contribution}</p>
          </div>
          <div className="p-3.5 rounded-md border border-border bg-slate-50/60 space-y-1.5">
            <div className="font-semibold text-amber-900 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-amber-700" />
              <span>Dataset Limitations</span>
            </div>
            <p className="text-slate-600 leading-relaxed">{findings.limitation}</p>
          </div>
          <div className="p-3.5 rounded-md border border-border bg-slate-50/60 space-y-1.5">
            <div className="font-semibold text-blue-900 flex items-center gap-1.5">
              <FlaskConical className="w-3.5 h-3.5 text-blue-700" />
              <span>Future Directions</span>
            </div>
            <p className="text-slate-600 leading-relaxed">{findings.futureWork}</p>
          </div>
        </div>
      </GlassCard>
    </div>
  );
}

export default ResearchObservatory;
