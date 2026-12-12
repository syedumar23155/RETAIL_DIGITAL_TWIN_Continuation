import { Activity, Filter, Gauge, Sparkles, TrendingUp } from "lucide-react";
import { Badge, Sparkline } from "@/components/nexora";

function SampleTag() {
  return (
    <span className="tabular-mono rounded-full border border-[#253463] bg-[#0F1733] px-2 py-0.5 text-[9px] font-medium uppercase tracking-wider text-[#8B96B8]">
      Sample
    </span>
  );
}

function LiveEventsCard() {
  return (
    <div className="w-[270px] shrink-0 rounded-[28px] border border-[#1E2B54] bg-gradient-to-b from-[#121D42]/95 to-[#0A1024]/98 p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]">
      <div className="flex items-center justify-between">
        <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#8B96B8]">
          <Activity className="h-3.5 w-3.5 text-[#38BDF8]" />
          Event Stream
        </span>
        <SampleTag />
      </div>
      <div className="mt-3 flex items-baseline gap-2">
        <span className="tabular-mono text-2xl font-bold text-[#EAF0FF]">2,756,101</span>
        <Badge tone="live" dot>
          LIVE
        </Badge>
      </div>
      <div className="mt-1 text-[11px] text-[#8B96B8]">Observed view · addtocart · tx</div>
      <div className="mt-4 grid grid-cols-3 gap-2 text-[10px] tabular-mono">
        <div className="rounded-lg border border-[#1B2547] bg-[#070C1D] px-2 py-1.5">
          <div className="text-[#8B96B8]">Views</div>
          <div className="text-[#EAF0FF] font-semibold mt-0.5">2.66M</div>
        </div>
        <div className="rounded-lg border border-[#1B2547] bg-[#070C1D] px-2 py-1.5">
          <div className="text-[#8B96B8]">Carts</div>
          <div className="text-[#38BDF8] font-semibold mt-0.5">69.3K</div>
        </div>
        <div className="rounded-lg border border-[#1B2547] bg-[#070C1D] px-2 py-1.5">
          <div className="text-[#8B96B8]">Buyers</div>
          <div className="text-[#22C55E] font-semibold mt-0.5">11.7K</div>
        </div>
      </div>
    </div>
  );
}

function MiniFunnelCard() {
  const rows = [
    { label: "View", pct: 100, color: "#1F6BFF" },
    { label: "Add to cart", pct: 28, color: "#7C5CFF" },
    { label: "Purchase", pct: 11, color: "#38BDF8" },
  ];
  return (
    <div className="w-[270px] shrink-0 rounded-[28px] border border-[#1E2B54] bg-gradient-to-b from-[#131C40]/95 to-[#0A1024]/98 p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]">
      <div className="flex items-center justify-between">
        <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#8B96B8]">
          <Filter className="h-3.5 w-3.5 text-[#7C5CFF]" />
          Session Funnel
        </span>
        <SampleTag />
      </div>
      <div className="mt-3 text-sm font-semibold text-[#EAF0FF]">30-min Session Flow</div>
      <div className="mt-3 space-y-2.5">
        {rows.map((r) => (
          <div key={r.label} className="space-y-1">
            <div className="flex justify-between text-[11px]">
              <span className="text-[#EAF0FF]">{r.label}</span>
              <span className="tabular-mono text-[#8B96B8]">{r.pct}%</span>
            </div>
            <div className="h-1.5 w-full rounded-full bg-[#070C1D] overflow-hidden">
              <div
                className="h-full rounded-full"
                style={{ width: `${r.pct}%`, backgroundColor: r.color }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function ProbabilityGaugeCard({ featured = false }: { featured?: boolean }) {
  return (
    <div
      className={`w-[300px] shrink-0 rounded-[28px] border border-[#2C4280] bg-gradient-to-b from-[#172554]/95 via-[#0E1635]/98 to-[#0A1024] p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.08)] ${
        featured ? "scale-[1.04] z-10" : ""
      }`}
    >
      <div className="flex items-center justify-between">
        <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#93BCFF]">
          <Gauge className="h-3.5 w-3.5 text-[#38BDF8]" />
          Propensity Twin · C-1043
        </span>
        <SampleTag />
      </div>
      <div className="mt-3 flex items-baseline justify-between">
        <div>
          <div className="text-[11px] text-[#8B96B8]">buy_probability</div>
          <div className="tabular-mono text-3xl font-bold text-[#EAF0FF] mt-0.5">0.82</div>
        </div>
        <Badge tone="primary">High-intent</Badge>
      </div>
      <div className="mt-3 h-2 w-full rounded-full bg-[#070C1D] overflow-hidden">
        <div
          className="h-full rounded-full bg-gradient-to-r from-[#38BDF8] via-[#1F6BFF] to-[#7C5CFF]"
          style={{ width: "82%" }}
        />
      </div>
      <div className="mt-3 flex items-center justify-between text-[10px] tabular-mono text-[#8B96B8]">
        <span>ROC-AUC 0.7581</span>
        <span>90% Conformal: {"{Buyer}"}</span>
      </div>
    </div>
  );
}

function JourneySparklineCard() {
  return (
    <div className="w-[270px] shrink-0 rounded-[28px] border border-[#1E2B54] bg-gradient-to-b from-[#121D42]/95 to-[#0A1024]/98 p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]">
      <div className="flex items-center justify-between">
        <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#8B96B8]">
          <TrendingUp className="h-3.5 w-3.5 text-[#1F6BFF]" />
          Markov Horizon
        </span>
        <SampleTag />
      </div>
      <div className="mt-3 flex items-end justify-between gap-3">
        <div>
          <div className="tabular-mono text-2xl font-bold text-[#EAF0FF]">25.4%</div>
          <div className="text-[11px] text-[#8B96B8] mt-0.5">500 seeded runs · s=2026</div>
        </div>
        <Sparkline data={[14, 18, 17, 22, 24, 21, 27, 25]} color="#38BDF8" width={88} height={32} />
      </div>
      <div className="mt-3 rounded-lg border border-[#1B2547] bg-[#070C1D] px-2.5 py-1.5 text-[10px] tabular-mono text-[#8B96B8]">
        Browse → Cart → Purchase
      </div>
    </div>
  );
}

function RecommendationCard() {
  return (
    <div className="w-[270px] shrink-0 rounded-[28px] border border-[#1E2B54] bg-gradient-to-b from-[#151B42]/95 to-[#0A1024]/98 p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]">
      <div className="flex items-center justify-between">
        <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#8B96B8]">
          <Sparkles className="h-3.5 w-3.5 text-[#7C5CFF]" />
          Next-Best Item
        </span>
        <SampleTag />
      </div>
      <div className="mt-3 flex items-center justify-between">
        <span className="tabular-mono text-base font-bold text-[#EAF0FF]">ITEM-461686</span>
        <Badge tone="violet">Collaborative</Badge>
      </div>
      <p className="mt-2 text-[11px] text-[#8B96B8] leading-relaxed">
        IDF-dampened item co-occurrence from pre-September cart signals.
      </p>
      <div className="mt-3 text-[10px] tabular-mono text-[#38BDF8]">Rank #1 · Coverage 99.7x</div>
    </div>
  );
}

export function LoginMarqueeCards() {
  const row = (
    <div className="flex items-center gap-5 pr-5">
      <LiveEventsCard />
      <MiniFunnelCard />
      <ProbabilityGaugeCard featured />
      <JourneySparklineCard />
      <RecommendationCard />
    </div>
  );

  return (
    <div className="hidden md:block relative w-full overflow-hidden pt-4 pb-0 select-none">
      {/* Edge fade masks */}
      <div
        className="pointer-events-none absolute inset-y-0 left-0 z-20 w-24 bg-gradient-to-r from-[#050816] to-transparent"
        aria-hidden="true"
      />
      <div
        className="pointer-events-none absolute inset-y-0 right-0 z-20 w-24 bg-gradient-to-l from-[#050816] to-transparent"
        aria-hidden="true"
      />
      <div
        className="pointer-events-none absolute inset-x-0 bottom-0 z-20 h-10 bg-gradient-to-t from-[#050816] to-transparent"
        aria-hidden="true"
      />

      <div className="flex w-max animate-nexora-marquee translate-y-4">
        {row}
        <div aria-hidden="true">{row}</div>
      </div>
    </div>
  );
}
