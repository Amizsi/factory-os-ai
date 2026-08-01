"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ruleDefinitionAPI, ruleExecutionLogAPI } from "@/lib/api";
import { Brain, Plus, ToggleLeft, Play, List, AlertTriangle, CheckCircle } from "lucide-react";

export default function RulesPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: ruleRes } = useQuery({ queryKey: ["rules", factoryId], queryFn: () => ruleDefinitionAPI.list().then(r => r.data) });
  const { data: logRes } = useQuery({ queryKey: ["rule-logs", factoryId], queryFn: () => ruleExecutionLogAPI.list({ limit: 20 }).then(r => r.data) });
  const rules = Array.isArray(ruleRes?.results || ruleRes) ? (ruleRes?.results || ruleRes || []) : [];
  const logs = Array.isArray(logRes?.results || logRes) ? (logRes?.results || logRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Brain className="h-6 w-6 text-purple-500" /><h1 className="text-2xl font-bold">موتور قوانین</h1></div>
          <Button onClick={() => router.push(`/factory/${factoryId}/rules/builder`)}><Plus className="h-4 w-4 ml-1" /> قانون جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <MetricsCard title="قوانین فعال" value={rules.filter((r: any) => r.is_active !== false).length} icon={<CheckCircle className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="اجراهای امروز" value={logs.length} icon={<Play className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="قوانین غیرفعال" value={rules.filter((r: any) => r.is_active === false).length} icon={<ToggleLeft className="h-5 w-5 text-gray-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>قوانین</CardTitle></CardHeader>
            <CardContent>
              {rules.length === 0 ? <p className="text-muted-foreground">هیچ قانونی تعریف نشده</p> : (
                <div className="space-y-2">{rules.map((r: any) => (
                  <div key={r.id} className="flex items-center justify-between p-3 border rounded-lg cursor-pointer hover:bg-muted/50 transition-colors" onClick={() => router.push(`/factory/${factoryId}/rules/${r.id}`)}>
                    <div><p className="font-medium">{r.name}</p><p className="text-xs text-muted-foreground">{r.trigger_type || r.category || ""}</p></div>
                    <div className="flex items-center gap-2">
                      <Badge variant={r.is_active !== false ? "success" : "default"}>{r.is_active !== false ? "فعال" : "غیرفعال"}</Badge>
                      <span className="text-xs text-muted-foreground">اولویت: {r.priority || "-"}</span>
                    </div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>تاریخچه اجرا</CardTitle></CardHeader>
            <CardContent>
              {logs.length === 0 ? <p className="text-muted-foreground">هیچ اجرایی ثبت نشده</p> : (
                <div className="space-y-2">{logs.slice(0, 15).map((l: any) => (
                  <div key={l.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div><p className="text-sm">{l.rule_name || l.rule || "-"}</p><p className="text-xs text-muted-foreground">{l.result || l.status || ""}</p></div>
                    <span className="text-xs text-muted-foreground">{l.executed_at ? new Date(l.executed_at).toLocaleString("fa-IR") : ""}</span>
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
