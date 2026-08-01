"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { analysisAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { BarChart3, Table2, FunctionSquare, Plus, History } from "lucide-react";

export default function AnalysisHubPage() {
  const { id: factoryId } = useParams();
  const { data } = useQuery({ queryKey: ["analyses", factoryId], queryFn: () => analysisAPI.list({ tenant: factoryId }).then((r) => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرکز تحلیل</h1>
          <Button onClick={() => window.location.href = "/factory/" + factoryId + "/analyze/new"}><Plus className="h-4 w-4" /> تحلیل جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="تحلیل\u200cها" value={items.length} icon={<History className="h-5 w-5" />} />
          <MetricsCard title="جدول محوری" value="-" icon={<Table2 className="h-5 w-5" />} />
          <MetricsCard title="نمودار" value="40+" icon={<BarChart3 className="h-5 w-5" />} />
          <MetricsCard title="فرمول\u200cها" value="50+" icon={<FunctionSquare className="h-5 w-5" />} />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            { name: "جدول محوری", icon: Table2, href: "/factory/" + factoryId + "/analyze/pivot" },
            { name: "نمودار", icon: BarChart3, href: "/factory/" + factoryId + "/analyze/chart" },
            { name: "فرمول\u200cنویس", icon: FunctionSquare, href: "/factory/" + factoryId + "/analyze/formula" },
          ].map((item) => {
            const Icon = item.icon;
            return (
              <Card key={item.name} className="cursor-pointer hover:bg-muted/50 transition-colors" onClick={() => window.location.href = item.href}>
                <CardContent className="flex flex-col items-center justify-center py-8">
                  <Icon className="h-12 w-12 text-primary mb-3" />
                  <p className="font-medium">{item.name}</p>
                </CardContent>
              </Card>
            );
          })}
        </div>
        <Card><CardHeader><CardTitle>تحلیل\u200cهای اخیر</CardTitle></CardHeader>
          <CardContent>{items.length === 0 ? <p className="text-center text-muted-foreground py-8">تحلیلی یافت نشد</p> :
            items.slice(0, 10).map((a: any) => (
              <div key={a.id} className="flex items-center justify-between py-2 border-b border-border last:border-0 cursor-pointer hover:bg-muted/30" onClick={() => window.location.href = "/factory/" + factoryId + "/analyze/" + a.id}>
                <span className="text-sm">{a.name}</span>
                <span className="text-xs text-muted-foreground">{a.created_at ? new Date(a.created_at).toLocaleDateString("fa-IR") : ""}</span>
              </div>
            ))
          }</CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
