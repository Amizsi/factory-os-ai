"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { dashboardsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { LayoutDashboard, Plus, Copy, Eye } from "lucide-react";

export default function DashboardsListPage() {
  const { id: factoryId } = useParams();
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["dashboards", factoryId],
    queryFn: () => dashboardsAPI.list({ tenant: factoryId }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const handleDuplicate = async (did: string) => { try { await dashboardsAPI.duplicate(did); refetch(); } catch {} };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">داشبوردها</h1>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/dashboards/templates"}>قالب\u200cها</Button>
            <Button onClick={() => window.location.href = "/factory/" + factoryId + "/dashboards/builder"}><Plus className="h-4 w-4" /> جدید</Button>
          </div>
        </div>
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">{Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton h-40 rounded-xl" />)}</div>
        ) : items.length === 0 ? (
          <div className="text-center py-16 text-muted-foreground"><LayoutDashboard className="h-16 w-16 mx-auto mb-4 opacity-30" /><p>داشبوردی یافت نشد</p></div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {items.map((d: any) => (
              <Card key={d.id} className="cursor-pointer hover:bg-muted/50" onClick={() => window.location.href = "/factory/" + factoryId + "/dashboards/" + d.id}>
                <CardHeader className="flex flex-row items-center justify-between">
                  <div className="flex items-center gap-2"><LayoutDashboard className="h-5 w-5 text-primary" /><CardTitle className="text-base">{d.name}</CardTitle></div>
                  <StatusBadge status={d.status} />
                </CardHeader>
                <CardContent className="space-y-2">
                  <p className="text-xs text-muted-foreground">{d.description || "-"}</p>
                  <div className="flex justify-between text-sm"><span>{d.widget_count || 0} ویجت</span><span>نسخه {d.version || 1}</span></div>
                  <div className="flex gap-2 pt-2">
                    <Button size="sm" variant="ghost" onClick={(e) => { e.stopPropagation(); window.location.href = "/factory/" + factoryId + "/dashboards/" + d.id; }}><Eye className="h-3 w-3" /></Button>
                    <Button size="sm" variant="ghost" onClick={(e) => { e.stopPropagation(); handleDuplicate(d.id); }}><Copy className="h-3 w-3" /></Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
