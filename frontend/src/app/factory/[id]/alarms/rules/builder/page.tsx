"use client";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { alarmRulesAPI } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ArrowRight, Plus, Trash2, Save } from "lucide-react";

export default function AlarmRuleBuilderPage() {
  const router = useRouter();
  const { id: factoryId } = useParams();
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [description, setDescription] = useState("");
  const [severity, setSeverity] = useState("medium");
  const [category, setCategory] = useState("threshold");
  const [source, setSource] = useState("tag");
  const [sourceId, setSourceId] = useState("");
  const [conditions, setConditions] = useState<any>({ operator: "AND", conditions: [] });
  const [actions, setActions] = useState<any[]>([]);
  const [isActive, setIsActive] = useState(true);

  const createMutation = useMutation({
    mutationFn: (d: any) => alarmRulesAPI.create(d),
    onSuccess: () => router.push(`/factory/${factoryId}/alarms/rules`),
  });

  const addCondition = () => {
    setConditions((prev: any) => ({ ...prev, conditions: [...prev.conditions, { field: "", operator: ">", value: "", type: "threshold" }] }));
  };

  const updateCondition = (idx: number, field: string, val: any) => {
    const updated = [...conditions.conditions];
    updated[idx] = { ...updated[idx], [field]: val };
    setConditions({ ...conditions, conditions: updated });
  };

  const removeCondition = (idx: number) => {
    setConditions({ ...conditions, conditions: conditions.conditions.filter((_: any, i: number) => i !== idx) });
  };

  const setOperator = (op: string) => setConditions({ ...conditions, operator: op });

  const handleSubmit = () => {
    createMutation.mutate({
      name, code, description, severity, category, source, source_id: sourceId,
      conditions, actions, is_active: isActive,
    });
  };

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><ArrowRight className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ساخت قانون هشدار</h1></div>
          <Button onClick={handleSubmit} disabled={createMutation.isPending}><Save className="h-4 w-4" /> ذخیره قانون</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <Card>
              <CardHeader><CardTitle>اطلاعات پایه</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div><label className="text-sm font-medium">نام قانون</label><Input value={name} onChange={e => setName(e.target.value)} placeholder="مثال: دمای بالای کوره" /></div>
                  <div><label className="text-sm font-medium">کد</label><Input value={code} onChange={e => setCode(e.target.value)} placeholder="furnace_high_temp" /></div>
                </div>
                <div><label className="text-sm font-medium">توضیحات</label><textarea className="w-full border rounded-md p-2 text-sm min-h-[80px]" value={description} onChange={e => setDescription(e.target.value)} placeholder="توضیحات قانون..." /></div>
                <div className="grid grid-cols-3 gap-4">
                  <div><label className="text-sm font-medium">شدت</label><select className="w-full border rounded-md p-2 text-sm" value={severity} onChange={e => setSeverity(e.target.value)}>{[
                    ["disaster","فاجعه"],["critical","بحرانی"],["high","بالا"],["medium","متوسط"],["low","کم"],["info","اطلاعاتی"]
                  ].map(([v,l]) => <option key={v} value={v}>{l}</option>)}</select></div>
                  <div><label className="text-sm font-medium">دسته</label><select className="w-full border rounded-md p-2 text-sm" value={category} onChange={e => setCategory(e.target.value)}>{[
                    ["threshold","آستانه"],["rate_of_change","نرخ تغییر"],["trend","روند"],["anomaly","ناهنجاری"],["disconnected","قطع ارتباط"],["no_data","بدون داده"]
                  ].map(([v,l]) => <option key={v} value={v}>{l}</option>)}</select></div>
                  <div><label className="text-sm font-medium">منبع</label><select className="w-full border rounded-md p-2 text-sm" value={source} onChange={e => setSource(e.target.value)}>{[
                    ["plc","PLC"],["mqtt","MQTT"],["tag","Tag"],["form","فرم"],["chart","چارت"],["formula","فرمول"],["api","API"],["system","سیستم"],["security","امنیتی"]
                  ].map(([v,l]) => <option key={v} value={v}>{l}</option>)}</select></div>
                </div>
                <div><label className="text-sm font-medium">شناسه منبع</label><Input value={sourceId} onChange={e => setSourceId(e.target.value)} placeholder="شناسه PLC/Tag/..." /></div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle>شرایط (Rule Builder)</CardTitle>
                <div className="flex items-center gap-2">
                  <span className="text-sm text-muted-foreground">عملگر:</span>
                  {["AND","OR"].map(op => <Button key={op} variant={conditions.operator === op ? "primary" : "outline"} size="sm" onClick={() => setOperator(op)}>{op}</Button>)}
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                {conditions.conditions.map((cond: any, idx: number) => (
                  <div key={idx} className="flex items-center gap-2 p-3 border rounded-lg bg-muted/30">
                    <select className="border rounded p-1 text-sm" value={cond.field} onChange={e => updateCondition(idx, "field", e.target.value)}>
                      <option value="">انتخاب فیلد</option>
                      <option value="value">مقدار</option>
                      <option value="rate">نرخ تغییر</option>
                      <option value="trend">روند</option>
                      <option value="quality">کیفیت</option>
                    </select>
                    <select className="border rounded p-1 text-sm" value={cond.operator} onChange={e => updateCondition(idx, "operator", e.target.value)}>
                      <option value=">">بزرگتر از</option>
                      <option value=">=">بزرگتر مساوی</option>
                      <option value="<">کوچکتر از</option>
                      <option value="<=">کوچکتر مساوی</option>
                      <option value="==">مساوی</option>
                      <option value="!=">نامساوی</option>
                      <option value="between">بین</option>
                      <option value="in">در مجموعه</option>
                      <option value="regex">عبارت باقاعده</option>
                    </select>
                    <Input className="w-32" value={cond.value} onChange={e => updateCondition(idx, "value", e.target.value)} placeholder="مقدار" />
                    <Button variant="ghost" size="sm" onClick={() => removeCondition(idx)}><Trash2 className="h-4 w-4 text-red-500" /></Button>
                  </div>
                ))}
                <Button variant="outline" size="sm" onClick={addCondition}><Plus className="h-4 w-4" /> افزودن شرط</Button>
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>تنظیمات پیشرفته</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-3 gap-4">
                  <div><label className="text-sm font-medium">Debounce (ثانیه)</label><Input type="number" defaultValue={0} /></div>
                  <div><label className="text-sm font-medium">Cooldown (ثانیه)</label><Input type="number" defaultValue={60} /></div>
                  <div><label className="text-sm font-medium">رفع خودکار (ثانیه)</label><Input type="number" defaultValue={300} /></div>
                </div>
                <label className="flex items-center gap-2"><input type="checkbox" checked={isActive} onChange={e => setIsActive(e.target.checked)} /> <span className="text-sm">فعال</span></label>
              </CardContent>
            </Card>
          </div>
          <div className="space-y-4">
            <Card>
              <CardHeader><CardTitle>پیش‌نمایش JSON</CardTitle></CardHeader>
              <CardContent><pre className="text-xs bg-muted p-3 rounded-lg overflow-auto max-h-[400px]">{JSON.stringify({ name, code, severity, category, source, conditions, is_active: isActive }, null, 2)}</pre></CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>اقدامات</CardTitle></CardHeader>
              <CardContent className="space-y-2">
                <label className="flex items-center gap-2"><input type="checkbox" /> <span className="text-sm">قفل صفحه</span></label>
                <label className="flex items-center gap-2"><input type="checkbox" /> <span className="text-sm">اعلان نقش‌ها</span></label>
                <label className="flex items-center gap-2"><input type="checkbox" /> <span className="text-sm">ایجاد حادثه</span></label>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
