export type ActionPriority = "Critical" | "High" | "Normal";

export type ActionTone = "neutral" | "green" | "amber" | "red" | "blue";

export type RecommendedStep = {
  id: string;
  label: string;
  detail: string;
  owner: string;
};

export type ActionTimelineEvent = {
  time: string;
  title: string;
  detail: string;
  actor: string;
};

export type ActionItem = {
  id: string;
  title: string;
  priority: ActionPriority;
  tone: ActionTone;
  detail: string;
  owner: string;
  due: string;
  summary: string;
  impact: {
    revenue: string;
    customers: string;
    operations: string;
    risk: string;
  };
  recommendedSteps: RecommendedStep[];
  timeline: ActionTimelineEvent[];
  startingNote: string;
};

export const actionItems: ActionItem[] = [
  {
    id: "northline-substitutions",
    title: "Approve substitutions for Northline Foods",
    priority: "Critical",
    tone: "red",
    detail: "6 order lines affected by low case inventory.",
    owner: "Sales Ops",
    due: "9:30 AM",
    summary:
      "Northline Foods has a delivery window this afternoon, but six ordered SKUs are below available case quantity. Atlas found approved alternates for four lines and two lines that need operator judgment before the pick wave can be released.",
    impact: {
      revenue: "$18.4k order value at risk",
      customers: "1 strategic account, 4 ship-to locations",
      operations: "Wave 03 is partially blocked until substitutions are approved",
      risk: "Missed delivery window may trigger service credit review",
    },
    recommendedSteps: [
      {
        id: "approve-approved-alternates",
        label: "Approve the four pre-approved alternates",
        detail: "Uses customer-approved substitution rules and preserves the afternoon delivery.",
        owner: "Sales Ops",
      },
      {
        id: "call-buyer-two-lines",
        label: "Request buyer approval for the two open lines",
        detail: "Creates a call note and keeps the affected lines out of the release until confirmed.",
        owner: "Account Manager",
      },
      {
        id: "split-short-lines",
        label: "Split the two unresolved lines to tomorrow",
        detail: "Releases available inventory today and schedules a follow-up shipment.",
        owner: "Warehouse",
      },
    ],
    timeline: [
      {
        time: "7:42 AM",
        title: "Inventory refresh completed",
        detail: "Available quantity dropped below committed demand for six order lines.",
        actor: "Atlas",
      },
      {
        time: "8:05 AM",
        title: "Substitution rules evaluated",
        detail: "Four alternates matched customer approval rules with acceptable margin impact.",
        actor: "AI Actions",
      },
      {
        time: "8:18 AM",
        title: "Pick wave held",
        detail: "Wave 03 held before release to avoid a short shipment.",
        actor: "Warehouse",
      },
      {
        time: "9:30 AM",
        title: "Decision due",
        detail: "Operator action needed to keep the planned delivery route intact.",
        actor: "Sales Ops",
      },
    ],
    startingNote: "Customer prefers no-brand substitutions unless buyer confirms by phone.",
  },
  {
    id: "harbor-produce-inbound",
    title: "Review late inbound from Harbor Produce",
    priority: "High",
    tone: "amber",
    detail: "ETA moved by 4 hours; 12 replenishment rules impacted.",
    owner: "Purchasing",
    due: "10:15 AM",
    summary:
      "Harbor Produce moved the inbound ETA from 9:00 AM to 1:00 PM. Several replenishment recommendations still assume morning availability, so purchasing needs to decide whether to expedite, rebalance, or notify affected accounts.",
    impact: {
      revenue: "$12.8k downstream demand exposed",
      customers: "7 accounts with same-day replenishment dependency",
      operations: "Receiving labor and outbound staging need a revised plan",
      risk: "Late receiving may push chilled items into tomorrow's delivery plan",
    },
    recommendedSteps: [
      {
        id: "expedite-inbound",
        label: "Ask vendor for partial expedite",
        detail: "Prioritizes the 18 highest demand cases for earlier carrier handoff.",
        owner: "Purchasing",
      },
      {
        id: "rebalance-stock",
        label: "Rebalance from alternate warehouse",
        detail: "Moves available stock from Ponce for the two highest-risk accounts.",
        owner: "Inventory",
      },
      {
        id: "notify-accounts",
        label: "Notify affected accounts",
        detail: "Prepares a short ETA update for account managers to review.",
        owner: "Sales Ops",
      },
    ],
    timeline: [
      {
        time: "6:55 AM",
        title: "Vendor appointment confirmed",
        detail: "Original receiving appointment confirmed for 9:00 AM.",
        actor: "Vendor Portal",
      },
      {
        time: "8:11 AM",
        title: "ETA changed",
        detail: "Carrier updated projected arrival to 1:00 PM.",
        actor: "Carrier Feed",
      },
      {
        time: "8:16 AM",
        title: "Demand impact calculated",
        detail: "Atlas found 12 replenishment rules depending on the delayed inbound.",
        actor: "Atlas",
      },
    ],
    startingNote: "Harbor has been late twice this week; ask for confirmed pallet sequence.",
  },
  {
    id: "release-wave-03",
    title: "Release morning pick wave",
    priority: "Normal",
    tone: "green",
    detail: "Wave 03 has passed address and credit checks.",
    owner: "Warehouse",
    due: "11:00 AM",
    summary:
      "Morning pick wave 03 is ready for release. Address validation, credit checks, and route capacity checks are complete. The operator only needs to confirm that the two watchlist accounts can ship as planned.",
    impact: {
      revenue: "$42.6k ready to move",
      customers: "23 accounts in the wave",
      operations: "44 picks can move to active warehouse work",
      risk: "Low risk if released before 11:00 AM",
    },
    recommendedSteps: [
      {
        id: "release-full-wave",
        label: "Release the full wave",
        detail: "Moves all eligible picks to warehouse execution.",
        owner: "Warehouse",
      },
      {
        id: "hold-watchlist",
        label: "Hold two watchlist accounts",
        detail: "Releases the rest of the wave while keeping watchlist orders in review.",
        owner: "Operations",
      },
      {
        id: "notify-dispatch",
        label: "Notify dispatch after release",
        detail: "Sends dispatch a concise summary of route and dock expectations.",
        owner: "Dispatch",
      },
    ],
    timeline: [
      {
        time: "7:20 AM",
        title: "Credit checks passed",
        detail: "No hard credit holds found in the wave.",
        actor: "Finance",
      },
      {
        time: "7:56 AM",
        title: "Route capacity checked",
        detail: "Dispatch confirmed capacity for the planned stops.",
        actor: "Dispatch",
      },
      {
        time: "8:22 AM",
        title: "Wave ready",
        detail: "Atlas marked wave 03 ready for operator release.",
        actor: "Atlas",
      },
    ],
    startingNote: "Watchlist accounts are operationally clear but should be monitored after release.",
  },
];

export function getActionItem(actionId: string): ActionItem | undefined {
  return actionItems.find((item) => item.id === actionId);
}
