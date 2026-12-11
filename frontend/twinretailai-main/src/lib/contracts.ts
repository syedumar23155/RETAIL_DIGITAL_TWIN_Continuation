import { z } from "zod";

export const overviewSchema = z.object({
  kpis: z.object({
    totalCustomers: z.number(),
    buyers: z.number(),
    buyerPct: z.number(),
    highValueCount: z.number(),
    predictedBuyers: z.number(),
    avgBuyProbability: z.number(),
    conversionRate: z.number(),
    avgEngagementScore: z.number(),
  }),
  dailyActivity: z.array(
    z.object({
      date: z.string(),
      views: z.number(),
      carts: z.number(),
      purchases: z.number(),
    }),
  ),
  funnel: z.array(z.object({ name: z.string(), value: z.number(), fill: z.string() })),
  segments: z.array(
    z.object({ name: z.string(), value: z.number(), pct: z.number(), color: z.string() }),
  ),
  buyProbabilityHistogram: z.array(z.object({ bin: z.string(), count: z.number() })),
  insights: z.array(
    z.object({ tone: z.string(), label: z.string(), text: z.string(), pct: z.string() }),
  ),
  abandonedHighIntent: z.array(
    z.object({ visitorId: z.string(), segment: z.string(), risk: z.number() }),
  ),
  trendingItems: z.array(
    z.object({ itemId: z.string(), viewsLast7d: z.number(), uplift: z.string() }),
  ),
  segmentClvMatrix: z.object({
    segments: z.array(z.string()),
    tiers: z.array(z.string()),
    values: z.array(z.array(z.number())),
  }),
});

export const twinSchema = z.object({
  visitorId: z.string(),
  rawId: z.number(),
  segment: z.string(),
  clvTier: z.string(),
  behaviorType: z.string(),
  funnelPosition: z.string(),
  roiPotential: z.string(),
  engagementLevel: z.string(),
  firstSeen: z.string().nullable(),
  lastSeen: z.string().nullable(),
  activeDays: z.number(),
  totalViews: z.number(),
  totalAddToCarts: z.number(),
  totalPurchases: z.number(),
  buyProbability: z.number(),
  predictedBuyer: z.number(),
  decisionThreshold: z.number(),
  populationBuyRate: z.number(),
  engagementPercentile: z.number(),
  activityRank: z.number().nullable(),
  population: z.number(),
  radar: z.array(z.object({ trait: z.string(), value: z.number() })),
  timeline: z.array(
    z.object({
      time: z.string(),
      date: z.string(),
      event: z.string(),
      itemId: z.string(),
      channel: z.string(),
    }),
  ),
  recommendations: z.array(
    z.object({
      itemId: z.string(),
      source: z.string(),
      tag: z.string(),
      reason: z.string(),
      rank: z.number(),
    }),
  ),
  featureImportance: z.array(z.object({ feature: z.string(), weight: z.number() })),
  narrative: z.string(),
});

export const simulatorSchema = z.object({
  visitorId: z.string(),
  rawId: z.number(),
  segment: z.string(),
  behaviorType: z.string(),
  funnelPosition: z.string(),
  strategy: z.string(),
  baseline: z.object({
    views: z.number(),
    carts: z.number(),
    purchases: z.number(),
    buyProbability: z.number(),
  }),
  scenario: z.object({
    views: z.number(),
    carts: z.number(),
    purchases: z.number(),
    features: z.record(z.number()),
  }),
  prediction: z.object({
    buyProbability: z.number(),
    predictedBuyer: z.number(),
    threshold: z.number(),
  }),
  delta: z.object({ probability: z.number(), percentagePoints: z.number(), impact: z.string() }),
  channels: z.array(
    z.object({
      key: z.enum(["web", "app", "store"]),
      label: z.string(),
      medium: z.enum(["Digital", "Physical"]),
      description: z.string(),
      views: z.number(),
      carts: z.number(),
      events: z.number(),
      sharePct: z.number(),
      probabilityWithout: z.number(),
      attributionPoints: z.number(),
      observed: z.boolean(),
    }),
  ),
  omnichannel: z.object({
    channelsUsed: z.number(),
    isOmnichannel: z.boolean(),
    totalEvents: z.number(),
    digitalEvents: z.number(),
    physicalEvents: z.number(),
    digitalSharePct: z.number(),
    physicalSharePct: z.number(),
    simulatedChannels: z.array(z.string()),
    modelNote: z.string(),
    dataNote: z.string(),
  }),
  journey: z.array(
    z.object({
      step: z.number(),
      channel: z.enum(["web", "app", "store"]),
      label: z.string(),
      medium: z.string(),
      action: z.string(),
    }),
  ),
  journeySimulated: z.boolean(),
  recommendations: z.array(
    z.object({ itemId: z.string(), rank: z.number(), tag: z.string(), source: z.string() }),
  ),
  narrative: z.string(),
  model: z.object({
    name: z.string(),
    type: z.string(),
    threshold: z.number(),
    features: z.array(z.string()),
  }),
  dataSource: z.string(),
  catalogNote: z.string(),
});
