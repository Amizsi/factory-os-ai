"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { predictionModelAPI } from "@/lib/api";
import { TrendingUp, Target, Plus, ArrowLeft, BarChart3, Activity } from "lucide-react";

export default function PredictionsPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: modelsRes } = useQuery({ queryKey: ["pred-models", factoryId], queryFn: () => predictionModelAPI.list().then(r => r.data) });
  const models = Array.isArray(modelsRes?.results || modelsRes) ? (modelsRes?.results || modelsRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><TrendingUp className="h-6 w-6 text-green-500" /><h1 className="text-2xl font-bold">پیش‌بینی‌ها</h1></div>
          <Button><Plus className="h-4 w-4 ml-1" /> مدل جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <MetricsCard title="مدل‌های فعال" value={models.filter((m: any) => m.is_active).length} icon={<Target className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="دقت متوسط" value={models.length > 0 ? `${(models.reduce((a: number, m: any) => a + Number(m.accuracy || 0), 0) / models.length * 100).toFixed(1)}%` : "-"} icon={<Activity className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="کل مدل‌ها" value={models.length} icon={<BarChart3 className="h-5 w-5 text-amber-500" />} />
        </div>
        <div className="grid gap-4">
          {models.length === 0 ? <p className="text-muted-foreground">هیچ مدلی تعریف نشده</p> : models.map((m: any) => (
            <Card key={m.id}>
              <CardContent className="flex items-center justify-between p-4">
                <div><p className="font-bold">{m.name}</p><p className="text-xs text-muted-foreground">{m.model_type} • {m.algorithm || "-"} • هدف: {m.target_metric || "-"}</p></div>
                <div className="flex items-center gap-3">
                  {m.accuracy && <span className="text-sm font-bold text-green-600">{(Number(m.accuracy) * 100).toFixed(1)}%</span>}
                  <Badge variant={m.is_active ? "success" : "default"}>{m.is_active ? "فعال" : "غیرفعال"}</Badge>
                  <Button variant="outline" size="sm" onClick={() => predictionModelAPI.train(m.id)}>آموزش</Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
