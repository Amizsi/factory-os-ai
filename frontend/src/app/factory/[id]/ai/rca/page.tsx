"use client";
import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { rcaAPI } from "@/lib/api";
import { Search, ArrowLeft, Lightbulb, AlertTriangle, CheckCircle2 } from "lucide-react";

export default function RCAPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: rcaRes } = useQuery({ queryKey: ["rca", factoryId], queryFn: () => rcaAPI.list().then(r => r.data) });
  const rcas = Array.isArray(rcaRes?.results || rcaRes) ? (rcaRes?.results || rcaRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Search className="h-6 w-6 text-purple-500" /><h1 className="text-2xl font-bold">تحلیل علت ریشه‌ای</h1></div>
          <Button onClick={() => {}}><Lightbulb className="h-4 w-4 ml-1" /> RCA جدید</Button>
        </div>
        <div className="grid gap-4">
          {rcas.length === 0 ? <p className="text-muted-foreground">هیچ تحلیلی انجام نشده</p> : rcas.map((rca: any) => (
            <Card key={rca.id}>
              <CardContent className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3"><AlertTriangle className="h-5 w-5 text-amber-500 mt-1" /><div><p className="font-bold">{rca.title}</p><p className="text-xs text-muted-foreground mt-1">{rca.problem_statement || ""}</p></div></div>
                  <div className="flex items-center gap-2">
                    <Badge>{rca.method_display || rca.method}</Badge>
                    <Badge variant={rca.status === "completed" ? "success" : "default"}>{rca.status}</Badge>
                  </div>
                </div>
                {rca.root_cause && (
                  <div className="mt-3 p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
                    <p className="text-sm font-medium text-red-700 dark:text-red-300"><CheckCircle2 className="h-4 w-4 inline ml-1" />علت ریشه‌ای: {rca.root_cause}</p>
                  </div>
                )}
                {rca.recommendations && rca.recommendations.length > 0 && (
                  <div className="mt-2 space-y-1">{rca.recommendations.map((rec: string, i: number) => (
                    <div key={i} className="flex items-center gap-2 text-sm text-muted-foreground"><Lightbulb className="h-3 w-3 text-amber-500" />{rec}</div>
                  ))}</div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
