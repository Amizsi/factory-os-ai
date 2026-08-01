"use client";
import { useState, useEffect } from "react";
import { useAuthStore } from "@/stores/auth-store";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { Factory, Search, Building2, LogOut, Check } from "lucide-react";

const DEV_FACTORIES = [
  { id: "fact-1", name: "کارخانه فولاد اهواز", location: "اهواز", logo: "🏭", users: 42, status: "active" },
  { id: "fact-2", name: "کارخانه سیمان تهران", location: "تهران", logo: "🏗️", users: 18, status: "active" },
  { id: "fact-3", name: "پتروشیمی بندر امام", location: "بندر امام", logo: "🛢️", users: 85, status: "active" },
  { id: "fact-4", name: "کارخانه خودروسازی", location: "تبریز", logo: "🚗", users: 156, status: "active" },
];

export function FactorySelectPage() {
  const { selectFactory, setAuthStep, setAvailableFactories, logout } = useAuthStore();
  const [selected, setSelected] = useState<string | null>(null);
  const [search, setSearch] = useState("");

  // Set available factories on mount
  useEffect(() => {
    setAvailableFactories(DEV_FACTORIES.map((f) => ({ id: f.id, name: f.name })));
  }, []);

  const filtered = DEV_FACTORIES.filter((f) =>
    f.name.includes(search) || f.location.includes(search)
  );

  const handleConfirm = () => {
    if (selected) {
      selectFactory(selected);
      // After factory selection, check license, then go to portal select
      setAuthStep("portal_select");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-background via-background to-primary/5">
      <Card className="w-full max-w-lg">
        <CardHeader className="text-center pb-2">
          <div className="flex justify-center mb-3">
            <div className="h-12 w-12 rounded-2xl bg-emerald-100 dark:bg-emerald-900/30 flex items-center justify-center">
              <Building2 className="h-6 w-6 text-emerald-600" />
            </div>
          </div>
          <CardTitle className="text-xl">انتخاب کارخانه</CardTitle>
          <CardDescription>
            لطفاً کارخانه مورد نظر خود را انتخاب کنید
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="relative">
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <input
              className="h-10 w-full rounded-xl border border-border bg-background pr-10 pl-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary/30"
              placeholder="جستجوی کارخانه..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div className="space-y-2 max-h-64 overflow-y-auto">
            {filtered.map((f) => (
              <button
                key={f.id}
                onClick={() => setSelected(f.id)}
                className={cn(
                  "flex w-full items-center gap-4 rounded-xl border p-4 text-right transition-all duration-150",
                  selected === f.id
                    ? "border-primary bg-primary/5 shadow-sm"
                    : "border-border hover:border-primary/30 hover:bg-muted/50"
                )}
              >
                <span className="text-2xl">{f.logo}</span>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium">{f.name}</p>
                  <p className="text-xs text-muted-foreground">{f.location} · {f.users} کاربر</p>
                </div>
                {selected === f.id && (
                  <div className="h-6 w-6 rounded-full bg-primary flex items-center justify-center">
                    <Check className="h-3 w-3 text-white" />
                  </div>
                )}
              </button>
            ))}
            {filtered.length === 0 && (
              <p className="text-center text-sm text-muted-foreground py-8">کارخانه‌ای یافت نشد</p>
            )}
          </div>

          <Button onClick={handleConfirm} disabled={!selected} className="w-full h-12 text-base">
            ورود به کارخانه
          </Button>

          <div className="text-center">
            <button onClick={logout} className="text-xs text-muted-foreground hover:text-foreground transition-colors">
              خروج از حساب کاربری
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
