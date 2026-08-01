"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { productionLineAPI, machineGroupAPI, machineAPI } from "@/lib/api";
import { Factory, Cpu, Gauge, Plus, ArrowLeft } from "lucide-react";

export default function ProductionLinesPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: linesRes } = useQuery({ queryKey: ["prod-lines", factoryId], queryFn: () => productionLineAPI.list().then(r => r.data) });
  const { data: machRes } = useQuery({ queryKey: ["machines", factoryId], queryFn: () => machineAPI.list().then(r => r.data) });
  const lines = Array.isArray(linesRes?.results || linesRes) ? (linesRes?.results || linesRes || []) : [];
  const machines = Array.isArray(machRes?.results || machRes) ? (machRes?.results || machRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Factory className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">خطوط تولید</h1></div>
          <Button onClick={() => {}}><Plus className="h-4 w-4 ml-1" /> خط تولید جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <MetricsCard title="خطوط تولید" value={lines.length} icon={<Factory className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="گروه ماشین‌آلات" value="-" icon={<Cpu className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="ماشین‌آلات" value={machines.length} icon={<Gauge className="h-5 w-5 text-amber-500" />} />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {lines.map((line: any) => (
            <Card key={line.id} className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => router.push(`/factory/${factoryId}/production/lines/${line.id}`)}>
              <CardHeader><CardTitle className="text-lg">{line.name || line.code}</CardTitle></CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">{line.description || "-"}</p>
                <div className="flex items-center gap-2 mt-3">
                  <Badge variant={line.status === "active" ? "success" : "default"}>{line.status_display || line.status || "active"}</Badge>
                  {line.capacity && <span className="text-xs text-muted-foreground">ظرفیت: {line.capacity}</span>}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
