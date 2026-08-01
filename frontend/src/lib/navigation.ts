import type { NavSection } from "@/stores/navigation-store";

export const DEFAULT_MENU_SECTIONS: NavSection[] = [
  {
    id: "dashboard",
    label: "داشبورد",
    items: [
      { id: "dashboard", label: "داشبورد اصلی", icon: "LayoutDashboard", href: "/dashboard" },
      { id: "dashboard-monitoring", label: "مانیتورینگ", icon: "Activity", href: "/dashboard/monitoring" },
      { id: "dashboard-analytics", label: "تحلیل‌ها", icon: "BarChart3", href: "/dashboard/analytics" },
    ],
  },
  {
    id: "factories",
    label: "کارخانه‌ها",
    permission: "tenant:view",
    items: [
      { id: "factories-list", label: "لیست کارخانه‌ها", icon: "Factory", href: "/factories" },
      { id: "factories-detail", label: "جزئیات کارخانه", icon: "Building2", href: "/factories/[id]" },
    ],
  },
  {
    id: "ai-center",
    label: "مرکز هوش مصنوعی",
    module: "ai",
    items: [
      { id: "ai-dashboard", label: "داشبورد AI", icon: "Brain", href: "/factory/[id]/ai" },
      { id: "ai-analytics", label: "تحلیل هوشمند", icon: "BarChart3", href: "/factory/[id]/ai/analytics" },
      { id: "ai-copilot", label: "Copilot", icon: "MessageSquare", href: "/factory/[id]/ai/copilot" },
      { id: "ai-predictions", label: "پیش‌بینی", icon: "Target", href: "/factory/[id]/ai/predictions" },
      { id: "ai-providers", label: "ارائه‌دهندگان", icon: "Cpu", href: "/factory/[id]/ai/providers" },
      { id: "ai-rca", label: "RCA", icon: "Search", href: "/factory/[id]/ai/rca" },
      { id: "ai-export", label: "مرکز خروجی", icon: "Download", href: "/factory/[id]/ai/export" },
    ],
  },
  {
    id: "management",
    label: "مدیریت",
    permission: "superuser",
    items: [
      { id: "users", label: "کاربران", icon: "Users", href: "/users", permission: "user:view" },
      { id: "roles", label: "نقش‌ها و مجوزها", icon: "Shield", href: "/roles", permission: "role:view" },
      { id: "permissions", label: "مجوزهای سیستم", icon: "Key", href: "/permissions", permission: "permission:view" },
      { id: "organization", label: "ساختار سازمانی", icon: "Building2", href: "/organization" },
      { id: "scheduler", label: "زمانبندی", icon: "Clock", href: "/scheduler" },
    ],
  },
  {
    id: "licensing",
    label: "لایسنس و ماژول",
    permission: "superuser",
    items: [
      { id: "licenses", label: "لایسنس‌ها", icon: "BadgeCheck", href: "/licenses", permission: "license:view" },
      { id: "modules", label: "ماژول‌ها", icon: "Puzzle", href: "/modules" },
      { id: "feature-flags", label: "Feature Flags", icon: "Flag", href: "/feature-flags" },
    ],
  },
  {
    id: "connections",
    label: "ارتباطات",
    items: [
      { id: "connections", label: "مرکز اتصالات", icon: "Cable", href: "/connections" },
      { id: "api-manager", label: "مدیریت API", icon: "Workflow", href: "/api-manager" },
      { id: "webhooks", label: "Webhook", icon: "Webhook", href: "/webhooks" },
    ],
  },
  {
    id: "monitoring",
    label: "مانیتورینگ",
    items: [
      { id: "monitoring", label: "داشبورد مانیتورینگ", icon: "Activity", href: "/monitoring" },
      { id: "logs", label: "مرکز لاگ‌ها", icon: "ScrollText", href: "/logs" },
      { id: "audit", label: "حسابرسی", icon: "ClipboardCheck", href: "/audit" },
      { id: "errors", label: "خطاها", icon: "AlertTriangle", href: "/errors" },
      { id: "system-health", label: "سلامت سیستم", icon: "HeartPulse", href: "/system-health" },
    ],
  },
  {
    id: "security",
    label: "امنیت",
    permission: "security:view",
    items: [
      { id: "security", label: "مرکز امنیت", icon: "ShieldCheck", href: "/security" },
      { id: "sessions", label: "نشست‌ها", icon: "Fingerprint", href: "/security/sessions" },
      { id: "ip-whitelist", label: "لیست سفید IP", icon: "Globe", href: "/security/ip-whitelist" },
      { id: "mfa", label: "احراز هویت دو مرحله‌ای", icon: "Smartphone", href: "/security/mfa" },
    ],
  },
  {
    id: "settings",
    label: "تنظیمات",
    items: [
      { id: "settings", label: "تنظیمات سیستم", icon: "Settings", href: "/settings" },
      { id: "backup", label: "بک‌آپ", icon: "Database", href: "/backup" },
      { id: "notifications", label: "اعلان‌ها", icon: "Bell", href: "/notifications" },
      { id: "profile", label: "پروفایل", icon: "User", href: "/profile" },
    ],
  },
  {
    id: "support",
    label: "پشتیبانی",
    items: [
      { id: "support", label: "مرکز پشتیبانی", icon: "Headphones", href: "/support" },
      { id: "help-center", label: "راهنما", icon: "HelpCircle", href: "/help" },
      { id: "release-notes", label: "نسخه‌ها", icon: "GitCompare", href: "/release-notes" },
    ],
  },
  {
    id: "developer",
    label: "توسعه‌دهندگان",
    permission: "superuser",
    items: [
      { id: "dev-api-explorer", label: "API Explorer", icon: "Code2", href: "/developer/api-explorer" },
      { id: "dev-webhook-tester", label: "Webhook Tester", icon: "Webhook", href: "/developer/webhook-tester" },
      { id: "dev-permissions", label: "Permission Inspector", icon: "Shield", href: "/developer/permissions" },
      { id: "dev-features", label: "Feature Inspector", icon: "Flag", href: "/developer/features" },
      { id: "dev-config", label: "Configuration Viewer", icon: "Settings2", href: "/developer/config" },
      { id: "dev-database", label: "Database Inspector", icon: "Database", href: "/developer/database" },
      { id: "dev-logs", label: "Log Explorer", icon: "ScrollText", href: "/developer/logs" },
    ],
  },
];

export const QUICK_ACTIONS = [
  { id: "create-factory", label: "ایجاد کارخانه جدید", icon: "Plus", href: "/factories/new" },
  { id: "invite-user", label: "دعوت کاربر", icon: "UserPlus", href: "/users/invite" },
  { id: "new-connection", label: "اتصال جدید", icon: "Cable", href: "/connections/new" },
  { id: "create-license", label: "لایسنس جدید", icon: "BadgeCheck", href: "/licenses/new" },
  { id: "run-analysis", label: "تحلیل جدید", icon: "BarChart3", href: "/factory/[id]/ai/analytics" },
];

export function getFlatMenu(): { id: string; label: string; icon: string; href?: string }[] {
  const flat: { id: string; label: string; icon: string; href?: string }[] = [];
  DEFAULT_MENU_SECTIONS.forEach((section) => {
    section.items.forEach((item) => {
      flat.push({ id: item.id, label: item.label, icon: item.icon, href: item.href });
      if (item.items) {
        item.items.forEach((sub) => flat.push({ id: sub.id, label: sub.label, icon: sub.icon, href: sub.href }));
      }
    });
  });
  return flat;
}
