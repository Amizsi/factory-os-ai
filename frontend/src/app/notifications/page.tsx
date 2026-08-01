"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Bell, CheckCheck } from "lucide-react";
import { formatDate } from "@/lib/utils";

export default function NotificationsPage() {
  const notifications = [
    { id: "1", title: "هشدار امنیتی", message: "۱۵ لاگین ناموفق در فولاد", priority: "high", created_at: new Date(), is_read: false },
    { id: "2", title: "انقضای لایسنس", message: "لایسنس پتروشیمی در ۳ روز منقضی می‌شود", priority: "medium", created_at: new Date(Date.now() - 3600000), is_read: false },
    { id: "3", title: "بک‌آپ", message: "بک‌آپ روزانه با موفقیت انجام شد", priority: "low", created_at: new Date(Date.now() - 7200000), is_read: true },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">اعلان‌ها</h1>
          <Button variant="outline"><CheckCheck className="h-4 w-4" /> علامت‌گذاری همه</Button>
        </div>

        <div className="space-y-2">
          {notifications.map((n) => (
            <Card key={n.id} className={n.is_read ? "" : "border-primary/30 bg-primary/5"}>
              <CardContent className="p-4">
                <div className="flex items-start gap-3">
                  <Bell className={`h-5 w-5 mt-0.5 ${n.priority === "high" ? "text-red-500" : n.priority === "medium" ? "text-yellow-500" : "text-blue-500"}`} />
                  <div className="flex-1">
                    <p className="text-sm font-medium">{n.title}</p>
                    <p className="text-sm text-muted-foreground">{n.message}</p>
                    <p className="text-xs text-muted-foreground mt-1">{formatDate(n.created_at)}</p>
                  </div>
                  {!n.is_read && <span className="h-2 w-2 rounded-full bg-primary" />}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
