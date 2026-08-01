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
