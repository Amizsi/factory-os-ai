"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { reportsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Calendar, Clock, Save } from "lucide-react";

export default function ReportSchedulePage() {
  const { id: factoryId, reportId } = useParams();
  const router = useRouter();
  const [cron, setCron] = useState("0 8 * * *");
  const [recipients, setRecipients] = useState("");
  const [loading, setLoading] = useState(false);
  const handleSave = async () => {
    setLoading(true);
    try { await reportsAPI.schedule(reportId as string, { cron, email_recipients: recipients.split(",").map((r: string) => r.trim()) }); alert("زمانبندی ذخیره شد"); router.back(); } catch { alert("خطا"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <Calendar className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">زمانبندی گزارش</h1>
        </div>
        <Card><CardHeader><CardTitle>تنظیمات زمانبندی</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-1"><label className="text-sm font-medium">Cron Expression</label>
              <div className="flex items-center gap-2"><Clock className="h-4 w-4 text-muted-foreground" /><Input value={cron} onChange={(e) => setCron(e.target.value)} placeholder="0 8 * * *" /></div>
              <p className="text-xs text-muted-foreground">روزانه ساعت ۸ صبح: 0 8 * * * | هر ساعت: 0 * * * *</p>
            </div>
            <div className="space-y-1"><label className="text-sm font-medium">دریافت\u200cکنندگان (ایمیل)</label><Input value={recipients} onChange={(e) => setRecipients(e.target.value)} placeholder="user@example.com, user2@example.com" /></div>
            <Button className="w-full" onClick={handleSave} disabled={loading}><Save className="h-4 w-4" /> {loading ? "..." : "ذخیره زمانبندی"}</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
