"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { ShieldCheck, Key, Globe, Fingerprint, Lock } from "lucide-react";

export default function SecurityPage() {
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مرکز امنیت</h1>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Lock className="h-5 w-5" /> خط مشی رمز عبور</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              {[
                { label: "حداقل طول", value: "۸" },
                { label: "نیاز به حرف بزرگ", value: "بله" },
                { label: "نیاز به عدد", value: "بله" },
                { label: "نیاز به کاراکتر ویژه", value: "بله" },
                { label: "تاریخچه", value: "۵ رمز آخر" },
                { label: "اعتبار رمز", value: "۹۰ روز" },
              ].map((item) => (
                <div key={item.label} className="flex justify-between py-1">
                  <span className="text-sm">{item.label}</span>
                  <span className="text-sm font-medium">{item.value}</span>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Fingerprint className="h-5 w-5" /> خط مشی نشست</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              {[
                { label: "نشست هم‌زمان", value: "۳" },
                { label: "انقضای نشست", value: "۳۰ دقیقه" },
                { label: "انقضای بیکاری", value: "۱۵ دقیقه" },
                { label: "یادآوری دستگاه", value: "۳۰ روز" },
              ].map((item) => (
                <div key={item.label} className="flex justify-between py-1">
                  <span className="text-sm">{item.label}</span>
                  <span className="text-sm font-medium">{item.value}</span>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Globe className="h-5 w-5" /> IP Whitelist</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-2">
              {["10.0.0.0/24", "192.168.1.100", "185.12.34.0/24"].map((ip) => (
                <div key={ip} className="flex items-center justify-between rounded-lg border border-border p-3">
                  <code className="text-sm">{ip}</code>
                  <Button size="sm" variant="ghost">حذف</Button>
                </div>
              ))}
              <div className="flex items-center gap-2 pt-2">
                <Input placeholder="آدرس IP..." className="max-w-xs" />
                <Button size="sm">افزودن</Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
