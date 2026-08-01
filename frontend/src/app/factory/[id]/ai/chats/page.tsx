"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { chatSessionAPI } from "@/lib/api";
import { MessageSquare, Plus, ArrowLeft, Pin, Clock } from "lucide-react";

export default function ChatHistoryPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: sessionsRes } = useQuery({ queryKey: ["chat-sessions"], queryFn: () => chatSessionAPI.list().then(r => r.data) });
  const sessions = Array.isArray(sessionsRes?.results || sessionsRes) ? (sessionsRes?.results || sessionsRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><MessageSquare className="h-6 w-6 text-violet-500" /><h1 className="text-2xl font-bold">تاریخچه چت</h1></div>
          <Button onClick={() => router.push(`/factory/${factoryId}/ai/copilot`)}><Plus className="h-4 w-4 ml-1" /> چت جدید</Button>
        </div>
        <div className="space-y-2">
          {sessions.length === 0 ? <p className="text-muted-foreground">هیچ چتی یافت نشد</p> : sessions.map((s: any) => (
            <Card key={s.id} className="cursor-pointer hover:shadow-md transition-shadow" onClick={() => router.push(`/factory/${factoryId}/ai/chats/${s.id}`)}>
              <CardContent className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  {s.is_pinned && <Pin className="h-4 w-4 text-amber-500" />}
                  <MessageSquare className="h-5 w-5 text-violet-500" />
                  <div><p className="font-medium">{s.title || "Chat بدون عنوان"}</p><p className="text-xs text-muted-foreground">{s.total_messages || 0} پیام</p></div>
                </div>
                <span className="text-xs text-muted-foreground">{s.updated_at ? new Date(s.updated_at).toLocaleString("fa-IR") : ""}</span>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
