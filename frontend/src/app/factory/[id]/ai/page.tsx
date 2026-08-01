"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Button } from "@/components/ui/button";
import { aiAnalyticsAPI } from "@/lib/api";
import { Brain, BarChart3, MessageSquare, Target, TrendingUp, Activity, ArrowLeft } from "lucide-react";
import { AIFloatingButton } from "@/components/ai/ai-floating-button";

export default function AIDashboardPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: analysesRes } = useQuery({ queryKey: ["ai-analyses", factoryId], queryFn: () => aiAnalyticsAPI.list().then(r => r.data) });
  const analyses = Array.isArray(analysesRes?.results || analysesRes) ? (analysesRes?.results || analysesRes || []) : [];

  return (
    <AppShell>
      <AIFloatingButton />
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Brain className="h-6 w-6 text-violet-500" /><h1 className="text-2xl font-bold">مرکز هوش مصنوعی</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/ai/providers`)}><Activity className="h-4 w-4 ml-1" /> ارائه‌دهندگان</Button>
            <Button onClick={() => router.push(`/factory/${factoryId}/ai/analytics`)}><BarChart3 className="h-4 w-4 ml-1" /> تحلیل جدید</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="تحلیل امروز" value={analyses.length} icon={<Brain className="h-5 w-5 text-violet-500" />} />
          <MetricsCard title="ارائه‌دهنده فعال" value="-" icon={<Activity className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="مدل پیش‌بینی" value="-" icon={<Target className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="نرخ موفقیت" value="۹۸٪" icon={<TrendingUp className="h-5 w-5 text-amber-500" />} />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/analytics`)}>
            <CardContent className="pt-6 text-center"><BarChart3 className="h-8 w-8 mx-auto text-blue-500" /><p className="font-bold mt-2">تحلیل داده</p><p className="text-xs text-muted-foreground">تحلیل داخلی و هوشمند</p></CardContent>
          </Card>
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/copilot`)}>
            <CardContent className="pt-6 text-center"><MessageSquare className="h-8 w-8 mx-auto text-violet-500" /><p className="font-bold mt-2">Copilot</p><p className="text-xs text-muted-foreground">دستیار هوشمند</p></CardContent>
          </Card>
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/predictions`)}>
            <CardContent className="pt-6 text-center"><Target className="h-8 w-8 mx-auto text-green-500" /><p className="font-bold mt-2">پیش‌بینی</p><p className="text-xs text-muted-foreground">مدل‌های پیش‌بینی</p></CardContent>
          </Card>
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/export`)}>
            <CardContent className="pt-6 text-center"><Activity className="h-8 w-8 mx-auto text-amber-500" /><p className="font-bold mt-2">خروجی</p><p className="text-xs text-muted-foreground">Export Center</p></CardContent>
          </Card>
        </div>
        <Card>
          <CardHeader><CardTitle>تحلیل‌های اخیر</CardTitle></CardHeader>
          <CardContent>
            {analyses.length === 0 ? <p className="text-muted-foreground">هیچ تحلیلی انجام نشده</p> : (
              <div className="space-y-2">{analyses.slice(0, 10).map((a: any) => (
                <div key={a.id} className="flex items-center justify-between p-3 border rounded-lg hover:bg-muted/50 cursor-pointer" onClick={() => router.push(`/factory/${factoryId}/ai/analytics/${a.id}`)}>
                  <div className="flex items-center gap-3"><BarChart3 className="h-5 w-5 text-blue-500" /><div><p className="font-medium">{a.operation_display || a.operation}</p><p className="text-xs text-muted-foreground">{a.data_source || ""}</p></div></div>
                  <span className="text-xs text-muted-foreground">{a.created_at ? new Date(a.created_at).toLocaleString("fa-IR") : ""}</span>
                </div>
              ))}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
