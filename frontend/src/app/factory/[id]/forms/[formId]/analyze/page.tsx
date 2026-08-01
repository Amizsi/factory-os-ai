"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText, BarChart3, CheckCircle, Clock, XCircle } from "lucide-react";

export default function FormAnalyzePage() {
  const { formId } = useParams();
  const { data: form } = useQuery({ queryKey: ["form", formId], queryFn: () => formsAPI.detail(formId as string).then((r) => r.data) });
  const { data: submissions } = useQuery({ queryKey: ["form-submissions", formId], queryFn: () => formsAPI.submissions(formId as string).then((r) => r.data) });
  const items = Array.isArray(submissions?.data || submissions) ? (submissions?.data || submissions || []) : [];
  const stats = { total: items.length, approved: items.filter((i: any) => i.status === "approved").length, pending: items.filter((i: any) => i.status === "pending").length, rejected: items.filter((i: any) => i.status === "rejected").length };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <BarChart3 className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">تحلیل داده\u200cهای {form?.name}</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="کل ارسال\u200cها" value={stats.total} icon={<FileText className="h-5 w-5" />} />
          <MetricsCard title="تایید شده" value={stats.approved} icon={<CheckCircle className="h-5 w-5" />} />
          <MetricsCard title="در انتظار" value={stats.pending} icon={<Clock className="h-5 w-5" />} />
          <MetricsCard title="رد شده" value={stats.rejected} icon={<XCircle className="h-5 w-5" />} />
        </div>
        <Card><CardHeader><CardTitle>تحلیل داده\u200cها</CardTitle></CardHeader>
          <CardContent className="flex items-center justify-center h-48 text-muted-foreground">
            <div className="text-center"><BarChart3 className="h-16 w-16 mx-auto mb-3 opacity-30" /><p>نمودار تحلیل داده\u200cهای فرم</p><p className="text-xs">(پس از فعال\u200cسازی سرویس تحلیل)</p></div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
