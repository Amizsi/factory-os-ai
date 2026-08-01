import { create } from "zustand";
import { persist } from "zustand/middleware";

export interface FeatureFlag {
  id: string;
  key: string;
  name: string;
  description: string;
  enabled: boolean;
  module?: string;
  tenantIds?: string[];
  version?: string;
  rolloutPercentage?: number;
  trial?: boolean;
  scheduleEnabled?: string;
  scheduleDisabled?: string;
}

interface FeatureFlagState {
  flags: FeatureFlag[];
  setFlags: (flags: FeatureFlag[]) => void;
  isEnabled: (key: string, tenantId?: string) => boolean;
  enableFlag: (key: string) => void;
  disableFlag: (key: string) => void;
  toggleFlag: (key: string) => void;
}

const DEFAULT_FLAGS: FeatureFlag[] = [
  { id: "ff-ai", key: "ai", name: "هوش مصنوعی", description: "ماژول هوش مصنوعی", enabled: true, module: "ai" },
  { id: "ff-advanced-analytics", key: "advanced_analytics", name: "تحلیل پیشرفته", description: "تحلیل داده پیشرفته", enabled: true },
  { id: "ff-copilot", key: "copilot", name: "Copilot", description: "دستیار هوشمند", enabled: true, module: "ai" },
  { id: "ff-predictions", key: "predictions", name: "پیش‌بینی", description: "مدل‌های پیش‌بینی", enabled: true, module: "ai" },
  { id: "ff-rca", key: "rca", name: "تحلیل ریشه", description: "Root Cause Analysis", enabled: true, module: "ai" },
  { id: "ff-export-center", key: "export_center", name: "مرکز خروجی", description: "Export reports", enabled: true },
  { id: "ff-reports", key: "reports", name: "گزارش‌ها", description: "Report engine", enabled: true },
  { id: "ff-dashboards", key: "dashboards", name: "داشبورد", description: "Dashboard builder", enabled: true },
  { id: "ff-webhooks", key: "webhooks", name: "Webhooks", description: "Webhook integrations", enabled: true },
  { id: "ff-api", key: "api", name: "API Access", description: "API دسترسی به", enabled: true },
  { id: "ff-mfa", key: "mfa", name: "MFA", description: "Two-factor authentication", enabled: true },
  { id: "ff-sso", key: "sso", name: "SSO", description: "Single Sign-On", enabled: false },
  { id: "ff-ldap", key: "ldap", name: "LDAP", description: "LDAP integration", enabled: false },
  { id: "ff-import", key: "import", name: "Import", description: "Data import", enabled: true },
  { id: "ff-export", key: "export", name: "Export", description: "Data export", enabled: true },
];

export const useFeatureFlagStore = create<FeatureFlagState>()(
  persist(
    (set, get) => ({
      flags: DEFAULT_FLAGS,

      setFlags: (flags) => set({ flags }),

      isEnabled: (key, tenantId) => {
        const flag = get().flags.find((f) => f.key === key);
        if (!flag) return false;
        if (!flag.enabled) return false;
        if (flag.tenantIds && tenantId && !flag.tenantIds.includes(tenantId)) return false;
        if (flag.rolloutPercentage !== undefined && flag.rolloutPercentage < 100) {
          // Simplified: just check percentage
          return Math.random() * 100 < flag.rolloutPercentage;
        }
        return true;
      },

      enableFlag: (key) => set((s) => ({ flags: s.flags.map((f) => (f.key === key ? { ...f, enabled: true } : f)) })),
      disableFlag: (key) => set((s) => ({ flags: s.flags.map((f) => (f.key === key ? { ...f, enabled: false } : f)) })),
      toggleFlag: (key) => set((s) => ({ flags: s.flags.map((f) => (f.key === key ? { ...f, enabled: !f.enabled } : f)) })),
    }),
    { name: "factoryos-feature-flags" }
  )
);
