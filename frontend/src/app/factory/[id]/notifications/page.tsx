"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { notificationTemplatesAPI, notificationChannelsAPI, notificationDispatchesAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Bell, FileText, Settings, Activity, Mail, Send, Plus } from "lucide-react";

export default function NotificationCenterPage() {
  const { id: factoryId } = useParams();
  const { data: stats } = useQuery({ queryKey: ["notif-stats", factoryId], queryFn: () => notificationDispatchesAPI.stats().then(r => r.data) });
  const { data: templates } = useQuery({ queryKey: ["notif-templates", factoryId], queryFn: () => notificationTemplatesAPI.list().then(r => r.data) });
  const { data: channels } = useQuery({ queryKey: ["notif-channels", factoryId], queryFn: () => notificationChannelsAPI.list().then(r => r.data) });
  const tmpl = Array.isArray(templates?.data || templates) ? (templates?.data || templates || []) : [];
  const chn = Array.isArray(channels?.data || channels) ? (channels?.data || channels || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Bell className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">مرکز اعلان</h1></div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/notifications/templates`}><FileText className="h-4 w-4" /> قالب‌ها</Button>
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/notifications/dispatches`}><Send className="h-4 w-4" /> ارسال‌ها</Button>
          </div>
        </div>
        {stats && <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-xl font-bold">{stats.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">در انتظار</span><p className="text-xl font-bold text-yellow-500">{stats.pending}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">ارسال شده</span><p className="text-xl font-bold text-blue-500">{stats.sent}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">تحویل شده</span><p className="text-xl font-bold text-green-500">{stats.delivered}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">ناموفق</span><p className="text-xl font-bold text-red-500">{stats.failed}</p></div>
        </div>}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card><CardHeader><CardTitle>قالب‌های اعلان</CardTitle></CardHeader><CardContent>
            {tmpl.length === 0 ? <p className="text-muted-foreground text-sm">هیچ قالبی یافت نشد</p> : <div className="space-y-2">{tmpl.slice(0, 5).map((t: any) => (
              <div key={t.id} className="flex items-center justify-between p-2 border rounded-lg"><span className="text-sm font-medium">{t.name}</span><Badge variant={t.is_active ? "default" : "secondary"}>{t.is_active ? "فعال" : "غیرفعال"}</Badge></div>
            ))}</div>}
          </CardContent></Card>
          <Card><CardHeader><CardTitle>کانال‌های اعلان</CardTitle></CardHeader><CardContent>
            {chn.length === 0 ? <p className="text-muted-foreground text-sm">هیچ کانالی یافت نشد</p> : <div className="space-y-2">{chn.slice(0, 5).map((c: any) => (
              <div key={c.id} className="flex items-center justify-between p-2 border rounded-lg"><span className="text-sm font-medium">{c.name}</span><Badge variant="outline">{c.channel_type_display}</Badge></div>
            ))}</div>}
          </CardContent></Card>
        </div>
      </div>
    </AppShell>
  );
}
