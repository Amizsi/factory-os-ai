"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { kpiDefinitionAPI, kpiRecordAPI } from "@/lib/api";
import { BarChart3, ArrowLeft, Target, TrendingUp, Activity, Edit3, Play } from "lucide-react";

export default function KPIDetailPage() {
  const { id: factoryId, kpiId } = useParams();
  const router = useRouter();
  const { data: kpi } = useQuery({ queryKey: ["kpi", kpiId], queryFn: () => kpiDefinitionAPI.get(kpiId as string).then(r => r.data) });
  const { data: recRes } = useQuery({ queryKey: ["kpi-records", kpiId], queryFn: () => kpiRecordAPI.list({ kpi_definition: kpiId }).then(r => r.data) });
  if (!kpi) return <AppShell><div className="p-6">در حال بارگذاری...</div></AppShell>;
  const records = Array.isArray(recRes?.results || recRes) ? (recRes?.results || recRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
            <Target className="h-6 w-6 text-blue-500" />
            <h1 className="text-2xl font-bold">{kpi.name}</h1>
            <Badge variant={kpi.is_active ? "success" : "default"}>{kpi.is_active ? "فعال" : "غیرفعال"}</Badge>
          </div>
          <div className="flex gap-2">
            <Button variant="outline"><Edit3 className="h-4 w-4 ml-1" /> ویرایش</Button>
            <Button><Play className="h-4 w-4 ml-1" /> محاسبه</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card><CardContent className="pt-4 text-center"><BarChart3 className="h-6 w-6 mx-auto text-blue-500" /><p className="text-2xl font-bold mt-2">{kpi.current_value ?? "-"}</p><p className="text-xs text-muted-foreground">مقدار فعلی</p></CardContent></Card>
          <Card><CardContent className="pt-4 text-center"><TrendingUp className="h-6 w-6 mx-auto text-green-500" /><p className="text-2xl font-bold mt-2">{kpi.target_value ?? kpi.target ?? "-"}</p><p className="text-xs text-muted-foreground">هدف</p></CardContent></Card>
          <Card><CardContent className="pt-4 text-center"><Activity className="h-6 w-6 mx-auto text-amber-500" /><p className="text-2xl font-bold mt-2">{kpi.unit || "-"}</p><p className="text-xs text-muted-foreground">واحد</p></CardContent></Card>
          <Card><CardContent className="pt-4 text-center"><Target className="h-6 w-6 mx-auto text-purple-500" /><p className="text-2xl font-bold mt-2">{kpi.category || "-"}</p><p className="text-xs text-muted-foreground">دسته‌بندی</p></CardContent></Card>
        </div>
        <Card>
          <CardHeader><CardTitle>فرمول</CardTitle></CardHeader>
          <CardContent>
            {kpi.formula ? <pre className="bg-muted p-3 rounded-lg text-sm font-mono">{typeof kpi.formula === "string" ? kpi.formula : JSON.stringify(kpi.formula, null, 2)}</pre> : <p className="text-muted-foreground">فرمولی تعریف نشده</p>}
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>تاریخچه مقادیر</CardTitle></CardHeader>
          <CardContent>
            {records.length === 0 ? <p className="text-muted-foreground">داده‌ای ثبت نشده</p> : (
              <div className="space-y-2">{records.map((r: any) => (
                <div key={r.id} className="flex items-center justify-between p-2 border-b last:border-0">
                  <span className="text-sm">{r.value ?? "-"}</span>
                  <span className="text-xs text-muted-foreground">{r.recorded_at || r.timestamp ? new Date(r.recorded_at || r.timestamp).toLocaleString("fa-IR") : ""}</span>
                </div>
              ))}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
