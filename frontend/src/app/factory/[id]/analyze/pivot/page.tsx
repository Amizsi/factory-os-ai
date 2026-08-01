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
