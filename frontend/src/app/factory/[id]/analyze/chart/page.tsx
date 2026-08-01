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
