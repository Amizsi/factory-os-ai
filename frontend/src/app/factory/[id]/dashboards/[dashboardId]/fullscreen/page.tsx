"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { dashboardsAPI, widgetsAPI } from "@/lib/api";
import { LayoutDashboard } from "lucide-react";

export default function DashboardFullscreenPage() {
  const { dashboardId } = useParams();
  const { data: dashboard } = useQuery({ queryKey: ["dashboard", dashboardId], queryFn: () => dashboardsAPI.detail(dashboardId as string).then((r) => r.data) });
  const { data: widgets } = useQuery({ queryKey: ["widgets", dashboardId], queryFn: () => widgetsAPI.list({ dashboard: dashboardId }).then((r) => r.data) });
  const widgetList = Array.isArray(widgets?.data || widgets) ? (widgets?.data || widgets || []) : [];
  return (
    <div className="h-screen w-screen bg-background overflow-hidden p-6">
      <div className="text-center mb-4"><h1 className="text-3xl font-bold">{dashboard?.name}</h1></div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 h-[calc(100%-4rem)]">
        {widgetList.length === 0 ? (
          <div className="col-span-full flex items-center justify-center text-muted-foreground"><LayoutDashboard className="h-20 w-20 opacity-20" /></div>
        ) : widgetList.map((w: any) => (
          <div key={w.id} className="rounded-xl border border-border bg-card p-4">
            <p className="text-sm font-medium mb-2">{w.title || w.type}</p>
            <div className="h-[80%] flex items-center justify-center text-muted-foreground"><p className="text-xs">ویجت {w.type}</p></div>
          </div>
        ))}
      </div>
    </div>
  );
}
