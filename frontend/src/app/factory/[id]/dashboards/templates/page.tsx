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
