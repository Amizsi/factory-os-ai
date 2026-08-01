"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { taskAPI } from "@/lib/api";
import { CheckSquare, Plus, Play, CheckCircle, Clock, AlertCircle } from "lucide-react";

const statusIcon: Record<string, any> = { pending: Clock, in_progress: Play, completed: CheckCircle, cancelled: AlertCircle };
const statusColor: Record<string, string> = { pending: "bg-yellow-100 text-yellow-700", in_progress: "bg-blue-100 text-blue-700", completed: "bg-green-100 text-green-700", cancelled: "bg-red-100 text-red-700" };

export default function TasksPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: taskRes } = useQuery({ queryKey: ["tasks", factoryId], queryFn: () => taskAPI.list().then(r => r.data) });
  const tasks = Array.isArray(taskRes?.results || taskRes) ? (taskRes?.results || taskRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><CheckSquare className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">وظایف</h1></div>
          <Button><Plus className="h-4 w-4 ml-1" /> وظیفه جدید</Button>
        </div>
        <Card>
          <CardHeader><CardTitle>لیست وظایف</CardTitle></CardHeader>
          <CardContent>
            {tasks.length === 0 ? <p className="text-muted-foreground">هیچ وظیفه‌ای یافت نشد</p> : (
              <div className="space-y-2">{tasks.map((t: any) => {
                const Icon = statusIcon[t.status] || Clock;
                return (
                  <div key={t.id} className="flex items-center justify-between p-3 border rounded-lg hover:bg-muted/50 cursor-pointer">
                    <div className="flex items-center gap-3">
                      <Icon className={`h-5 w-5 ${statusColor[t.status]?.split(" ")[1] || "text-gray-500"}`} />
                      <div><p className="font-medium">{t.title || t.name}</p><p className="text-xs text-muted-foreground">{t.description || t.assigned_to_name || t.assigned_to || ""}</p></div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-0.5 rounded text-xs ${statusColor[t.status] || ""}`}>{t.status_display || t.status}</span>
                      {t.priority && <Badge variant={t.priority === "high" || t.priority === "urgent" ? "destructive" : t.priority === "medium" ? "warning" : "default"}>{t.priority}</Badge>}
                      {t.due_date && <span className="text-xs text-muted-foreground">{new Date(t.due_date).toLocaleDateString("fa-IR")}</span>}
                    </div>
                  </div>
                );
              })}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
