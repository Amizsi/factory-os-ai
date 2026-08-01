import { create } from "zustand";
import { persist } from "zustand/middleware";

export type WidgetSize = "sm" | "md" | "lg" | "xl";
export type ThemeMode = "light" | "dark" | "system";

export interface DashboardWidget {
  id: string;
  type: string;
  title: string;
  size: WidgetSize;
  x: number;
  y: number;
  config?: Record<string, any>;
}

export interface WorkspaceState {
  // Layout
  sidebarWidth: "default" | "narrow" | "wide";
  sidebarPinned: boolean;
  fontSize: "small" | "medium" | "large";
  homePage: string;
  layout: "default" | "compact" | "comfortable";

  // Dashboard widgets
  widgets: DashboardWidget[];

  // Quick actions (custom order)
  quickActions: string[];

  // Theme override per workspace
  themeMode: ThemeMode;
  primaryColor: string;
  borderRadius: "sm" | "md" | "lg" | "xl";

  // Actions
  setSidebarWidth: (w: WorkspaceState["sidebarWidth"]) => void;
  setSidebarPinned: (p: boolean) => void;
  setFontSize: (s: WorkspaceState["fontSize"]) => void;
  setHomePage: (p: string) => void;
  setLayout: (l: WorkspaceState["layout"]) => void;
  setThemeMode: (t: ThemeMode) => void;
  setPrimaryColor: (c: string) => void;
  setBorderRadius: (r: WorkspaceState["borderRadius"]) => void;

  // Widget management
  setWidgets: (w: DashboardWidget[]) => void;
  addWidget: (w: DashboardWidget) => void;
  removeWidget: (id: string) => void;
  updateWidgetConfig: (id: string, config: Record<string, any>) => void;

  // Quick actions
  setQuickActions: (actions: string[]) => void;
  addQuickAction: (actionId: string) => void;
  removeQuickAction: (actionId: string) => void;
}

const DEFAULT_WIDGETS: DashboardWidget[] = [
  { id: "w-stats", type: "stats", title: "آمار سریع", size: "md", x: 0, y: 0 },
  { id: "w-recent", type: "recent", title: "فعالیت‌های اخیر", size: "lg", x: 0, y: 1 },
  { id: "w-chart", type: "chart", title: "نمودار", size: "md", x: 2, y: 1 },
  { id: "w-notifications", type: "notifications", title: "اعلان‌ها", size: "sm", x: 2, y: 0 },
];

export const useWorkspaceStore = create<WorkspaceState>()(
  persist(
    (set) => ({
      sidebarWidth: "default",
      sidebarPinned: true,
      fontSize: "medium",
      homePage: "/dashboard",
      layout: "default",
      widgets: DEFAULT_WIDGETS,
      quickActions: [],
      themeMode: "system",
      primaryColor: "blue",
      borderRadius: "lg",

      setSidebarWidth: (w) => set({ sidebarWidth: w }),
      setSidebarPinned: (p) => set({ sidebarPinned: p }),
      setFontSize: (s) => set({ fontSize: s }),
      setHomePage: (p) => set({ homePage: p }),
      setLayout: (l) => set({ layout: l }),
      setThemeMode: (t) => set({ themeMode: t }),
      setPrimaryColor: (c) => set({ primaryColor: c }),
      setBorderRadius: (r) => set({ borderRadius: r }),

      setWidgets: (widgets) => set({ widgets }),
      addWidget: (widget) => set((s) => ({ widgets: [...s.widgets, widget] })),
      removeWidget: (id) => set((s) => ({ widgets: s.widgets.filter((w) => w.id !== id) })),
      updateWidgetConfig: (id, config) =>
        set((s) => ({
          widgets: s.widgets.map((w) => (w.id === id ? { ...w, config: { ...w.config, ...config } } : w)),
        })),

      setQuickActions: (actions) => set({ quickActions: actions }),
      addQuickAction: (actionId) =>
        set((s) => ({ quickActions: s.quickActions.includes(actionId) ? s.quickActions : [...s.quickActions, actionId] })),
      removeQuickAction: (actionId) =>
        set((s) => ({ quickActions: s.quickActions.filter((a) => a !== actionId) })),
    }),
    { name: "factoryos-workspace" }
  )
);
