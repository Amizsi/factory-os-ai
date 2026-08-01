"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { dashboardsAPI, widgetsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { LayoutDashboard, Save, X } from "lucide-react";

export default function DashboardEditPage() {
  const { id: factoryId, dashboardId } = useParams();
  const router = useRouter();
  const { data: dashboard } = useQuery({ queryKey: ["dashboard", dashboardId], queryFn: () => dashboardsAPI.detail(dashboardId as string).then((r) => r.data) });
  const { data: widgets, refetch } = useQuery({ queryKey: ["widgets", dashboardId], queryFn: () => widgetsAPI.list({ dashboard: dashboardId }).then((r) => r.data) });
  const [name, setName] = useState(dashboard?.name || "");
  const [saving, setSaving] = useState(false);
  const widgetList = Array.isArray(widgets?.data || widgets) ? (widgets?.data || widgets || []) : [];
  const handleSave = async () => {
    setSaving(true);
    try { await dashboardsAPI.update(dashboardId as string, { name }); router.push("/factory/" + factoryId + "/dashboards/" + dashboardId); } catch { alert("خطا"); } finally { setSaving(false); }
  };
  const handleRemove = async (id: string) => { try { await widgetsAPI.delete(id); refetch(); } catch {} };
  return (
    <AppShell>
      <div className="max-w-3xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><LayoutDashboard className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ویرایش داشبورد</h1></div>
          <Button onClick={handleSave} disabled={saving}><Save className="h-4 w-4" /> {saving ? "..." : "ذخیره"}</Button>
        </div>
        <Card><CardHeader><CardTitle>تنظیمات</CardTitle></CardHeader>
          <CardContent><Input value={name} onChange={(e) => setName(e.target.value)} /></CardContent>
        </Card>
        <Card><CardHeader><CardTitle>ویجت\u200cها ({widgetList.length})</CardTitle></CardHeader>
          <CardContent><div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {widgetList.map((w: any) => (
              <div key={w.id} className="flex items-center justify-between rounded-lg border border-border p-3">
                <span className="text-sm">{w.title || w.type}</span>
                <Button variant="ghost" size="sm" onClick={() => handleRemove(w.id)}><X className="h-3 w-3 text-red-500" /></Button>
              </div>
            ))}
            {widgetList.length === 0 && <p className="text-muted-foreground text-sm">ویجتی وجود ندارد</p>}
          </div></CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
