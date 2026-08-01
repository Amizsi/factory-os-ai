"use client";
import { useWorkspaceStore } from "@/stores/workspace-store";
import { Card, CardContent, CardHeader, CardTitle } from "../ui/card";
import { Select } from "../ui/select";
import { Tabs } from "../ui/tabs";
import { Separator } from "../ui/separator";
import { Button } from "../ui/button";
import { useState } from "react";
import { Settings, Monitor, Layout, Type, Home, Palette, Eye } from "lucide-react";

export function WorkspaceSettings() {
  const ws = useWorkspaceStore();
  const [tab, setTab] = useState("appearance");

  const tabs = [
    { id: "appearance", label: "ظاهر", icon: <Eye className="h-4 w-4" /> },
    { id: "layout", label: "چیدمان", icon: <Layout className="h-4 w-4" /> },
    { id: "dashboard", label: "داشبورد", icon: <Monitor className="h-4 w-4" /> },
  ];

  return (
    <div className="space-y-6">
      <Tabs tabs={tabs} activeTab={tab} onChange={setTab} variant="pills" />

      {tab === "appearance" && (
        <div className="space-y-6">
          <Card>
            <CardHeader><CardTitle>تم و رنگ</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <Select
                label="حالت نمایش"
                value={ws.themeMode}
                onChange={(e) => ws.setThemeMode(e.target.value as any)}
                options={[
                  { value: "light", label: "روشن" },
                  { value: "dark", label: "تاریک" },
                  { value: "system", label: "سیستم" },
                ]}
              />
              <Select
                label="رنگ اصلی"
                value={ws.primaryColor}
                onChange={(e) => ws.setPrimaryColor(e.target.value)}
                options={[
                  { value: "blue", label: "آبی" },
                  { value: "violet", label: "بنفش" },
                  { value: "green", label: "سبز" },
                  { value: "amber", label: "کهربایی" },
                  { value: "rose", label: "رز" },
                ]}
              />
              <Select
                label="گردی گوشه‌ها"
                value={ws.borderRadius}
                onChange={(e) => ws.setBorderRadius(e.target.value as any)}
                options={[
                  { value: "sm", label: "کم" },
                  { value: "md", label: "متوسط" },
                  { value: "lg", label: "زیاد" },
                  { value: "xl", label: "خیلی زیاد" },
                ]}
              />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>متن و تایپوگرافی</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <Select
                label="اندازه قلم"
                value={ws.fontSize}
                onChange={(e) => ws.setFontSize(e.target.value as any)}
                options={[
                  { value: "small", label: "کوچک" },
                  { value: "medium", label: "متوسط" },
                  { value: "large", label: "بزرگ" },
                ]}
              />
            </CardContent>
          </Card>
        </div>
      )}

      {tab === "layout" && (
        <Card>
          <CardHeader><CardTitle>تنظیمات چیدمان</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <Select
              label="پهنای سایدبار"
              value={ws.sidebarWidth}
              onChange={(e) => ws.setSidebarWidth(e.target.value as any)}
              options={[
                { value: "narrow", label: "باریک" },
                { value: "default", label: "پیش‌فرض" },
                { value: "wide", label: "عریض" },
              ]}
            />
            <Select
              label="فشردگی صفحه"
              value={ws.layout}
              onChange={(e) => ws.setLayout(e.target.value as any)}
              options={[
                { value: "compact", label: "فشرده" },
                { value: "default", label: "پیش‌فرض" },
                { value: "comfortable", label: "راحت" },
              ]}
            />
          </CardContent>
        </Card>
      )}

      {tab === "dashboard" && (
        <Card>
          <CardHeader><CardTitle>صفحه اصلی</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <Select
              label="صفحه پیش‌فرض"
              value={ws.homePage}
              onChange={(e) => ws.setHomePage(e.target.value)}
              options={[
                { value: "/dashboard", label: "داشبورد" },
                { value: "/factories", label: "کارخانه‌ها" },
                { value: "/monitoring", label: "مانیتورینگ" },
                { value: "/analytics", label: "تحلیل‌ها" },
              ]}
            />
            <p className="text-xs text-muted-foreground">
              این صفحه هنگام ورود به سیستم نمایش داده می‌شود.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
