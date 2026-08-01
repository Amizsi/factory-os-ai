"use client";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FunctionSquare, Play } from "lucide-react";

const categories = [
  { name: "آماری", funcs: ["AVG","SUM","COUNT","MIN","MAX","MEDIAN","STDDEV","VARIANCE"] },
  { name: "ریاضی", funcs: ["ABS","ROUND","CEIL","FLOOR","POW","SQRT","LOG","MOD"] },
  { name: "رشته\u200cای", funcs: ["CONCAT","LEFT","RIGHT","MID","LEN","TRIM","UPPER","LOWER"] },
  { name: "تاریخ", funcs: ["NOW","DATE","YEAR","MONTH","DAY","HOUR","MINUTE","DATEDIFF"] },
  { name: "تحلیلی", funcs: ["MOVING_AVG","FORECAST","TREND","CORREL","RANK","PERCENTILE"] },
  { name: "شرطی", funcs: ["IF","SWITCH","AND","OR","NOT","ISNULL","COALESCE"] },
];

export default function FormulaBuilderPage() {
  const [formula, setFormula] = useState("");
  const [result, setResult] = useState("");
  const handleEvaluate = () => setResult("نتیجه: " + formula + " = [پس از اتصال به موتور فرمول]");
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <FunctionSquare className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">فرمول\u200cنویس</h1>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-3 space-y-4">
            <Card><CardHeader><CardTitle>ویرایشگر فرمول</CardTitle></CardHeader>
              <CardContent className="space-y-3">
                <textarea className="h-32 w-full rounded-lg border border-border bg-background p-3 font-mono text-sm" value={formula} onChange={(e) => setFormula(e.target.value)} placeholder="AVG(sensor_temp) + IF(alarm, 10, 0)" />
                <div className="flex items-center gap-2">
                  <Button onClick={handleEvaluate}><Play className="h-4 w-4" /> اجرا</Button>
                  <Button variant="outline">ذخیره</Button>
                </div>
                {result && <p className="text-sm p-3 rounded-lg bg-muted">{result}</p>}
              </CardContent>
            </Card>
            <Card><CardContent className="flex items-center justify-center h-32 text-muted-foreground"><p className="text-sm">(پس از اتصال به موتور فرمول)</p></CardContent></Card>
          </div>
          <div className="space-y-3">
            {categories.map((cat) => (
              <Card key={cat.name}><CardHeader className="py-2 px-3"><CardTitle className="text-xs">{cat.name}</CardTitle></CardHeader>
                <CardContent className="py-1 px-2">
                  <div className="flex flex-wrap gap-1">
                    {cat.funcs.map((fn) => (
                      <button key={fn} onClick={() => setFormula(formula + fn + "()")}
                        className="px-2 py-1 rounded-md bg-muted text-xs font-mono hover:bg-primary/10 transition-colors">{fn}</button>
                    ))}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
}
