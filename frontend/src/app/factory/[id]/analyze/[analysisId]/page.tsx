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
