import { create } from "zustand";
import { persist } from "zustand/middleware";

export type LicensePlan = "trial" | "basic" | "professional" | "enterprise" | "custom";
export type LicenseStatus = "active" | "expired" | "grace_period" | "suspended" | "cancelled";

export interface LicenseModule {
  key: string;
  name: string;
  enabled: boolean;
  expiresAt?: string;
  limits?: Record<string, number>;
}

export interface LicenseInfo {
  id: string;
  tenantId: string;
  plan: LicensePlan;
  status: LicenseStatus;
  startDate: string;
  endDate: string;
  gracePeriodEnd?: string;
  maxUsers: number;
  maxProductionLines: number;
  maxPLCs: number;
  maxStorage: number; // GB
  maxApiCalls: number; // per day
  maxAiModels: number;
  maxReports: number;
  maxDashboards: number;
  maxWorkflows: number;
  maxIntegrations: number;
  modules: LicenseModule[];
  features: string[];
  createdAt: string;
  updatedAt: string;
}

export interface UsageStats {
  users: number;
  productionLines: number;
  plcs: number;
  storage: number;
  apiCalls: number;
  aiModels: number;
  reports: number;
  dashboards: number;
  workflows: number;
  integrations: number;
}

interface LicenseState {
  license: LicenseInfo | null;
  usage: UsageStats;
  verified: boolean;
  lastChecked: string | null;

  setLicense: (license: LicenseInfo) => void;
  setUsage: (usage: UsageStats) => void;
  setVerified: (v: boolean) => void;
  clearLicense: () => void;

  // Checkers
  isModuleEnabled: (moduleKey: string) => boolean;
  isFeatureEnabled: (feature: string) => boolean;
  getLimit: (key: keyof LicenseInfo) => number;
  getUsage: (key: keyof UsageStats) => number;
  isOverLimit: (key: keyof LicenseInfo, usageKey: keyof UsageStats) => boolean;
  daysRemaining: () => number;
  isExpired: () => boolean;
}

const DEFAULT_LICENSE: LicenseInfo = {
  id: "dev-license",
  tenantId: "dev",
  plan: "enterprise",
  status: "active",
  startDate: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString(),
  endDate: new Date(Date.now() + 335 * 24 * 60 * 60 * 1000).toISOString(),
  maxUsers: 9999,
  maxProductionLines: 999,
  maxPLCs: 9999,
  maxStorage: 9999,
  maxApiCalls: 999999,
  maxAiModels: 999,
  maxReports: 9999,
  maxDashboards: 999,
  maxWorkflows: 999,
  maxIntegrations: 999,
  modules: [
    { key: "core", name: "هسته", enabled: true },
    { key: "ai", name: "هوش مصنوعی", enabled: true },
    { key: "reports", name: "گزارش‌ها", enabled: true },
    { key: "analytics", name: "تحلیل", enabled: true },
    { key: "export", name: "خروجی", enabled: true },
    { key: "api", name: "API", enabled: true },
  ],
  features: ["ai", "advanced_analytics", "copilot", "predictions", "rca", "export_center", "reports", "dashboards", "webhooks", "api", "mfa", "import", "export"],
  createdAt: new Date().toISOString(),
  updatedAt: new Date().toISOString(),
};

const DEFAULT_USAGE: UsageStats = {
  users: 12, productionLines: 3, plcs: 24, storage: 156,
  apiCalls: 1234, aiModels: 2, reports: 45, dashboards: 8,
  workflows: 3, integrations: 2,
};

export const useLicenseStore = create<LicenseState>()(
  persist(
    (set, get) => ({
      license: DEFAULT_LICENSE,
      usage: DEFAULT_USAGE,
      verified: true,
      lastChecked: null,

      setLicense: (license) => set({ license, verified: true, lastChecked: new Date().toISOString() }),
      setUsage: (usage) => set({ usage }),
      setVerified: (v) => set({ verified: v }),
      clearLicense: () => set({ license: null, verified: false }),

      isModuleEnabled: (moduleKey) => {
        const { license } = get();
        if (!license) return false;
        if (license.plan === "enterprise") return true;
        return license.modules.some((m) => m.key === moduleKey && m.enabled);
      },

      isFeatureEnabled: (feature) => {
        const { license } = get();
        if (!license) return false;
        return license.features.includes(feature);
      },

      getLimit: (key) => {
        const { license } = get();
        return license ? (license[key] as number) ?? Infinity : 0;
      },

      getUsage: (key) => {
        const { usage } = get();
        return usage[key] ?? 0;
      },

      isOverLimit: (key, usageKey) => {
        const limit = get().getLimit(key);
        const used = get().getUsage(usageKey);
        return used >= limit;
      },

      daysRemaining: () => {
        const { license } = get();
        if (!license) return 0;
        const diff = new Date(license.endDate).getTime() - Date.now();
        return Math.max(0, Math.ceil(diff / (1000 * 60 * 60 * 24)));
      },

      isExpired: () => {
        const { license } = get();
        if (!license) return true;
        return new Date(license.endDate).getTime() < Date.now();
      },
    }),
    {
      name: "factoryos-license",
      partialize: (state) => ({
        license: state.license,
        usage: state.usage,
        verified: state.verified,
      }),
    }
  )
);
