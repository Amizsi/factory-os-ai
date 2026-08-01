"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { kpiDefinitionAPI, scoreDefinitionAPI, scoreRecordAPI } from "@/lib/api";
import { BarChart3, Trophy, Star, TrendingUp, Activity, Target, Plus, Medal } from "lucide-react";

export default function KPIPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: kpiRes } = useQuery({ queryKey: ["kpi-defs", factoryId], queryFn: () => kpiDefinitionAPI.list().then(r => r.data) });
  const { data: scoreRes } = useQuery({ queryKey: ["score-defs", factoryId], queryFn: () => scoreDefinitionAPI.list().then(r => r.data) });
  const { data: leaderRes } = useQuery({ queryKey: ["kpi-leader", factoryId], queryFn: () => scoreRecordAPI.leaderboard().then(r => r.data) });
  const kpis = Array.isArray(kpiRes?.results || kpiRes) ? (kpiRes?.results || kpiRes || []) : [];
  const scores = Array.isArray(scoreRes?.results || scoreRes) ? (scoreRes?.results || scoreRes || []) : [];
  const leaderboard = Array.isArray(leaderRes?.results || leaderRes) ? (leaderRes?.results || leaderRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><BarChart3 className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">KPI & ارزیابی</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/kpi/leaderboard`)}><Medal className="h-4 w-4 ml-1" /> رتبه‌بندی</Button>
            <Button><Plus className="h-4 w-4 ml-1" /> KPI جدید</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="KPIهای تعریف شده" value={kpis.length} icon={<Target className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="فرمول‌های امتیاز" value={scores.length} icon={<Star className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="رکوردهای ثبت شده" value="-" icon={<Activity className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="چرخه ارزیابی" value="-" icon={<TrendingUp className="h-5 w-5 text-purple-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>KPIها</CardTitle></CardHeader>
            <CardContent>
              {kpis.length === 0 ? <p className="text-muted-foreground">هیچ KPIای تعریف نشده</p> : (
                <div className="space-y-2">{kpis.map((k: any) => (
                  <div key={k.id} className="flex items-center justify-between p-3 border rounded-lg cursor-pointer hover:bg-muted/50" onClick={() => router.push(`/factory/${factoryId}/kpi/${k.id}`)}>
                    <div><p className="font-medium">{k.name}</p><p className="text-xs text-muted-foreground">{k.category || k.code || ""}</p></div>
                    <div className="flex items-center gap-2"><Badge variant={k.is_active ? "success" : "default"}>{k.is_active ? "فعال" : "غیرفعال"}</Badge><span className="text-sm font-bold">{k.current_value ?? ""}</span></div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>جدول رتبه‌بندی</CardTitle></CardHeader>
            <CardContent>
              {leaderboard.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
                <div className="space-y-2">{leaderboard.slice(0, 10).map((r: any, i: number) => (
                  <div key={r.id || i} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div className="flex items-center gap-2">
                      <span className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${i < 3 ? "bg-amber-100 text-amber-700" : "bg-muted text-muted-foreground"}`}>{i + 1}</span>
                      <span className="text-sm">{r.employee_name || r.name || "-"}</span>
                    </div>
                    <span className="text-sm font-bold">{r.total_score ?? r.score ?? "-"}</span>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
