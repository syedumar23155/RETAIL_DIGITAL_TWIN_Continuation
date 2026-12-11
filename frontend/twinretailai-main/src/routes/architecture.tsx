import { createFileRoute } from "@tanstack/react-router";
import { GlassCard, PageHeader, SectionTitle, Chip, ProvenanceBadge } from "@/components/premium";
import { useResearch } from "@/hooks/use-research";
import {
  Eye,
  ShoppingCart,
  Receipt,
  Package,
  Users,
  Brain,
  Target,
  Workflow,
  ArrowDown,
  Database,
  Radio,
  Server,
  Layers,
  Cpu,
  ShieldCheck,
  CheckCircle2,
  FlaskConical,
} from "lucide-react";

export const Route = createFileRoute("/architecture")({
  component: SystemArchitecture,
});

function SystemArchitecture() {
  const { data: research, isLoading } = useResearch();
  const champion = research?.modelComparison.find((model) => model.champion);
  const championAuc = champion?.rocAuc;

  return (
    <div className="px-4 sm:px-8 py-6 max-w-[1500px] mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        eyebrow="System Architecture & Data Flow"
        title="Analytical Subsystems & Data Pipeline Flow"
        description="End-to-end architecture translating 2,756,101 historical RetailRocket events into 1,407,580 customer digital twins, stateful Markov transition models, XGBoost V2 propensity inference, and a low-latency Flask/DuckDB serving engine."
        actions={
          <div className="flex items-center gap-2">
            <ProvenanceBadge type="OBSERVED" />
            <ProvenanceBadge type="DERIVED" />
            <Chip tone="primary">
              <Database className="w-3.5 h-3.5" />
              <span>DuckDB Embedded Store</span>
            </Chip>
          </div>
        }
      />

      {/* Verified Baseline KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
        <div className="p-4 rounded-md border border-border bg-card">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Observed Event Records
          </span>
          <div className="text-2xl font-bold font-mono text-slate-900 mt-1">2,756,101</div>
          <span className="text-[10px] text-muted-foreground">RetailRocket 2015 events</span>
        </div>
        <div className="p-4 rounded-md border border-border bg-card">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Customer Entities
          </span>
          <div className="text-2xl font-bold font-mono text-slate-900 mt-1">1,407,580</div>
          <span className="text-[10px] text-muted-foreground">Indexed visitor twins</span>
        </div>
        <div className="p-4 rounded-md border border-border bg-card">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Analytical Engine Latency
          </span>
          <div className="text-2xl font-bold font-mono text-teal-800 mt-1">&lt; 350 ms</div>
          <span className="text-[10px] text-muted-foreground">DuckDB column scans</span>
        </div>
        <div className="p-4 rounded-md border border-border bg-card">
          <span className="text-[10px] uppercase font-semibold text-muted-foreground tracking-wider block">
            Champion Model AUC
          </span>
          <div className="text-2xl font-bold font-mono text-emerald-700 mt-1">
            {isLoading ? "Loading..." : championAuc ? championAuc.toFixed(4) : "Unavailable"}
          </div>
          <span className="text-[10px] text-muted-foreground">Reported holdout test partition</span>
        </div>
      </div>

      {/* Architectural Diagram Flow */}
      <GlassCard className="p-6 space-y-6">
        {/* Layer 1: Data Ingestion & Storage */}
        <div className="p-4 rounded-md border border-border bg-slate-50/70">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Database className="w-4 h-4 text-teal-700" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                Layer 1: Empirical Storage & DuckDB Analytical Database
              </h3>
            </div>
            <ProvenanceBadge type="OBSERVED" />
          </div>
          <p className="text-xs text-muted-foreground mb-3">
            Persistent columnar DuckDB storage at{" "}
            <code>datasets/processed/retail_analytics.duckdb</code>. Indexed tables eliminate
            multi-gigabyte in-memory pandas copies.
          </p>
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
            <ComponentCard
              title="events"
              subtitle="2,756,101 rows"
              detail="Indices: visitorid, date, event"
              icon={Eye}
            />
            <ComponentCard
              title="digital_twins"
              subtitle="1,407,580 rows"
              detail="Indices: segment, clv_tier"
              icon={Users}
            />
            <ComponentCard
              title="category_tree"
              subtitle="1,669 rows"
              detail="Parent/child taxonomy"
              icon={Package}
            />
            <ComponentCard
              title="daily_summary"
              subtitle="139 daily rows"
              detail="Materialized activity log"
              icon={Receipt}
            />
            <ComponentCard
              title="Item Catalog"
              subtitle="466,867 items"
              detail="Numerical IDs (anonymous)"
              icon={ShoppingCart}
            />
          </div>
        </div>

        <FlowArrow />

        {/* Layer 2: Core Analytical & Intelligence Engines */}
        <div className="p-4 rounded-md border border-border bg-slate-50/70">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Cpu className="w-4 h-4 text-teal-700" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                Layer 2: Core Modeling & Behavioral Engines
              </h3>
            </div>
            <ProvenanceBadge type="DERIVED" />
          </div>
          <p className="text-xs text-muted-foreground mb-3">
            Modular Python analytical engines running in <code>backend/core</code> and{" "}
            <code>backend/models</code>.
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            <EngineBox
              title="Stateful Digital Twin (S_t)"
              icon={Users}
              tone="teal"
              description="Live in-memory customer state vector tracking cart items, session fatigue, and dynamic next-best-action rules."
            />
            <EngineBox
              title="Markov Journey Engine"
              icon={Workflow}
              tone="blue"
              description="Stochastic Markov path sampling driven by empirical transition matrices calibrated on 2.75M event sequences."
            />
            <EngineBox
              title="XGBoost V2 Propensity"
              icon={Brain}
              tone="purple"
              description="Temporal XGBoost classifier scoring future purchase probability from features available strictly before the prediction cutoff."
            />
            <EngineBox
              title="Hybrid Recommender"
              icon={Target}
              tone="emerald"
              description="Blended candidate ranker combining item co-occurrence matrices, behavioral cohorts, and popularity baselines."
            />
          </div>
        </div>

        <FlowArrow />

        {/* Layer 3: Serving & API Layer */}
        <div className="p-4 rounded-md border border-border bg-slate-50/70">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Server className="w-4 h-4 text-teal-700" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                Layer 3: Serving Infrastructure & Event Streaming
              </h3>
            </div>
            <span className="text-[10px] font-mono text-muted-foreground">
              Flask 3.x · Port 5000
            </span>
          </div>
          <p className="text-xs text-muted-foreground mb-3">
            High-throughput REST API with CORS isolation, HMAC admin authentication, in-memory ring
            buffers, and Server-Sent Events.
          </p>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
            <ComponentCard
              title="REST API Blueprints"
              subtitle="9 Modular Blueprints"
              detail="Overview, twin, simulator, cohort..."
              icon={Server}
            />
            <ComponentCard
              title="Event Pipeline"
              subtitle="Ring Buffer & Dispatch"
              detail="Sub-millisecond event ingestion"
              icon={Layers}
            />
            <ComponentCard
              title="SSE EventSource"
              subtitle="/api/stream/events"
              detail="Real-time push to frontend"
              icon={Radio}
            />
            <ComponentCard
              title="Replay Worker"
              subtitle="Historical Replay"
              detail="Speed control (1x, 10x, 50x)"
              icon={Workflow}
            />
          </div>
        </div>

        <FlowArrow />

        {/* Layer 4: Enterprise UI Presentation */}
        <div className="p-4 rounded-md border border-border bg-slate-50/70">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center gap-2">
              <Layers className="w-4 h-4 text-teal-700" />
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                Layer 4: Enterprise Analytics Workspace (Frontend)
              </h3>
            </div>
            <span className="text-[10px] font-mono text-muted-foreground">
              TanStack Start · React 19
            </span>
          </div>
          <p className="text-xs text-muted-foreground mb-3">
            Light-first analytics dashboard built with Vite, Tailwind CSS, Recharts, and accessible
            enterprise design tokens.
          </p>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
            <ComponentCard
              title="Command Overview"
              subtitle="Portfolio Analytics"
              detail="Daily trends, funnel, CLV matrix"
              icon={Layers}
            />
            <ComponentCard
              title="Twin Dossier"
              subtitle="Individual Inspector"
              detail="Radar profile, timeline, recs"
              icon={Users}
            />
            <ComponentCard
              title="Journey Simulator"
              subtitle="Interactive Lab"
              detail="Monte Carlo, counterfactuals, SSE"
              icon={Workflow}
            />
            <ComponentCard
              title="Model Observatory"
              subtitle="Empirical Benchmarks"
              detail="Confusion matrix, CV stability"
              icon={FlaskConical}
            />
          </div>
        </div>
      </GlassCard>

      {/* Verifiable Architecture Integrity Standards */}
      <GlassCard className="p-5">
        <SectionTitle
          title="Data Integrity & Architectural Guarantees"
          subtitle="Non-negotiable operational principles enforced across all codebase layers"
        />
        <div className="grid sm:grid-cols-3 gap-3.5 mt-3 text-xs">
          <div className="p-3.5 rounded-md border border-border bg-slate-50/50 space-y-1.5">
            <div className="font-semibold text-slate-900 flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-700" />
              <span>Zero Synthetic Price Inflation</span>
            </div>
            <p className="text-muted-foreground leading-relaxed">
              RetailRocket contains no price or product name columns. The system tracks item IDs
              verbatim without generating fake currency or catalog metadata.
            </p>
          </div>
          <div className="p-3.5 rounded-md border border-border bg-slate-50/50 space-y-1.5">
            <div className="font-semibold text-slate-900 flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-700" />
              <span>Temporal Validation Active</span>
            </div>
            <p className="text-muted-foreground leading-relaxed">
              The live model uses observation windows ending before future transaction targets. The
              original random lifetime split remains archived only for historical comparison.
            </p>
          </div>
          <div className="p-3.5 rounded-md border border-border bg-slate-50/50 space-y-1.5">
            <div className="font-semibold text-slate-900 flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-700" />
              <span>Explicit Provenance Taxonomy</span>
            </div>
            <p className="text-muted-foreground leading-relaxed">
              Every data point in the UI is tagged as OBSERVED, DERIVED, SIMULATED, or SYNTHETIC to
              prevent mistaking simulation for historical ground-truth.
            </p>
          </div>
        </div>
      </GlassCard>
    </div>
  );
}

function ComponentCard({
  title,
  subtitle,
  detail,
  icon: Icon,
}: {
  title: string;
  subtitle: string;
  detail: string;
  icon: React.ComponentType<{ className?: string }>;
}) {
  return (
    <div className="p-3 rounded-md border border-border bg-card">
      <div className="flex items-center gap-2 mb-1">
        <Icon className="w-3.5 h-3.5 text-teal-800" />
        <span className="font-mono font-semibold text-xs text-slate-900">{title}</span>
      </div>
      <div className="text-[11px] font-medium text-slate-700">{subtitle}</div>
      <div className="text-[10px] text-muted-foreground truncate mt-0.5">{detail}</div>
    </div>
  );
}

function EngineBox({
  title,
  icon: Icon,
  tone,
  description,
}: {
  title: string;
  icon: React.ComponentType<{ className?: string }>;
  tone: "teal" | "blue" | "purple" | "emerald";
  description: string;
}) {
  return (
    <div className="p-3.5 rounded-md border border-border bg-card space-y-2">
      <div className="flex items-center gap-2">
        <div className="w-7 h-7 rounded bg-teal-800 text-white grid place-items-center">
          <Icon className="w-3.5 h-3.5" />
        </div>
        <h4 className="text-xs font-bold text-slate-900">{title}</h4>
      </div>
      <p className="text-[11px] text-muted-foreground leading-relaxed">{description}</p>
    </div>
  );
}

function FlowArrow() {
  return (
    <div className="flex justify-center py-1">
      <div className="flex flex-col items-center text-teal-700">
        <div className="w-px h-4 bg-teal-300" />
        <ArrowDown className="w-3.5 h-3.5" />
      </div>
    </div>
  );
}
