"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { Tabs } from "@/components/ui/tabs";
import { Separator } from "@/components/ui/separator";
import { useWorkspaceStore } from "@/stores/workspace-store";
import toast from "react-hot-toast";
import { Settings, Palette, Globe, Bell, Mail, Smartphone, Monitor, Layout, Eye, Type } from "lucide-react";

export default function SettingsPage() {
  const ws = useWorkspaceStore();
  const [saving, setSaving] = useState(false);
  const [tab, setTab] = useState("general");

  const tabs = [
    { id: "general", label: "عمومی", icon: <Settings className="h-4 w-4" /> },
    { id: "appearance", label: "ظاهر", icon: <Eye className="h-4 w-4" /> },
    { id: "workspace", label: "فضای کار", icon: <Layout className="h-4 w-4" /> },
    { id: "email", label: "ایمیل", icon: <Mail className="h-4 w-4" /> },
  ];

  const handleSave = () => {
    setSaving(true);
    setTimeout(() => { toast.success("تنظیمات ذخیره شد"); setSaving(false); }, 500);
  };

  return (
    <AppShell>
      <div className="max-w-4xl mx-auto space-y-6 p-4 lg:p-6">
        <div>
          <h1 className="text-2xl font-bold">تنظیمات</h1>
          <p className="text-sm text-muted-foreground mt-1">مدیریت تنظیمات سیستم و فضای کاربری</p>
        </div>

        <Tabs tabs={tabs} activeTab={tab} onChange={setTab} />

        {tab === "general" && (
          <div className="space-y-6">
            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><Globe className="h-5 w-5" /> محلی‌سازی</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <Input label="زبان" defaultValue="فارسی" />
                  <Select label="منطقه زمانی" defaultValue="Asia/Tehran"
                    options={[
                      { value: "Asia/Tehran", label: "تهران (UTC+3:30)" },
                      { value: "UTC", label: "UTC" },
                      { value: "Asia/Dubai", label: "دبی (UTC+4)" },
                    ]}
                  />
                </div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><Bell className="h-5 w-5" /> اعلان‌ها</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div><p className="text-sm font-medium">اعلان‌های ایمیلی</p><p className="text-xs text-muted-foreground">دریافت اعلان‌ها از طریق ایمیل</p></div>
                  <label className="relative inline-flex h-6 w-11 items-center rounded-full bg-muted cursor-pointer has-[:checked]:bg-primary transition-colors">
                    <input type="checkbox" defaultChecked className="sr-only peer" />
                    <span className="h-4 w-4 rounded-full bg-white shadow-sm transition-all peer-checked:translate-x-5" />
                  </label>
                </div>
                <div className="flex items-center justify-between">
                  <div><p className="text-sm font-medium">اعلان‌های سیستمی</p><p className="text-xs text-muted-foreground">نمایش اعلان‌ها در سیستم</p></div>
                  <label className="relative inline-flex h-6 w-11 items-center rounded-full bg-muted cursor-pointer has-[:checked]:bg-primary transition-colors">
                    <input type="checkbox" defaultChecked className="sr-only peer" />
                    <span className="h-4 w-4 rounded-full bg-white shadow-sm transition-all peer-checked:translate-x-5" />
                  </label>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {tab === "appearance" && (
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Palette className="h-5 w-5" /> تنظیمات ظاهری</CardTitle></CardHeader>
            <CardContent className="space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <Select label="حالت نمایش" value={ws.themeMode} onChange={(e) => ws.setThemeMode(e.target.value as any)}
                  options={[
                    { value: "light", label: "روشن" },
                    { value: "dark", label: "تاریک" },
                    { value: "system", label: "سیستم" },
                  ]}
                />
                <Select label="رنگ اصلی" value={ws.primaryColor} onChange={(e) => ws.setPrimaryColor(e.target.value)}
                  options={[
                    { value: "blue", label: "آبی" },
                    { value: "violet", label: "بنفش" },
                    { value: "green", label: "سبز" },
                    { value: "amber", label: "کهربایی" },
                    { value: "rose", label: "رز" },
                  ]}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <Select label="اندازه قلم" value={ws.fontSize} onChange={(e) => ws.setFontSize(e.target.value as any)}
                  options={[
                    { value: "small", label: "کوچک" },
                    { value: "medium", label: "متوسط" },
                    { value: "large", label: "بزرگ" },
                  ]}
                />
                <Select label="گردی گوشه‌ها" value={ws.borderRadius} onChange={(e) => ws.setBorderRadius(e.target.value as any)}
                  options={[
                    { value: "sm", label: "کم" },
                    { value: "md", label: "متوسط" },
                    { value: "lg", label: "زیاد" },
                    { value: "xl", label: "خیلی زیاد" },
                  ]}
                />
              </div>
              <Separator />
              <div className="grid grid-cols-2 gap-4">
                <Input label="لوگو" type="file" />
                <Input label="فاوآیکون" type="file" />
              </div>
            </CardContent>
          </Card>
        )}

        {tab === "workspace" && (
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Layout className="h-5 w-5" /> فضای کار</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Select label="پهنای سایدبار" value={ws.sidebarWidth} onChange={(e) => ws.setSidebarWidth(e.target.value as any)}
                  options={[
                    { value: "narrow", label: "باریک" },
                    { value: "default", label: "پیش‌فرض" },
                    { value: "wide", label: "عریض" },
                  ]}
                />
                <Select label="فشردگی صفحه" value={ws.layout} onChange={(e) => ws.setLayout(e.target.value as any)}
                  options={[
                    { value: "compact", label: "فشرده" },
                    { value: "default", label: "پیش‌فرض" },
                    { value: "comfortable", label: "راحت" },
                  ]}
                />
              </div>
              <Select label="صفحه پیش‌فرض" value={ws.homePage} onChange={(e) => ws.setHomePage(e.target.value)}
                options={[
                  { value: "/dashboard", label: "داشبورد" },
                  { value: "/factories", label: "کارخانه‌ها" },
                  { value: "/monitoring", label: "مانیتورینگ" },
                ]}
              />
            </CardContent>
          </Card>
        )}

        {tab === "email" && (
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Mail className="h-5 w-5" /> تنظیمات ایمیل</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <Input label="SMTP Host" defaultValue="smtp.example.com" />
                <Input label="SMTP Port" defaultValue="587" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <Input label="کاربر" defaultValue="noreply@factoryos.com" type="email" />
                <Input label="رمز عبور" defaultValue="••••••" type="password" />
              </div>
            </CardContent>
          </Card>
        )}

        <div className="flex justify-end">
          <Button onClick={handleSave} loading={saving} className="w-32">ذخیره تنظیمات</Button>
        </div>
      </div>
    </AppShell>
  );
}
