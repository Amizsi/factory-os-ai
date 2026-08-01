"use client";
import { useState, useMemo } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/auth-store";
import { usePortalStore } from "@/stores/portal-store";
import { useLicenseStore } from "@/stores/license-store";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { Icon } from "@/components/layout/icon-map";
import { Search, Star, LogOut, ArrowLeft, LayoutDashboard, Factory } from "lucide-react";

export function PortalSelectPage() {
  const router = useRouter();
  const { user, logout, selectedFactoryId } = useAuthStore();
  const { getAvailablePortals, selectPortal, toggleFavoritePortal, favoritePortals, recentPortals } = usePortalStore();
  const { daysRemaining, isExpired, isModuleEnabled, isFeatureEnabled } = useLicenseStore();
  const [search, setSearch] = useState("");

  const availablePortals = useMemo(() => {
    const portals = getAvailablePortals().filter((p) => p.key !== "settings");
    if (!search.trim()) return portals;
    return portals.filter((p) =>
      p.name.includes(search) || p.description.includes(search)
    );
  }, [search, getAvailablePortals]);

  const favorites = useMemo(() => availablePortals.filter((p) => favoritePortals.includes(p.id)), [availablePortals, favoritePortals]);

  const handlePortalClick = (portalId: string, href: string) => {
    selectPortal(portalId);
    const resolvedHref = href.replace("[id]", selectedFactoryId || "dev");
    router.push(resolvedHref);
  };

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-br from-background via-background to-primary/5">
      {/* Top bar */}
      <div className="flex items-center justify-between p-4 lg:p-6">
        <div className="flex items-center gap-3">
          <div className="h-8 w-8 rounded-lg bg-primary flex items-center justify-center">
            <Factory className="h-4 w-4 text-white" />
          </div>
          <span className="text-sm font-bold">FactoryOS</span>
        </div>
        <div className="flex items-center gap-4">
          <span className="text-sm text-muted-foreground">
            {user?.full_name}
          </span>
          {isExpired() && (
            <span className="text-xs text-red-500 bg-red-50 dark:bg-red-900/20 px-2 py-1 rounded-full">
              لایسنس منقضی شده
            </span>
          )}
          <span className="text-xs text-muted-foreground">
            {daysRemaining()} روز باقی‌مانده
          </span>
          <button onClick={logout} className="text-xs text-muted-foreground hover:text-foreground flex items-center gap-1">
            <LogOut className="h-3 w-3" /> خروج
          </button>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center p-4">
        <div className="w-full max-w-3xl space-y-6">
          {/* Header */}
          <div className="text-center space-y-2">
            <h1 className="text-3xl font-bold tracking-tight">انتخاب پورتال</h1>
            <p className="text-muted-foreground">
              پورتال مورد نظر خود را انتخاب کنید
            </p>
          </div>

          {/* Search */}
          <div className="relative max-w-md mx-auto">
            <Search className="absolute right-4 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <input
              className="h-12 w-full rounded-2xl border border-border bg-card pr-12 pl-4 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-primary/20"
              placeholder="جستجوی پورتال..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              autoFocus
            />
          </div>

          {/* Favorites */}
          {favorites.length > 0 && !search && (
            <div>
              <div className="flex items-center gap-2 mb-3 px-1">
                <Star className="h-3 w-3 text-amber-500" fill="currentColor" />
                <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">مورد علاقه</span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {favorites.map((p) => (
                  <button
                    key={p.id}
                    onClick={() => handlePortalClick(p.id, p.href)}
                    className="flex flex-col items-center gap-2 rounded-2xl border border-border bg-card p-4 hover:border-primary/40 hover:shadow-md transition-all"
                  >
                    <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center" style={{ backgroundColor: p.color ? `${p.color}15` : undefined }}>
                      <Icon name={p.icon} className="h-5 w-5" style={{ color: p.color }} />
                    </div>
                    <span className="text-xs font-medium">{p.name}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* All Portals Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3">
            {availablePortals.map((p) => (
              <div
                key={p.id}
                onClick={() => handlePortalClick(p.id, p.href)}
                className={cn(
                  "group relative flex flex-col items-center gap-2 rounded-2xl border border-border bg-card p-4 transition-all duration-200 cursor-pointer",
                  "hover:border-primary/40 hover:shadow-md hover:-translate-y-0.5"
                )}
              >
                <button
                  onClick={(e) => { e.stopPropagation(); toggleFavoritePortal(p.id); }}
                  className={cn(
                    "absolute top-2 left-2 p-1 rounded-full transition-opacity",
                    favoritePortals.includes(p.id) ? "opacity-100" : "opacity-0 group-hover:opacity-100 hover:opacity-100"
                  )}
                >
                  <Star className={cn("h-3 w-3", favoritePortals.includes(p.id) ? "text-amber-500 fill-amber-500" : "text-muted-foreground")} />
                </button>
                <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center" style={{ backgroundColor: p.color ? `${p.color}15` : undefined }}>
                  <Icon name={p.icon} className="h-5 w-5" style={{ color: p.color }} />
                </div>
                <span className="text-xs font-medium text-center leading-tight">{p.name}</span>
                <span className="text-[10px] text-muted-foreground text-center leading-tight line-clamp-1">{p.description}</span>
              </div>
            ))}
          </div>

          {availablePortals.length === 0 && (
            <div className="text-center py-12 text-muted-foreground">
              هیچ پورتالی برای نمایش وجود ندارد
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
