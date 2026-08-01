"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Gauge, Activity, Clock, Zap } from "lucide-react";

export default function MonitoringPerformancePage() {
  const { id: factoryId } = useParams();
  const { data } = useQuery({ queryKey: ["mon-perf", factoryId], queryFn: () => monitoringAPI2.performance().then((r) => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const avgLatency = items.reduce((s: number, i: any) => s + (i.latency_ms || 0), 0) / (items.length || 1);
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Gauge className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">عملکرد</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="Avg Latency" value={avgLatency.toFixed(1) + "ms"} icon={<Clock className="h-5 w-5" />} />
          <MetricsCard title="نمونه\u200cها" value={items.length} icon={<Activity className="h-5 w-5" />} />
          <MetricsCard title="Uptime" value="99.9%" icon={<Zap className="h-5 w-5" />} />
          <MetricsCard title="Requests/s" value="-" icon={<Gauge className="h-5 w-5" />} />
        </div>
        <Card><CardHeader><CardTitle>داده\u200cهای عملکرد</CardTitle></CardHeader>
          <CardContent className="text-sm text-muted-foreground">
            {items.length === 0 ? <p className="text-center py-8">داده\u200cای موجود نیست</p> :
              items.slice(0, 20).map((m: any, i: number) => (
                <div key={i} className="flex justify-between py-1 border-b border-border last:border-0">
                  <span>{m.name || "معیار " + (i + 1)}</span><span>{m.latency_ms || m.value || "-"}ms</span>
                </div>
              ))
            }
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
