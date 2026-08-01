"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { analysisAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, BarChart3, Save } from "lucide-react";

export default function AnalysisEditPage() {
  const { id: factoryId, analysisId } = useParams();
  const router = useRouter();
  const { data: analysis } = useQuery({ queryKey: ["analysis", analysisId], queryFn: () => analysisAPI.detail(analysisId as string).then((r) => r.data) });
  const [name, setName] = useState(analysis?.name || "");
  const [loading, setLoading] = useState(false);
  const handleSave = async () => {
    setLoading(true);
    try { await analysisAPI.update(analysisId as string, { name }); router.push("/factory/" + factoryId + "/analyze/" + analysisId); } catch { alert("خطا"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button><BarChart3 className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ویرایش تحلیل</h1></div>
          <Button onClick={handleSave} disabled={loading}><Save className="h-4 w-4" /> ذخیره</Button>
        </div>
        <Card><CardHeader><CardTitle>تنظیمات</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1"><label className="text-sm font-medium">نام</label><Input value={name} onChange={(e) => setName(e.target.value)} /></div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
