"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Heart, Activity, Cpu } from "lucide-react";

export default function MonitoringLivePage() {
  const { id: factoryId } = useParams();
  const { data: live } = useQuery({ queryKey: ["mon-live", factoryId], queryFn: () => monitoringAPI2.live().then((r) => r.data), refetchInterval: 10000 });
  const items = Array.isArray(live?.data || live) ? (live?.data || live || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Heart className="h-6 w-6 text-red-500 animate-pulse" /><h1 className="text-2xl font-bold">مانیتورینگ زنده</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.length === 0 ? (
            <div className="col-span-full flex items-center justify-center h-48 text-muted-foreground">
              <div className="text-center"><Activity className="h-16 w-16 mx-auto mb-3 opacity-30" /><p>در انتظار داده\u200cهای زنده...</p><p className="text-xs">(پس از اتصال WebSocket)</p></div>
            </div>
          ) : items.map((m: any) => (
            <Card key={m.id}><CardHeader><CardTitle className="text-sm">{m.name}</CardTitle></CardHeader>
              <CardContent><div className="flex items-center gap-2"><span className={"h-3 w-3 rounded-full " + (m.is_active ? "bg-green-500" : "bg-red-500")} /><span className="text-lg font-bold font-mono">{m.value ?? "-"}</span></div></CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
