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
