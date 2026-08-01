"use client";
import { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/stores/auth-store";
import { useNavigationStore, type NavSection, type NavItem } from "@/stores/navigation-store";
import { useNotificationStore } from "@/stores/notification-store";
import { DEFAULT_MENU_SECTIONS } from "@/lib/navigation";
import { Icon } from "./icon-map";
import { ThemeToggle } from "./theme-toggle";
import { CommandPalette } from "./command-palette";
import { Breadcrumb } from "../ui/breadcrumb";
import { Avatar } from "../ui/avatar";
import { Separator } from "../ui/separator";
import { CountBadge } from "../ui/badge";
import {
  ChevronLeft, ChevronRight, ChevronDown, LogOut, User, Settings, HelpCircle,
  Bell, Search, Star, EyeOff, GripVertical, X, LayoutDashboard, Menu,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

function buildBreadcrumbs(pathname: string): { label: string; href?: string }[] {
  const parts = pathname.split("/").filter(Boolean);
  const labels: Record<string, string> = {
    dashboard: "داشبورد", factories: "کارخانه‌ها", users: "کاربران",
    roles: "نقش‌ها", permissions: "مجوزها", licenses: "لایسنس‌ها",
    modules: "ماژول‌ها", organization: "سازمان", settings: "تنظیمات",
    security: "امنیت", logs: "لاگ‌ها", connections: "اتصالات",
    "api-manager": "API", notifications: "اعلان‌ها", support: "پشتیبانی",
    monitoring: "مانیتورینگ", backup: "بک‌آپ", scheduler: "زمانبندی",
    audit: "حسابرسی", errors: "خطاها", profile: "پروفایل",
    ai: "هوش مصنوعی", analytics: "تحلیل", copilot: "دستیار",
    predictions: "پیش‌بینی", providers: "ارائه‌دهندگان", rca: "تحلیل ریشه",
    export: "خروجی", "feature-flags": "Feature Flags",
    sessions: "نشست‌ها", "ip-whitelist": "IP لیست سفید", mfa: "احراز هویت",
    webhooks: "Webhook", "release-notes": "نسخه‌ها",
    "system-health": "سلامت سیستم", "help": "راهنما",
    developer: "توسعه‌دهندگان", new: "جدید", edit: "ویرایش",
  };
  return parts.map((part, i) => ({
    label: labels[part] || part,
    href: i < parts.length - 1 ? "/" + parts.slice(0, i + 1).join("/") : undefined,
  }));
}

/** Navigation items with `[param]` pattern can't be used as Link href in App Router */
function isDynamicHref(href: string): boolean {
  return href.includes("[");
}

function findActiveItem(sections: NavSection[], pathname: string): NavItem | null {
  for (const section of sections) {
    for (const item of section.items) {
      if (item.href && !isDynamicHref(item.href) && pathname.startsWith(item.href)) return item;
      if (item.items) {
        for (const sub of item.items) {
          if (sub.href && !isDynamicHref(sub.href) && pathname.startsWith(sub.href)) return sub;
        }
      }
    }
  }
  return null;
}

function SidebarItem({
  item, depth = 0, collapsed, pathname,
  onToggleFavorite, onToggleHidden, onNavigate,
}: {
  item: NavItem; depth?: number; collapsed: boolean; pathname: string;
  onToggleFavorite: (id: string) => void;
  onToggleHidden: (id: string) => void;
  onNavigate: (href: string) => void;
}) {
  const { favorites, isHidden } = useNavigationStore();
  const isActive = item.href ? pathname.startsWith(item.href) : false;
  const isFav = favorites.includes(item.id);
  const hidden = isHidden(item.id);

  if (hidden && !isActive) return null;

  const isDynamic = item.href ? isDynamicHref(item.href) : false;

  // Dynamic hrefs (e.g. /factories/[id]): render as plain non-clickable item
  if (isDynamic) {
    return (
      <div>
        <div
          className={cn(
            "group relative flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-all duration-150",
            collapsed && "justify-center px-2",
            "text-foreground/50 cursor-default"
          )}
          title={collapsed ? item.label : undefined}
          style={{ paddingRight: collapsed ? undefined : `${12 + depth * 12}px` }}
        >
          <Icon name={item.icon} className="shrink-0 text-muted-foreground/40" />
          {!collapsed && (
            <>
              <span className="flex-1 truncate">{item.label}</span>
              {item.badge !== undefined && (
                <CountBadge count={item.badge} variant="secondary" />
              )}
              <div className="hidden group-hover:flex items-center gap-0.5">
                <button
                  onClick={(e) => { e.preventDefault(); e.stopPropagation(); onToggleFavorite(item.id); }}
                  className={cn("rounded p-0.5 transition-colors", isFav ? "text-amber-500" : "text-muted-foreground hover:text-amber-500")}
                >
                  <Star className="h-3 w-3" fill={isFav ? "currentColor" : "none"} />
                </button>
                <button
                  onClick={(e) => { e.preventDefault(); e.stopPropagation(); onToggleHidden(item.id); }}
                  className="rounded p-0.5 text-muted-foreground hover:text-foreground"
                >
                  <EyeOff className="h-3 w-3" />
                </button>
              </div>
            </>
          )}
          {collapsed && isFav && (
            <div className="absolute -top-0.5 -right-0.5 h-2 w-2 rounded-full bg-amber-500" />
          )}
        </div>
      </div>
    );
  }

  // Static href: render as <Link>
  return (
    <div>
      <Link
        href={item.href || "#"}
        onClick={(e) => {
          if (!item.href) e.preventDefault();
          if (item.href) onNavigate(item.href);
        }}
        className={cn(
          "group relative flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-all duration-150",
          collapsed && "justify-center px-2",
          isActive
            ? "bg-primary/10 text-primary font-medium"
            : "text-foreground/70 hover:bg-muted hover:text-foreground"
        )}
        title={collapsed ? item.label : undefined}
        style={{ paddingRight: collapsed ? undefined : `${12 + depth * 12}px` }}
      >
        <Icon name={item.icon} className={cn("shrink-0", isActive && "text-primary")} />
        {!collapsed && (
          <>
            <span className="flex-1 truncate">{item.label}</span>
            {item.badge !== undefined && (
              <CountBadge count={item.badge} variant={isActive ? "default" : "secondary"} />
            )}
            <div className="hidden group-hover:flex items-center gap-0.5">
              <button
                onClick={(e) => { e.preventDefault(); e.stopPropagation(); onToggleFavorite(item.id); }}
                className={cn("rounded p-0.5 transition-colors", isFav ? "text-amber-500" : "text-muted-foreground hover:text-amber-500")}
              >
                <Star className="h-3 w-3" fill={isFav ? "currentColor" : "none"} />
              </button>
              <button
                onClick={(e) => { e.preventDefault(); e.stopPropagation(); onToggleHidden(item.id); }}
                className="rounded p-0.5 text-muted-foreground hover:text-foreground"
              >
                <EyeOff className="h-3 w-3" />
              </button>
            </div>
          </>
        )}
        {collapsed && isFav && (
          <div className="absolute -top-0.5 -right-0.5 h-2 w-2 rounded-full bg-amber-500" />
        )}
      </Link>
    </div>
  );
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const {
    sections, setSections, sidebarCollapsed, toggleSidebar, setSidebarCollapsed,
    toggleFavorite, toggleHidden, setSearchOpen, addRecentPage,
  } = useNavigationStore();
  const { unreadCount } = useNotificationStore();
  const [profileOpen, setProfileOpen] = useState(false);
  const [mounted, setMounted] = useState(false);

  // Initialize menu sections
  useEffect(() => {
    if (sections.length === 0) {
      setSections(DEFAULT_MENU_SECTIONS);
    }
    setMounted(true);
  }, []);

  // Track recent pages
  useEffect(() => {
    if (mounted && pathname !== "/") {
      const active = findActiveItem(sections.length > 0 ? sections : DEFAULT_MENU_SECTIONS, pathname);
      addRecentPage({
        href: pathname,
        label: active?.label || "صفحه",
        icon: active?.icon || "LayoutDashboard",
        visitedAt: Date.now(),
      });
    }
  }, [pathname, mounted]);

  const activeItem = findActiveItem(sections.length > 0 ? sections : DEFAULT_MENU_SECTIONS, pathname);
  const breadcrumbs = buildBreadcrumbs(pathname);

  // Filter: only favorites section
  const favoriteItems = sections
    .flatMap(s => s.items)
    .filter(i => useNavigationStore.getState().favorites.includes(i.id) && !useNavigationStore.getState().isHidden(i.id));

  // Collapse sidebar on mobile
  const [isMobile, setIsMobile] = useState(false);
  useEffect(() => {
    const check = () => setIsMobile(window.innerWidth < 768);
    check();
    window.addEventListener("resize", check);
    return () => window.removeEventListener("resize", check);
  }, []);

  const sidebarWidth = sidebarCollapsed ? "w-16" : "w-64";
  const marginSide = sidebarCollapsed ? "mr-16" : "mr-64";

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      <CommandPalette />

      {/* Mobile Overlay */}
      <AnimatePresence>
        {isMobile && !sidebarCollapsed && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-20 bg-black/50"
            onClick={() => setSidebarCollapsed(true)}
          />
        )}
      </AnimatePresence>

      {/* ─── Sidebar ─────────────────────────────────────── */}
      <aside
        className={cn(
          "fixed inset-y-0 right-0 z-30 flex flex-col border-l border-border bg-card transition-all duration-300",
          isMobile ? (sidebarCollapsed ? "-right-16" : "right-0 w-72") : sidebarWidth
        )}
      >
        {/* Logo */}
        <div className={cn(
          "flex h-14 items-center border-b border-border shrink-0",
          sidebarCollapsed ? "justify-center px-2" : "justify-between px-4"
        )}>
          {!sidebarCollapsed && (
            <Link href="/dashboard" className="flex items-center gap-2.5">
              <div className="h-7 w-7 rounded-lg bg-primary flex items-center justify-center">
                <span className="text-white text-xs font-bold">F</span>
              </div>
              <span className="text-base font-bold tracking-tight">FactoryOS</span>
            </Link>
          )}
          <button onClick={toggleSidebar} className="rounded-lg p-1.5 hover:bg-muted transition-colors">
            {sidebarCollapsed
              ? <Icon name="ChevronLeft" className="h-4 w-4" />
              : <Icon name="ChevronRight" className="h-4 w-4" />
            }
          </button>
        </div>

        {/* Favorites shortcut */}
        {!sidebarCollapsed && favoriteItems.length > 0 && (
          <div className="px-2 pt-3 pb-1">
            <div className="flex items-center gap-1.5 px-3 mb-1.5">
              <Star className="h-3 w-3 text-amber-500" fill="currentColor" />
              <span className="text-[10px] font-medium text-muted-foreground uppercase tracking-wider">موارد دلخواه</span>
            </div>
            <div className="flex flex-wrap gap-1">
              {favoriteItems.slice(0, 5).filter(i => !i.href || !isDynamicHref(i.href)).map((item) => (
                <Link
                  key={item.id}
                  href={item.href || "#"}
                  className={cn(
                    "flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs transition-colors",
                    pathname.startsWith(item.href || "#") ? "bg-primary/10 text-primary" : "bg-muted/50 text-muted-foreground hover:bg-muted"
                  )}
                >
                  <Icon name={item.icon} className="h-3 w-3" />
                  {item.label}
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto p-2 space-y-1 scrollbar-thin">
          {sections.map((section) => {
            const visibleItems = section.items.filter(i => !useNavigationStore.getState().isHidden(i.id));
            if (visibleItems.length === 0) return null;
            return (
              <div key={section.id}>
                {!sidebarCollapsed && (
                  <p className="px-3 pt-4 pb-1 text-[10px] font-semibold text-muted-foreground uppercase tracking-wider">
                    {section.label}
                  </p>
                )}
                {visibleItems.map((item) => (
                  <SidebarItem
                    key={item.id}
                    item={item}
                    collapsed={sidebarCollapsed}
                    pathname={pathname}
                    onToggleFavorite={toggleFavorite}
                    onToggleHidden={toggleHidden}
                    onNavigate={(href) => { addRecentPage({ href, label: item.label, icon: item.icon, visitedAt: Date.now() }); }}
                  />
                ))}
              </div>
            );
          })}
        </nav>

        {/* User profile at bottom */}
        <div className="border-t border-border p-2 shrink-0">
          <div className={cn(
            "flex items-center gap-3 rounded-xl px-3 py-2.5 transition-colors hover:bg-muted cursor-pointer",
            sidebarCollapsed && "justify-center"
          )}>
            <Avatar name={user?.full_name} size="sm" />
            {!sidebarCollapsed && (
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate leading-tight">{user?.full_name || "کاربر"}</p>
                <p className="text-[11px] text-muted-foreground truncate leading-tight">{user?.email || ""}</p>
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* ─── Main Content ────────────────────────────────── */}
      <div className={cn(
        "flex flex-1 flex-col transition-all duration-300",
        isMobile ? "mr-0" : marginSide
      )}>
        {/* Top Bar */}
        <header className="sticky top-0 z-10 flex h-14 items-center gap-3 border-b border-border bg-background/80 backdrop-blur-sm px-4 lg:px-6">
          {/* Mobile menu toggle */}
          {isMobile && (
            <button onClick={() => setSidebarCollapsed(false)} className="rounded-lg p-2 hover:bg-muted">
              <Menu className="h-5 w-5" />
            </button>
          )}

          {/* Breadcrumb */}
          {!sidebarCollapsed && (
            <Breadcrumb items={breadcrumbs} showHome className="hidden md:flex" />
          )}
          <div className="flex-1" />

          {/* Quick Actions */}
          <div className="flex items-center gap-1">
            {/* Search */}
            <button
              onClick={() => setSearchOpen(true)}
              className="hidden sm:flex items-center gap-2 rounded-lg border border-border px-3 py-1.5 text-sm text-muted-foreground hover:bg-muted transition-colors"
            >
              <Search className="h-4 w-4" />
              <span>جستجو</span>
              <kbd className="rounded border border-border px-1.5 py-0.5 text-[10px]">⌘K</kbd>
            </button>
            <button
              onClick={() => setSearchOpen(true)}
              className="sm:hidden rounded-lg p-2 hover:bg-muted"
            >
              <Search className="h-4 w-4" />
            </button>
          </div>

          <ThemeToggle />

          {/* Notifications */}
          <Link href="/notifications" className="relative rounded-lg p-2 hover:bg-muted transition-colors">
            <Bell className="h-4 w-4" />
            {unreadCount > 0 && (
              <span className="absolute -top-0.5 -right-0.5 h-4 min-w-[16px] rounded-full bg-red-600 text-[10px] font-bold text-white flex items-center justify-center px-1 ring-2 ring-background">
                {unreadCount > 9 ? "9+" : unreadCount}
              </span>
            )}
          </Link>

          {/* Profile Dropdown */}
          <div className="relative">
            <button
              onClick={() => setProfileOpen(!profileOpen)}
              className="flex items-center gap-2 rounded-lg p-1.5 hover:bg-muted transition-colors"
            >
              <Avatar name={user?.full_name} size="sm" />
              <ChevronDown className="h-3 w-3 text-muted-foreground hidden sm:block" />
            </button>
            {profileOpen && (
              <>
                <div className="fixed inset-0 z-10" onClick={() => setProfileOpen(false)} />
                <div className="absolute left-0 top-full z-20 mt-1.5 w-56 rounded-xl border border-border bg-card p-1.5 shadow-xl">
                  <div className="px-3 py-2 border-b border-border mb-1">
                    <p className="text-sm font-medium">{user?.full_name}</p>
                    <p className="text-xs text-muted-foreground">{user?.email}</p>
                  </div>
                  <Link href="/profile" onClick={() => setProfileOpen(false)}
                    className="flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm hover:bg-muted transition-colors">
                    <User className="h-4 w-4 text-muted-foreground" /> پروفایل
                  </Link>
                  <Link href="/settings" onClick={() => setProfileOpen(false)}
                    className="flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm hover:bg-muted transition-colors">
                    <Settings className="h-4 w-4 text-muted-foreground" /> تنظیمات
                  </Link>
                  <Link href="/help" onClick={() => setProfileOpen(false)}
                    className="flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm hover:bg-muted transition-colors">
                    <HelpCircle className="h-4 w-4 text-muted-foreground" /> راهنما
                  </Link>
                  <Separator className="my-1" />
                  <button onClick={logout}
                    className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors">
                    <LogOut className="h-4 w-4" /> خروج
                  </button>
                </div>
              </>
            )}
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto">
          {children}
        </main>
      </div>
    </div>
  );
}
