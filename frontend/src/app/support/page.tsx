"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Headphones, Plus, BookOpen, Megaphone } from "lucide-react";

export default function SupportPage() {
  const tickets = [
    { id: "TKT-001", title: "مشکل در ورود به سیستم", status: "open", priority: "high", date: "۱۴۰۵/۰۵/۰۸" },
    { id: "TKT-002", title: "درخواست افزایش فضای ذخیره", status: "in_progress", priority: "medium", date: "۱۴۰۵/۰۵/۰۷" },
    { id: "TKT-003", title: "گزارش باگ در داشبورد", status: "resolved", priority: "low", date: "۱۴۰۵/۰۵/۰۶" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">پشتیبانی</h1>
          <Button><Plus className="h-4 w-4" /> تیکت جدید</Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Headphones className="h-5 w-5" /> تیکت‌ها</CardTitle></CardHeader>
            <CardContent>
              <div className="space-y-2">
                {tickets.map((ticket) => (
                  <div key={ticket.id} className="flex items-center justify-between rounded-lg border border-border p-3 hover:bg-muted cursor-pointer">
                    <div>
                      <p className="text-sm font-medium">{ticket.title}</p>
                      <p className="text-xs text-muted-foreground">{ticket.id} • {ticket.date}</p>
                    </div>
                    <StatusBadge status={ticket.status} />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="space-y-6">
            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><BookOpen className="h-5 w-5" /> دانشنامه</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {["راهنمای شروع سریع", "تنظیمات امنیتی", "مدیریت کاربران", "اتصال به API"].map((article) => (
                    <div key={article} className="flex items-center justify-between rounded-lg border border-border p-3 hover:bg-muted cursor-pointer">
                      <span className="text-sm">{article}</span>
                      <span className="text-xs text-muted-foreground">۱۸ بازدید</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><Megaphone className="h-5 w-5" /> اعلان‌ها</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {["به‌روزرسانی نسخه ۲.۰ به زودی", "برنامه نگهداری هفتگی یکشنبه"].map((ann) => (
                    <div key={ann} className="rounded-lg border border-border p-3">
                      <p className="text-sm">{ann}</p>
                      <p className="text-xs text-muted-foreground mt-1">۱۴۰۵/۰۵/۰۸</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
