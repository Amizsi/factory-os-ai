import { create } from "zustand";
import { persist } from "zustand/middleware";
import { useLicenseStore } from "./license-store";
import { useFeatureFlagStore } from "./feature-flags";
import { hasPermission } from "@/lib/permission-engine";

export interface Portal {
  id: string;
  key: string;
  name: string;
  description: string;
  icon: string;
  href: string;
  module?: string;
  featureFlag?: string;
  permissions?: string[];
  roles?: string[];
  color?: string;
  order?: number;
}

interface PortalState {
  portals: Portal[];
  favoritePortals: string[];
  recentPortals: string[];
  selectedPortalId: string | null;

  setPortals: (portals: Portal[]) => void;
  toggleFavoritePortal: (id: string) => void;
  selectPortal: (id: string) => void;
  getAvailablePortals: () => Portal[];
  getCurrentPortal: () => Portal | null;
}

const ALL_PORTALS: Portal[] = [
  { id: "dashboard", key: "dashboard", name: "داشبورد", description: "نمای کلی سیستم", icon: "LayoutDashboard", href: "/dashboard", color: "#3b82f6", order: 0 },
  { id: "production", key: "production", name: "تولید", description: "مدیریت خط تولید", icon: "Factory", href: "/factory/[id]/production", module: "core", permissions: ["production:view"], order: 1 },
  { id: "maintenance", key: "maintenance", name: "تعمیرات و نگهداری", description: "PM و تعمیرات", icon: "Wrench", href: "/factory/[id]/maintenance", module: "core", permissions: ["maintenance:view"], order: 2 },
  { id: "assets", key: "assets", name: "مدیریت دارایی‌ها", description: "دارایی‌ها و تجهیزات", icon: "Package", href: "/factory/[id]/assets", module: "core", order: 3 },
  { id: "inventory", key: "inventory", name: "انبار", description: "مدیریت انبار", icon: "Warehouse", href: "/factory/[id]/inventory", module: "inventory", order: 4 },
  { id: "hr", key: "hr", name: "منابع انسانی", description: "پرسنل و شیفت", icon: "Users", href: "/factory/[id]/hr", module: "hr", order: 5 },
  { id: "quality", key: "quality", name: "کنترل کیفیت", description: "کیفیت و بازرسی", icon: "ClipboardCheck", href: "/factory/[id]/quality", module: "quality", order: 6 },
  { id: "energy", key: "energy", name: "انرژی", description: "مدیریت انرژی", icon: "Zap", href: "/factory/[id]/energy", module: "energy", order: 7 },
  { id: "forms", key: "forms", name: "فرم‌ها", description: "فرم‌های تولیدی", icon: "FileText", href: "/factory/[id]/forms", module: "core", order: 8 },
  { id: "reports", key: "reports", name: "گزارش‌ها", description: "گزارش‌های مدیریتی", icon: "BarChart3", href: "/factory/[id]/reports", module: "reports", order: 9 },
  { id: "analytics", key: "analytics", name: "تحلیل داده", description: "تحلیل و BI", icon: "TrendingUp", href: "/factory/[id]/analyze", module: "analytics", order: 10 },
  { id: "ai", key: "ai", name: "هوش مصنوعی", description: "AI و Copilot", icon: "Brain", href: "/factory/[id]/ai", module: "ai", featureFlag: "ai", permissions: ["ai:view"], order: 11 },
  { id: "projects", key: "projects", name: "پروژه‌ها", description: "مدیریت پروژه", icon: "FolderKanban", href: "/factory/[id]/projects", module: "projects", order: 12 },
  { id: "procurement", key: "procurement", name: "خرید", description: "تدارکات", icon: "ShoppingCart", href: "/factory/[id]/procurement", module: "procurement", order: 13 },
  { id: "sales", key: "sales", name: "فروش", description: "مدیریت فروش", icon: "TrendingUp", href: "/factory/[id]/sales", module: "sales", order: 14 },
  { id: "finance", key: "finance", name: "مالی", description: "مدیریت مالی", icon: "DollarSign", href: "/factory/[id]/finance", module: "finance", order: 15 },
  { id: "logistics", key: "logistics", name: "لجستیک", description: "حمل و نقل", icon: "Truck", href: "/factory/[id]/logistics", module: "logistics", order: 16 },
  { id: "settings-portal", key: "settings", name: "تنظیمات", description: "تنظیمات سیستم", icon: "Settings", href: "/settings", permissions: ["settings:view"], order: 99 },
  { id: "admin-portal", key: "admin", name: "مدیریت سیستم", description: "پنل سوپرادمین", icon: "Shield", href: "/admin", permissions: ["superuser"], color: "#ef4444", order: 100 },
];

export const usePortalStore = create<PortalState>()(
  persist(
    (set, get) => ({
      portals: ALL_PORTALS,
      favoritePortals: [],
      recentPortals: [],
      selectedPortalId: null,

      setPortals: (portals) => set({ portals }),
      toggleFavoritePortal: (id) => {
        const favs = get().favoritePortals;
        set({ favoritePortals: favs.includes(id) ? favs.filter((f) => f !== id) : [...favs, id] });
      },
      selectPortal: (id) => {
        const { recentPortals } = get();
        set({ selectedPortalId: id, recentPortals: [id, ...recentPortals.filter((p) => p !== id)].slice(0, 10) });
      },
      getAvailablePortals: () => {
        const { portals, favoritePortals } = get();
        const license = useLicenseStore.getState();
        const ff = useFeatureFlagStore.getState();
        const tenantId = "dev"; // In real app, this comes from auth

        return portals.filter((p) => {
          if (p.module && !license.isModuleEnabled(p.module)) return false;
          if (p.featureFlag && !ff.isEnabled(p.featureFlag, tenantId)) return false;
          if (p.permissions && !p.permissions.some((perm) => hasPermission(perm))) return false;
          return true;
        }).map((p) => ({
          ...p,
          favorite: favoritePortals.includes(p.id),
        })).sort((a, b) => (a.order ?? 99) - (b.order ?? 99));
      },
      getCurrentPortal: () => {
        const { portals, selectedPortalId } = get();
        return portals.find((p) => p.id === selectedPortalId) ?? null;
      },
    }),
    {
      name: "factoryos-portals",
      partialize: (state) => ({
        favoritePortals: state.favoritePortals,
        recentPortals: state.recentPortals,
        selectedPortalId: state.selectedPortalId,
      }),
    }
  )
);
