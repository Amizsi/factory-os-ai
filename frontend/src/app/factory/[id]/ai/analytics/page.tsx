"use client";
import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { aiAnalyticsAPI } from "@/lib/api";
import { BarChart3, Play, ArrowLeft, Download, Share2 } from "lucide-react";

const OPERATIONS = [
  { value: "summary", label: "خلاصه" }, { value: "stats", label: "آمار" },
  { value: "trend", label: "روند" }, { value: "correlation", label: "همبستگی" },
  { value: "forecast", label: "پیش‌بینی" }, { value: "distribution", label: "توزیع" },
  { value: "outlier", label: "نقاط پرت" }, { value: "comparison", label: "مقایسه" },
  { value: "ranking", label: "رتبه‌بندی" }, { value: "pivot", label: "Pivot" },
  { value: "growth", label: "رشد" }, { value: "seasonality", label: "فصلی" },
];

export default function AnalyticsPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [operation, setOperation] = useState("summary");
  const [dataSource, setDataSource] = useState("");
  const [result, setResult] = useState<any>(null);

  const runAnalysis = useMutation({
    mutationFn: (d: any) => aiAnalyticsAPI.run(d).then(r => r.data),
    onSuccess: (data) => setResult(data),
  });

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <BarChart3 className="h-6 w-6 text-blue-500" />
          <h1 className="text-2xl font-bold">مرکز تحلیل</h1>
        </div>
        <Card>
          <CardHeader><CardTitle>تنظیمات تحلیل</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div><label className="text-sm font-medium mb-1 block">منبع داده</label>
              <select className="w-full p-2 border rounded-lg bg-background" value={dataSource} onChange={e => setDataSource(e.target.value)}>
                <option value="">انتخاب منبع...</option>
                <option value="production">تولید</option>
                <option value="quality">کیفیت</option>
                <option value="energy">انرژی</option>
                <option value="maintenance">تعمیرات</option>
              </select>
            </div>
            <div><label className="text-sm font-medium mb-1 block">نوع تحلیل</label>
              <div className="grid grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
                {OPERATIONS.map(op => (
                  <button key={op.value} className={`p-2 text-xs rounded-lg border transition-colors ${operation === op.value ? "bg-primary text-white border-primary" : "hover:bg-muted"}`} onClick={() => setOperation(op.value)}>{op.label}</button>
                ))}
              </div>
            </div>
            <Button onClick={() => runAnalysis.mutate({ operation, data_source: dataSource, analysis_type: "internal" })} disabled={runAnalysis.isPending}>
              <Play className="h-4 w-4 ml-1" /> {runAnalysis.isPending ? "در حال تحلیل..." : "اجرای تحلیل"}
            </Button>
          </CardContent>
        </Card>
        {result && (
          <Card>
            <CardHeader><CardTitle>نتیجه تحلیل</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <div className="bg-muted p-4 rounded-lg"><p className="text-sm">{result.result_summary || "نتیجه تحلیل در اینجا نمایش داده می‌شود"}</p></div>
              {result.confidence && <p className="text-xs text-muted-foreground">میزان اطمینان: {(Number(result.confidence) * 100).toFixed(1)}%</p>}
              <div className="flex gap-2"><Button variant="outline" size="sm"><Download className="h-4 w-4 ml-1" /> خروجی</Button><Button variant="outline" size="sm"><Share2 className="h-4 w-4 ml-1" /> اشتراک</Button></div>
            </CardContent>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
