"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Shield, CheckCircle, XCircle } from "lucide-react";

export default function MonitoringHealthPage() {
  const { id: factoryId } = useParams();
  const { data } = useQuery({ queryKey: ["mon-health-detail", factoryId], queryFn: () => monitoringAPI2.health().then((r) => r.data) });
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Shield className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">سلامت سیستم</h1>
        </div>
        <MetricsCard title="وضعیت کلی" value={data?.status === "healthy" ? "سلامت" : "مشکل"} icon={<Shield className="h-5 w-5" />} />
        <Card><CardContent>
          {data?.services ? Object.entries(data.services).map(([name, info]: [string, any]) => (
            <div key={name} className="flex items-center justify-between py-3 border-b border-border last:border-0">
              <div className="flex items-center gap-2">
                {info.status === "healthy" ? <CheckCircle className="h-4 w-4 text-green-600" /> : <XCircle className="h-4 w-4 text-red-600" />}
                <span className="text-sm">{name}</span>
              </div>
              <span className="text-xs text-muted-foreground">{info.latency_ms}ms | {info.status}</span>
            </div>
          )) : <p className="text-center text-muted-foreground py-8">داده\u200cای موجود نیست</p>}
        </CardContent></Card>
      </div>
    </AppShell>
  );
}
