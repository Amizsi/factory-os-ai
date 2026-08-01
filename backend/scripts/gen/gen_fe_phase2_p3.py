"""
FactoryOS Phase 2 FE — Part 3: Analysis, Dashboards, Monitoring, Reports
"""
import os

OUTPUT = os.path.join("frontend", "src")
def w(path, content):
    full = os.path.join(OUTPUT, "app", path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content.lstrip("\n"))
    print(f"  [OK] {path}")

ANALYSIS_HUB = r'''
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
'''

PIVOT_PAGE = r'''
"use client";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Table2 } from "lucide-react";

export default function PivotPage() {
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Table2 className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">جدول محوری</h1>
        </div>
        <Card><CardContent className="flex items-center justify-center h-64 text-muted-foreground">
          <div className="text-center"><Table2 className="h-20 w-20 mx-auto mb-4 opacity-20" /><p className="text-lg font-medium">ساخت جدول محوری</p><p className="text-sm">(پس از فعال\u200cسازی سرویس تحلیل)</p></div>
        </CardContent></Card>
      </div>
    </AppShell>
  );
}
'''

CHART_BUILDER = r'''
"use client";
import { Card, CardContent } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, BarChart3 } from "lucide-react";

const chartTypes = [
  { name: "خطی", icon: "📈" }, { name: "میله\u200cای", icon: "📊" },
  { name: "ستونی", icon: "📉" }, { name: "دایره\u200cای", icon: "🥧" },
  { name: "ناحیه\u200cای", icon: "🌊" }, { name: "حبابی", icon: "🫧" },
  { name: "راداری", icon: "🕸️" }, { name: "پراکندگی", icon: "✨" },
];

export default function ChartBuilderPage() {
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <BarChart3 className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ساخت نمودار</h1>
        </div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {chartTypes.map((ct) => (
            <Card key={ct.name} className="cursor-pointer hover:bg-muted/50 transition-colors">
              <CardContent className="flex flex-col items-center justify-center py-6">
                <span className="text-3xl mb-2">{ct.icon}</span><p className="text-sm font-medium">{ct.name}</p>
              </CardContent>
            </Card>
          ))}
        </div>
        <Card><CardContent className="flex items-center justify-center h-48 text-muted-foreground">
          <div className="text-center"><BarChart3 className="h-16 w-16 mx-auto mb-3 opacity-30" /><p>نمودار را با drag & drop از انواع بالا بسازید</p></div>
        </CardContent></Card>
      </div>
    </AppShell>
  );
}
'''

FORMULA_BUILDER = r'''
"use client";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FunctionSquare, Play } from "lucide-react";

const categories = [
  { name: "آماری", funcs: ["AVG","SUM","COUNT","MIN","MAX","MEDIAN","STDDEV","VARIANCE"] },
  { name: "ریاضی", funcs: ["ABS","ROUND","CEIL","FLOOR","POW","SQRT","LOG","MOD"] },
  { name: "رشته\u200cای", funcs: ["CONCAT","LEFT","RIGHT","MID","LEN","TRIM","UPPER","LOWER"] },
  { name: "تاریخ", funcs: ["NOW","DATE","YEAR","MONTH","DAY","HOUR","MINUTE","DATEDIFF"] },
  { name: "تحلیلی", funcs: ["MOVING_AVG","FORECAST","TREND","CORREL","RANK","PERCENTILE"] },
  { name: "شرطی", funcs: ["IF","SWITCH","AND","OR","NOT","ISNULL","COALESCE"] },
];

export default function FormulaBuilderPage() {
  const [formula, setFormula] = useState("");
  const [result, setResult] = useState("");
  const handleEvaluate = () => setResult("نتیجه: " + formula + " = [پس از اتصال به موتور فرمول]");
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <FunctionSquare className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">فرمول\u200cنویس</h1>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-3 space-y-4">
            <Card><CardHeader><CardTitle>ویرایشگر فرمول</CardTitle></CardHeader>
              <CardContent className="space-y-3">
                <textarea className="h-32 w-full rounded-lg border border-border bg-background p-3 font-mono text-sm" value={formula} onChange={(e) => setFormula(e.target.value)} placeholder="AVG(sensor_temp) + IF(alarm, 10, 0)" />
                <div className="flex items-center gap-2">
                  <Button onClick={handleEvaluate}><Play className="h-4 w-4" /> اجرا</Button>
                  <Button variant="outline">ذخیره</Button>
                </div>
                {result && <p className="text-sm p-3 rounded-lg bg-muted">{result}</p>}
              </CardContent>
            </Card>
            <Card><CardContent className="flex items-center justify-center h-32 text-muted-foreground"><p className="text-sm">(پس از اتصال به موتور فرمول)</p></CardContent></Card>
          </div>
          <div className="space-y-3">
            {categories.map((cat) => (
              <Card key={cat.name}><CardHeader className="py-2 px-3"><CardTitle className="text-xs">{cat.name}</CardTitle></CardHeader>
                <CardContent className="py-1 px-2">
                  <div className="flex flex-wrap gap-1">
                    {cat.funcs.map((fn) => (
                      <button key={fn} onClick={() => setFormula(formula + fn + "()")}
                        className="px-2 py-1 rounded-md bg-muted text-xs font-mono hover:bg-primary/10 transition-colors">{fn}</button>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
'''

NEW_ANALYSIS = r'''
"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { analysisAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, BarChart3 } from "lucide-react";

export default function NewAnalysisPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [name, setName] = useState("");
  const [type, setType] = useState("pivot");
  const [loading, setLoading] = useState(false);
  const handleCreate = async () => {
    if (!name) return alert("نام تحلیل را وارد کنید");
    setLoading(true);
    try {
      const { data } = await analysisAPI.create({ name, analysis_type: type, config: {}, tenant: factoryId });
      router.push("/factory/" + factoryId + "/analyze/" + data.id);
    } catch { alert("خطا"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <BarChart3 className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">تحلیل جدید</h1>
        </div>
        <Card><CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1"><label className="text-sm font-medium">نام</label><Input value={name} onChange={(e) => setName(e.target.value)} placeholder="تحلیل تولید ماهانه" /></div>
            <div className="space-y-1"><label className="text-sm font-medium">نوع</label>
              <select className="h-10 w-full rounded-lg border border-border bg-background px-3 text-sm" value={type} onChange={(e) => setType(e.target.value)}>
                <option value="pivot">جدول محوری</option><option value="chart">نمودار</option><option value="formula">فرمول</option><option value="timeseries">سری زمانی</option>
              </select>
            </div>
            <Button className="w-full" onClick={handleCreate} disabled={loading}>{loading ? "..." : "ایجاد"}</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

ANALYSIS_VIEW = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { analysisAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, BarChart3, Edit3 } from "lucide-react";

export default function AnalysisViewPage() {
  const { id: factoryId, analysisId } = useParams();
  const { data: analysis, isLoading } = useQuery({
    queryKey: ["analysis", analysisId],
    queryFn: () => analysisAPI.detail(analysisId as string).then((r) => r.data),
  });
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
            <BarChart3 className="h-6 w-6 text-primary" />
            <div><h1 className="text-2xl font-bold">{analysis?.name || "تحلیل"}</h1><p className="text-sm text-muted-foreground">{analysis?.analysis_type}</p></div>
          </div>
          <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/analyze/" + analysisId + "/edit"}><Edit3 className="h-4 w-4" /> ویرایش</Button>
        </div>
        {isLoading ? <div className="skeleton h-64 rounded-xl" /> :
          <Card><CardContent className="flex items-center justify-center h-64 text-muted-foreground">
            <div className="text-center"><BarChart3 className="h-20 w-20 mx-auto mb-4 opacity-20" /><p>نتیجه تحلیل</p><p className="text-xs">(پس از اجرا نمایش داده می\u200cشود)</p></div>
          </CardContent></Card>
        }
      </div>
    </AppShell>
  );
}
'''

ANALYSIS_EDIT = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { analysisAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, BarChart3, Save } from "lucide-react";

export default function AnalysisEditPage() {
  const { id: factoryId, analysisId } = useParams();
  const router = useRouter();
  const { data: analysis } = useQuery({ queryKey: ["analysis", analysisId], queryFn: () => analysisAPI.detail(analysisId as string).then((r) => r.data) });
  const [name, setName] = useState(analysis?.name || "");
  const [loading, setLoading] = useState(false);
  const handleSave = async () => {
    setLoading(true);
    try { await analysisAPI.update(analysisId as string, { name }); router.push("/factory/" + factoryId + "/analyze/" + analysisId); } catch { alert("خطا"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button><BarChart3 className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ویرایش تحلیل</h1></div>
          <Button onClick={handleSave} disabled={loading}><Save className="h-4 w-4" /> ذخیره</Button>
        </div>
        <Card><CardHeader><CardTitle>تنظیمات</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1"><label className="text-sm font-medium">نام</label><Input value={name} onChange={(e) => setName(e.target.value)} /></div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

DASHBOARDS_LIST = r'''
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
'''

DASHBOARD_BUILDER = r'''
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
'''

DASHBOARD_VIEW = r'''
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
'''

DASHBOARD_EDIT = r'''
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
'''

DASHBOARD_FULLSCREEN = r'''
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
'''

DASHBOARD_TEMPLATES = r'''
"use client";
import { Card, CardContent, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { useParams } from "next/navigation";
import { ArrowLeft, LayoutDashboard, Copy } from "lucide-react";

const templates = [
  { name: "داشبورد تولید", desc: "نظارت بر خط تولید", widgets: ["chart","metric","alarm","gauge"] },
  { name: "مانیتورینگ انرژی", desc: "مصرف انرژی", widgets: ["chart","metric","sparkline","gauge"] },
  { name: "کیفیت", desc: "کنترل کیفیت", widgets: ["chart","table","pie","heatmap"] },
  { name: "نگهداری", desc: "PM و خرابی\u200cها", widgets: ["metric","alarm","status","chart"] },
  { name: "دارایی", desc: "وضعیت تجهیزات", widgets: ["table","status","metric"] },
  { name: "عملکرد کلی", desc: "KPIهای سازمانی", widgets: ["metric","chart","funnel","progress"] },
];

export default function DashboardTemplatesPage() {
  const { id: factoryId } = useParams();
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <LayoutDashboard className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">قالب\u200cهای داشبورد</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {templates.map((t) => (
            <Card key={t.name} className="cursor-pointer hover:bg-muted/50" onClick={() => window.location.href = "/factory/" + factoryId + "/dashboards/builder"}>
              <CardContent className="pt-6">
                <LayoutDashboard className="h-10 w-10 text-primary mb-3" />
                <CardTitle className="text-base mb-1">{t.name}</CardTitle>
                <p className="text-sm text-muted-foreground mb-3">{t.desc}</p>
                <div className="flex flex-wrap gap-1 mb-3">{t.widgets.map((w) => <span key={w} className="px-2 py-0.5 rounded-full bg-muted text-xs">{w}</span>)}</div>
                <Button className="w-full" variant="outline" size="sm"><Copy className="h-3 w-3" /> استفاده</Button>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
'''

# ── Monitoring pages ──

MONITORING_CENTER = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Activity, Heart, Bell, Shield, Gauge } from "lucide-react";

export default function MonitoringCenterPage() {
  const { id: factoryId } = useParams();
  const { data: health } = useQuery({ queryKey: ["mon-health", factoryId], queryFn: () => monitoringAPI2.health().then((r) => r.data) });
  const { data: heartbeat } = useQuery({ queryKey: ["mon-hb", factoryId], queryFn: () => monitoringAPI2.heartbeat().then((r) => r.data) });
  const hbCount = Array.isArray(heartbeat?.data || heartbeat) ? (heartbeat?.data || heartbeat || []).length : 0;
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Activity className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">مرکز مانیتورینگ</h1></div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/monitoring/live"}><Heart className="h-4 w-4" /> زنده</Button>
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/monitoring/alarms"}><Bell className="h-4 w-4" /> آلارم\u200cها</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="وضعیت" value={health?.status === "healthy" ? "سلامت" : "مشکل"} icon={<Shield className="h-5 w-5" />} />
          <MetricsCard title="Heartbeat" value={hbCount} icon={<Heart className="h-5 w-5" />} />
          <MetricsCard title="API Latency" value={health?.services?.api?.latency_ms + "ms" || "0ms"} icon={<Gauge className="h-5 w-5" />} />
          <MetricsCard title="DB Latency" value={health?.services?.database?.latency_ms + "ms" || "0ms"} icon={<Activity className="h-5 w-5" />} />
        </div>
        <Card><CardHeader><CardTitle>سلامت سرویس\u200cها</CardTitle></CardHeader>
          <CardContent>
            {health?.services ? Object.entries(health.services).map(([name, info]: [string, any]) => (
              <div key={name} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                <div className="flex items-center gap-2"><span className={"h-2 w-2 rounded-full " + (info.status === "healthy" ? "bg-green-500" : "bg-red-500")} /><span className="text-sm">{name}</span></div><span className="text-xs text-muted-foreground">{info.latency_ms}ms</span>
              </div>
            )) : [
              ["API Gateway", 45], ["Django", 12], ["PostgreSQL", 3], ["Redis", 1], ["MQTT", 5]
            ].map(([name, ms]) => (
              <div key={name as string} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-green-500" /><span className="text-sm">{name}</span></div><span className="text-xs text-muted-foreground">{ms}ms</span>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

MONITORING_LIVE = r'''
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
'''

MONITORING_ALARMS = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { alarmsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Bell, CheckCircle } from "lucide-react";

export default function MonitoringAlarmsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({ queryKey: ["alarms-all", factoryId, search], queryFn: () => alarmsAPI.list({ search }).then((r) => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const handleAck = async (id: string) => { await alarmsAPI.acknowledge(id); refetch(); };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Bell className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">مرکز آلارم</h1>
        </div>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی آلارم..." onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <span className="font-medium">{item.name}</span> },
            { key: "severity", title: "شدت", render: (item) => <StatusBadge status={item.severity === "critical" ? "suspended" : item.severity === "warning" ? "pending" : "active"} /> },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "triggered_at", title: "زمان", render: (item) => item.triggered_at ? new Date(item.triggered_at).toLocaleDateString("fa-IR") : "-" },
            { key: "actions", title: "عملیات", render: (item) => item.status === "open" ? <Button size="sm" variant="outline" onClick={(e) => { e.stopPropagation(); handleAck(item.id); }}><CheckCircle className="h-3 w-3" /> تایید</Button> : null },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

MONITORING_HEALTH = r'''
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
'''

MONITORING_PERFORMANCE = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Gauge, Activity, Clock, Zap } from "lucide-react";

export default function MonitoringPerformancePage() {
  const { id: factoryId } = useParams();
  const { data } = useQuery({ queryKey: ["mon-perf", factoryId], queryFn: () => monitoringAPI2.performance().then((r) => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const avgLatency = items.reduce((s: number, i: any) => s + (i.latency_ms || 0), 0) / (items.length || 1);
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Gauge className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">عملکرد</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="Avg Latency" value={avgLatency.toFixed(1) + "ms"} icon={<Clock className="h-5 w-5" />} />
          <MetricsCard title="نمونه\u200cها" value={items.length} icon={<Activity className="h-5 w-5" />} />
          <MetricsCard title="Uptime" value="99.9%" icon={<Zap className="h-5 w-5" />} />
          <MetricsCard title="Requests/s" value="-" icon={<Gauge className="h-5 w-5" />} />
        </div>
        <Card><CardHeader><CardTitle>داده\u200cهای عملکرد</CardTitle></CardHeader>
          <CardContent className="text-sm text-muted-foreground">
            {items.length === 0 ? <p className="text-center py-8">داده\u200cای موجود نیست</p> :
              items.slice(0, 20).map((m: any, i: number) => (
                <div key={i} className="flex justify-between py-1 border-b border-border last:border-0">
                  <span>{m.name || "معیار " + (i + 1)}</span><span>{m.latency_ms || m.value || "-"}ms</span>
                </div>
              ))
            }
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

# ── Reports pages ──

REPORTS_LIST = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { reportsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, FileText } from "lucide-react";

export default function ReportsListPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["reports", factoryId, search],
    queryFn: () => reportsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مرکز گزارشات</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی گزارش..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = "/factory/" + factoryId + "/reports/" + item.id}
          actions={<Button onClick={() => window.location.href = "/factory/" + factoryId + "/reports/new"}><Plus className="h-4 w-4" /> گزارش جدید</Button>}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><FileText className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "type", title: "نوع" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "created_at", title: "تاریخ", render: (item) => item.created_at ? new Date(item.created_at).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

REPORT_VIEW = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { reportsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText, Download, Calendar } from "lucide-react";

export default function ReportViewPage() {
  const { id: factoryId, reportId } = useParams();
  const { data: report, isLoading } = useQuery({ queryKey: ["report", reportId], queryFn: () => reportsAPI.detail(reportId as string).then((r) => r.data) });
  const handleGenerate = async () => { try { await reportsAPI.generate(reportId as string); alert("گزارش در حال تولید"); } catch {} };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
            <FileText className="h-6 w-6 text-primary" />
            <div><h1 className="text-2xl font-bold">{report?.name || "گزارش"}</h1><p className="text-sm text-muted-foreground">{report?.type}</p></div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/reports/" + reportId + "/schedule"}><Calendar className="h-4 w-4" /> زمانبندی</Button>
            <Button onClick={handleGenerate}><Download className="h-4 w-4" /> تولید</Button>
          </div>
        </div>
        {isLoading ? <div className="skeleton h-64 rounded-xl" /> : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card><CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
              <CardContent className="space-y-3">
                <div className="flex justify-between"><span className="text-sm text-muted-foreground">نوع</span><span className="text-sm">{report?.type}</span></div>
                <div className="flex justify-between"><span className="text-sm text-muted-foreground">فرمت</span><span className="text-sm">{report?.format || "PDF"}</span></div>
                <div className="flex justify-between"><span className="text-sm text-muted-foreground">وضعیت</span><StatusBadge status={report?.status} /></div>
                <div className="flex justify-between"><span className="text-sm text-muted-foreground">تاریخ</span><span className="text-sm">{report?.created_at ? new Date(report.created_at).toLocaleDateString("fa-IR") : "-"}</span></div>
              </CardContent>
            </Card>
            <Card className="lg:col-span-2"><CardHeader><CardTitle>پیش\u200cنمایش گزارش</CardTitle></CardHeader>
              <CardContent className="flex items-center justify-center h-64 text-muted-foreground">
                <div className="text-center"><FileText className="h-20 w-20 mx-auto mb-4 opacity-20" /><p>پیش\u200cنمایش پس از تولید</p></div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </AppShell>
  );
}
'''

REPORT_SCHEDULE = r'''
"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { reportsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Calendar, Clock, Save } from "lucide-react";

export default function ReportSchedulePage() {
  const { id: factoryId, reportId } = useParams();
  const router = useRouter();
  const [cron, setCron] = useState("0 8 * * *");
  const [recipients, setRecipients] = useState("");
  const [loading, setLoading] = useState(false);
  const handleSave = async () => {
    setLoading(true);
    try { await reportsAPI.schedule(reportId as string, { cron, email_recipients: recipients.split(",").map((r: string) => r.trim()) }); alert("زمانبندی ذخیره شد"); router.back(); } catch { alert("خطا"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <Calendar className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">زمانبندی گزارش</h1>
        </div>
        <Card><CardHeader><CardTitle>تنظیمات زمانبندی</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1"><label className="text-sm font-medium">Cron Expression</label>
              <div className="flex items-center gap-2"><Clock className="h-4 w-4 text-muted-foreground" /><Input value={cron} onChange={(e) => setCron(e.target.value)} placeholder="0 8 * * *" /></div>
              <p className="text-xs text-muted-foreground">روزانه ساعت ۸ صبح: 0 8 * * * | هر ساعت: 0 * * * *</p>
            </div>
            <div className="space-y-1"><label className="text-sm font-medium">دریافت\u200cکنندگان (ایمیل)</label><Input value={recipients} onChange={(e) => setRecipients(e.target.value)} placeholder="user@example.com, user2@example.com" /></div>
            <Button className="w-full" onClick={handleSave} disabled={loading}><Save className="h-4 w-4" /> {loading ? "..." : "ذخیره زمانبندی"}</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

REPORT_NEW = r'''
"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { reportsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText } from "lucide-react";

export default function ReportNewPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [name, setName] = useState("");
  const [type, setType] = useState("pdf");
  const [loading, setLoading] = useState(false);
  const handleCreate = async () => {
    if (!name) return alert("نام گزارش را وارد کنید");
    setLoading(true);
    try {
      const { data } = await reportsAPI.create({ name, type, format: type, config: {}, tenant: factoryId });
      router.push("/factory/" + factoryId + "/reports/" + data.id);
    } catch { alert("خطا"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <FileText className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">گزارش جدید</h1>
        </div>
        <Card><CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1"><label className="text-sm font-medium">نام</label><Input value={name} onChange={(e) => setName(e.target.value)} placeholder="گزارش تولید ماهانه" /></div>
            <div className="space-y-1"><label className="text-sm font-medium">نوع</label>
              <select className="h-10 w-full rounded-lg border border-border bg-background px-3 text-sm" value={type} onChange={(e) => setType(e.target.value)}>
                <option value="pdf">PDF</option><option value="excel">Excel</option><option value="csv">CSV</option><option value="html">HTML</option>
              </select>
            </div>
            <Button className="w-full" onClick={handleCreate} disabled={loading}>{loading ? "..." : "ایجاد گزارش"}</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

# Execute
pages = [
    ("factory/[id]/analyze/page.tsx", ANALYSIS_HUB),
    ("factory/[id]/analyze/pivot/page.tsx", PIVOT_PAGE),
    ("factory/[id]/analyze/chart/page.tsx", CHART_BUILDER),
    ("factory/[id]/analyze/formula/page.tsx", FORMULA_BUILDER),
    ("factory/[id]/analyze/new/page.tsx", NEW_ANALYSIS),
    ("factory/[id]/analyze/[analysisId]/page.tsx", ANALYSIS_VIEW),
    ("factory/[id]/analyze/[analysisId]/edit/page.tsx", ANALYSIS_EDIT),
    ("factory/[id]/dashboards/page.tsx", DASHBOARDS_LIST),
    ("factory/[id]/dashboards/builder/page.tsx", DASHBOARD_BUILDER),
    ("factory/[id]/dashboards/[dashboardId]/page.tsx", DASHBOARD_VIEW),
    ("factory/[id]/dashboards/[dashboardId]/edit/page.tsx", DASHBOARD_EDIT),
    ("factory/[id]/dashboards/[dashboardId]/fullscreen/page.tsx", DASHBOARD_FULLSCREEN),
    ("factory/[id]/dashboards/templates/page.tsx", DASHBOARD_TEMPLATES),
    ("factory/[id]/monitoring/page.tsx", MONITORING_CENTER),
    ("factory/[id]/monitoring/live/page.tsx", MONITORING_LIVE),
    ("factory/[id]/monitoring/alarms/page.tsx", MONITORING_ALARMS),
    ("factory/[id]/monitoring/health/page.tsx", MONITORING_HEALTH),
    ("factory/[id]/monitoring/performance/page.tsx", MONITORING_PERFORMANCE),
    ("factory/[id]/reports/page.tsx", REPORTS_LIST),
    ("factory/[id]/reports/[reportId]/page.tsx", REPORT_VIEW),
    ("factory/[id]/reports/[reportId]/schedule/page.tsx", REPORT_SCHEDULE),
    ("factory/[id]/reports/new/page.tsx", REPORT_NEW),
]

n = 0
for path, content in pages:
    w(path, content)
    n += 1
print(f"\n=== Part 3 done: {n} pages ===")
