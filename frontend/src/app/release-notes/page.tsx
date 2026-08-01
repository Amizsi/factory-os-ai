"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Breadcrumb } from "@/components/ui/breadcrumb";
import { Separator } from "@/components/ui/separator";
import { GitCompare, Download, Clock, ArrowLeft, ArrowUp, Bug, Sparkles, Shield } from "lucide-react";

const RELEASES = [
  {
    version: "v1.2.0",
    date: "۱۴۰۴/۰۵/۰۱",
    type: "major",
    title: "Authentication & License Engine",
    description: "نسخه نهایی هسته پلتفرم با سیستم احراز هویت Enterprise",
    features: [
      "سیستم احراز هویت با پشتیبانی از JWT و Refresh Token",
      "احراز هویت دو مرحله‌ای (2FA) با کد یکبار مصرف",
      "سیستم لایسنس و Feature Flag",
      "انتخابگر پورتال هوشمند",
      "سیستم مجوزهای سطح عنصر (Element Level Permission)",
      "Workspace Engine با شخصی‌سازی کامل",
    ],
    improvements: [
      "بهبود سرعت بارگذاری صفحات تا ۴۰٪",
      "کاهش حجم bundle",
      "بهبود RTL در تمام کامپوننت‌ها",
    ],
    fixes: [
      "رفع مشکل duplicate analysisAPI",
      "رفع مشکل escaping در template literals",
      "رفع مشکل عدم تطابق تایپ‌ها",
    ],
  },
  {
    version: "v1.1.0",
    date: "۱۴۰۴/۰۴/۱۵",
    type: "minor",
    title: "AI Integration & Analytics",
    description: "یکپارچه‌سازی هوش مصنوعی در پلتفرم",
    features: [
      "AI Copilot — دستیار هوشمند",
      "AI Analytics — تحلیل پیشرفته داده",
      "AI Predictions — مدل‌های پیش‌بینی",
      "Root Cause Analysis (RCA)",
      "ارائه‌دهندگان AI (OpenAI, Anthropic, etc)",
    ],
    fixes: [
      "بهبود پایداری WebSocket connections",
      "رفع مشکل Race Condition در MQTT",
    ],
  },
  {
    version: "v1.0.0",
    date: "۱۴۰۴/۰۳/۲۰",
    type: "major",
    title: "نسخه اولیه پلتفرم",
    description: "اولین نسخه قابل ارائه FactoryOS",
    features: [
      "مدیریت کارخانه‌ها (Multi-Tenant)",
      "مدیریت کاربران و نقش‌ها",
      "داشبورد مدیریتی",
      "اتصال به PLC و MQTT",
      "مانیتورینگ لحظه‌ای",
      "مدیریت Tagها",
      "مدیریت اتصالات",
      "مرکز امنیت",
      "مدیریت بک‌آپ",
      "مرکز لاگ‌ها",
    ],
    improvements: [
      "بهینه‌سازی اولیه عملکرد",
      "رعایت استانداردهای امنیتی پایه",
    ],
  },
];

const typeConfig: Record<string, { label: string; variant: "default" | "info" | "success" }> = {
  major: { label: "Major", variant: "default" },
  minor: { label: "Minor", variant: "info" },
  patch: { label: "Patch", variant: "success" },
};

export default function ReleaseNotesPage() {
  return (
    <AppShell>
      <div className="space-y-6 p-4 lg:p-6 max-w-4xl mx-auto">
        <div>
          <Breadcrumb items={[{ label: "نسخه‌ها" }]} />
          <div className="flex items-center justify-between mt-2">
            <div>
              <h1 className="text-2xl font-bold">تاریخچه نسخه‌ها</h1>
              <p className="text-sm text-muted-foreground">تمامی نسخه‌های منتشر شده FactoryOS</p>
            </div>
            <Badge variant="default">آخرین نسخه: v1.2.0</Badge>
          </div>
        </div>

        <div className="space-y-4">
          {RELEASES.map((release, i) => (
            <Card key={release.version}>
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <div className="flex items-center gap-3">
                      <Badge variant={typeConfig[release.type].variant} size="md">{release.version}</Badge>
                      <span className="text-xs text-muted-foreground flex items-center gap-1">
                        <Clock className="h-3 w-3" /> {release.date}
                      </span>
                    </div>
                    <CardTitle className="text-lg">{release.title}</CardTitle>
                    <CardDescription>{release.description}</CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <div className="flex items-center gap-2 text-sm font-medium text-green-600 mb-2">
                    <Sparkles className="h-4 w-4" /> قابلیت‌های جدید
                  </div>
                  <ul className="space-y-1">
                    {release.features.map((f, j) => (
                      <li key={j} className="flex items-start gap-2 text-sm text-muted-foreground">
                        <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-green-500 shrink-0" />
                        {f}
                      </li>
                    ))}
                  </ul>
                </div>

                {release.improvements && release.improvements.length > 0 && (
                  <div>
                    <div className="flex items-center gap-2 text-sm font-medium text-blue-600 mb-2">
                      <ArrowUp className="h-4 w-4" /> بهبودها
                    </div>
                    <ul className="space-y-1">
                      {release.improvements.map((imp, j) => (
                        <li key={j} className="flex items-start gap-2 text-sm text-muted-foreground">
                          <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-blue-500 shrink-0" />
                          {imp}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {release.fixes && release.fixes.length > 0 && (
                  <div>
                    <div className="flex items-center gap-2 text-sm font-medium text-amber-600 mb-2">
                      <Bug className="h-4 w-4" /> رفع باگ‌ها
                    </div>
                    <ul className="space-y-1">
                      {release.fixes.map((fix, j) => (
                        <li key={j} className="flex items-start gap-2 text-sm text-muted-foreground">
                          <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-amber-500 shrink-0" />
                          {fix}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
