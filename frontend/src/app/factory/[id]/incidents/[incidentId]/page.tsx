"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { incidentsAPI, incidentTimelineAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ArrowRight, CheckCircle, Play, XCircle, Lock, Clock, User, FileText, MessageSquare } from "lucide-react";

export default function IncidentDetailPage({ params }: { params: { id: string; incidentId: string } }) {
  const { id: factoryId, incidentId } = params;
  const router = useRouter();
  const [comment, setComment] = useState("");
  const { data: incident, refetch } = useQuery({ queryKey: ["incident", incidentId], queryFn: () => incidentsAPI.detail(incidentId).then(r => r.data) });
  const { data: timelineData } = useQuery({ queryKey: ["incident-timeline", incidentId], queryFn: () => incidentsAPI.timeline(incidentId).then(r => r.data) });
  const tl = Array.isArray(timelineData?.data || timelineData) ? (timelineData?.data || timelineData || []) : [];
  const item = incident?.data || incident;

  const assignMutation = useMutation({ mutationFn: () => incidentsAPI.assign(incidentId, { user_id: "" }), onSuccess: () => refetch() });
  const startMutation = useMutation({ mutationFn: () => incidentsAPI.start(incidentId), onSuccess: () => refetch() });
  const resolveMutation = useMutation({ mutationFn: (d: any) => incidentsAPI.resolve(incidentId, d), onSuccess: () => refetch() });
  const closeMutation = useMutation({ mutationFn: () => incidentsAPI.close(incidentId, { note: comment }), onSuccess: () => { refetch(); router.push(`/factory/${factoryId}/incidents`); } });

  const handleResolve = () => {
    const resolution = prompt("راه حل:");
    if (resolution) resolveMutation.mutate({ resolution });
  };

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="sm" onClick={() => router.back()}><ArrowRight className="h-5 w-5" /></Button>
          <h1 className="text-2xl font-bold">{item?.title || "جزئیات حادثه"}</h1>
          {item && <Badge className={item.status === "new" ? "bg-gray-100" : item.status === "in_progress" ? "bg-yellow-100 text-yellow-700" : item.status === "resolved" ? "bg-green-100 text-green-700" : "bg-gray-200"}>{item.status_display}</Badge>}
        </div>
        {item && <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <Card><CardHeader><CardTitle>توضیحات</CardTitle></CardHeader><CardContent><p>{item.description}</p></CardContent></Card>
            <Card><CardHeader><CardTitle>تایملاین</CardTitle></CardHeader><CardContent>
              {tl.length === 0 ? <p className="text-muted-foreground text-sm">هیچ رویدادی ثبت نشده</p> : (
                <div className="space-y-3">{tl.map((t: any) => (
                  <div key={t.id} className="flex items-start gap-3 p-2 border-b last:border-0">
                    <div className="w-2 h-2 rounded-full bg-primary mt-2" />
                    <div className="flex-1"><p className="text-sm font-medium">{t.action}</p><p className="text-xs text-muted-foreground">{t.description}</p><p className="text-xs text-muted-foreground">{t.user_name} - {new Date(t.created_at).toLocaleString("fa-IR")}</p></div>
                  </div>
                ))}</div>
              )}
            </CardContent></Card>
          </div>
          <div className="space-y-4">
            <Card><CardHeader><CardTitle>عملیات</CardTitle></CardHeader><CardContent className="space-y-2">
              {item.status === "new" && <Button className="w-full" onClick={() => startMutation.mutate()}><Play className="h-4 w-4" /> شروع کار</Button>}
              {["assigned", "in_progress", "waiting"].includes(item.status) && <Button className="w-full" variant="primary" onClick={handleResolve}><CheckCircle className="h-4 w-4" /> ثبت راه حل</Button>}
              {item.status === "resolved" && <Button className="w-full" variant="outline" onClick={() => closeMutation.mutate()}><XCircle className="h-4 w-4" /> بستن حادثه</Button>}
            </CardContent></Card>
            <Card><CardHeader><CardTitle>اطلاعات</CardTitle></CardHeader><CardContent className="space-y-2 text-sm">
              <div className="flex justify-between"><span>اولویت:</span><Badge>{item.priority_display}</Badge></div>
              <div className="flex justify-between"><span>دسته:</span><span>{item.category_display}</span></div>
              <div className="flex justify-between"><span>منبع:</span><span>{item.source}</span></div>
              <div className="flex justify-between"><span>اختصاص یافته:</span><span>{item.assigned_to_name || "-"}</span></div>
              <div className="flex justify-between"><span>SLA مهلت:</span><span>{item.sla_deadline ? new Date(item.sla_deadline).toLocaleString("fa-IR") : "-"}</span></div>
              <div className="flex justify-between"><span>هزینه تخمینی:</span><span>{item.estimated_cost ? `${item.estimated_cost} $` : "-"}</span></div>
              <div className="flex justify-between"><span>زمان توقف:</span><span>{item.downtime_minutes ? `${item.downtime_minutes} دقیقه` : "-"}</span></div>
            </CardContent></Card>
          </div>
        </div>}
      </div>
    </AppShell>
  );
}
