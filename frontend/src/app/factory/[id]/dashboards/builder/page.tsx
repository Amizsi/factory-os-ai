"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { dashboardsAPI, widgetsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { LayoutDashboard, Plus, Save, X } from "lucide-react";

const widgetTypes = [
  { type: "chart", label: "نمودار", color: "bg-blue-500" },
  { type: "metric", label: "متریك", color: "bg-green-500" },
  { type: "table", label: "جدول", color: "bg-purple-500" },
  { type: "alarm", label: "آلارم", color: "bg-red-500" },
  { type: "gauge", label: "عقربه\u200cای", color: "bg-amber-500" },
  { type: "text", label: "متن", color: "bg-gray-500" },
  { type: "pie", label: "دایره\u200cای", color: "bg-pink-500" },
  { type: "progress", label: "پیشرفت", color: "bg-lime-500" },
  { type: "status", label: "وضعیت", color: "bg-neutral-500" },
];

export default function DashboardBuilderPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [widgets, setWidgets] = useState<any[]>([]);
  const [saving, setSaving] = useState(false);
  const addWidget = (type: string) => {
    setWidgets([...widgets, { id: Math.random().toString(36).substring(2, 9), type, title: type, position: { x: 0, y: widgets.length, w: 4, h: 3 } }]);
  };
  const removeWidget = (id: string) => setWidgets(widgets.filter((w) => w.id !== id));
  const handleSave = async () => {
    if (!name) return alert("نام داشبورد را وارد کنید");
    setSaving(true);
    try {
      const { data: dashboard } = await dashboardsAPI.create({ name, description, config: { widgets }, tenant: factoryId });
      for (const w of widgets) await widgetsAPI.create({ dashboard: dashboard.id, type: w.type, title: w.title, config: {}, position: w.position });
      router.push("/factory/" + factoryId + "/dashboards/" + dashboard.id);
    } catch { alert("خطا"); } finally { setSaving(false); }
  };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><LayoutDashboard className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ساخت داشبورد</h1></div>
          <Button onClick={handleSave} disabled={saving}><Save className="h-4 w-4" /> {saving ? "..." : "ذخیره"}</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-1 space-y-3">
            <Card><CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
              <CardContent className="space-y-3">
                <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="نام داشبورد" />
                <Input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="توضیحات..." />
              </CardContent>
            </Card>
            <Card><CardHeader><CardTitle>ویجت\u200cها</CardTitle></CardHeader>
              <CardContent><div className="grid grid-cols-2 gap-2">
                {widgetTypes.map((wt) => (
                  <button key={wt.type} onClick={() => addWidget(wt.type)}
                    className="flex items-center gap-1.5 rounded-lg border border-border px-2 py-1.5 text-xs hover:bg-muted">
                    <div className={"h-2 w-2 rounded-full " + wt.color} />{wt.label}
                  </button>
                ))}
              </div></CardContent>
            </Card>
          </div>
          <div className="lg:col-span-3">
            <div className="min-h-[400px] rounded-xl border-2 border-dashed border-border p-4">
              {widgets.length === 0 ? (
                <div className="flex items-center justify-center h-64 text-muted-foreground">
                  <div className="text-center"><LayoutDashboard className="h-16 w-16 mx-auto mb-3 opacity-30" /><p>ویجت\u200cها را از منوی سمت راست انتخاب کنید</p></div>
                </div>
              ) : (
                <div className="grid grid-cols-12 gap-4">
                  {widgets.map((w) => (
                    <div key={w.id} className="col-span-4 rounded-xl border border-border bg-card p-4 relative group">
                      <button onClick={() => removeWidget(w.id)} className="absolute -top-2 -right-2 h-6 w-6 rounded-full bg-red-500 text-white flex items-center justify-center opacity-0 group-hover:opacity-100"><X className="h-3 w-3" /></button>
                      <p className="text-sm font-medium">{w.title}</p>
                      <p className="text-xs text-muted-foreground mt-1">ویجت {w.type}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
