"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { dashboardsAPI, widgetsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { LayoutDashboard, Edit3, Maximize2 } from "lucide-react";

export default function DashboardViewPage() {
  const { id: factoryId, dashboardId } = useParams();
  const { data: dashboard, isLoading } = useQuery({ queryKey: ["dashboard", dashboardId], queryFn: () => dashboardsAPI.detail(dashboardId as string).then((r) => r.data) });
  const { data: widgets } = useQuery({ queryKey: ["widgets", dashboardId], queryFn: () => widgetsAPI.list({ dashboard: dashboardId }).then((r) => r.data) });
  const widgetList = Array.isArray(widgets?.data || widgets) ? (widgets?.data || widgets || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <LayoutDashboard className="h-6 w-6 text-primary" />
            <div><h1 className="text-2xl font-bold">{dashboard?.name || "داشبورد"}</h1><p className="text-sm text-muted-foreground">{dashboard?.description}</p></div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/dashboards/" + dashboardId + "/fullscreen"}><Maximize2 className="h-4 w-4" /></Button>
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/dashboards/" + dashboardId + "/edit"}><Edit3 className="h-4 w-4" /> ویرایش</Button>
          </div>
        </div>
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">{Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton h-48 rounded-xl" />)}</div>
        ) : widgetList.length === 0 ? (
          <div className="text-center py-16 text-muted-foreground"><LayoutDashboard className="h-16 w-16 mx-auto mb-4 opacity-30" /><p>ویجتی وجود ندارد</p></div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {widgetList.map((w: any) => (
              <Card key={w.id}><CardHeader><CardTitle className="text-sm">{w.title || w.type}</CardTitle></CardHeader>
                <CardContent className="flex items-center justify-center h-32 text-muted-foreground"><p className="text-xs">ویجت {w.type}</p></CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
