"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs } from "@/components/ui/tabs";
import { MetricsCard } from "@/components/ui/metrics-card";
import { DataTable } from "@/components/ui/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { useLicenseStore, type LicensePlan } from "@/stores/license-store";
import { useFeatureFlagStore } from "@/stores/feature-flags";
import { usePortalStore } from "@/stores/portal-store";
import { PermissionGate } from "@/components/layout/permission-gate";
import {
  Factory, Users, BadgeCheck, Puzzle, Flag, Shield,
  Server, Activity, Settings, Globe, Download, RefreshCw,
} from "lucide-react";

export default function AdminPage() {
  const [tab, setTab] = useState("overview");

  const tabs = [
    { id: "overview", label: "نمای کلی" },
    { id: "factories", label: "کارخانه‌ها" },
    { id: "licenses", label: "لایسنس‌ها" },
    { id: "features", label: "Feature Flags" },
    { id: "modules", label: "ماژول‌ها" },
    { id: "health", label: "سلامت سیستم" },
  ];

  return (
    <PermissionGate permission="superuser" showError>
      <AppShell>
        <div className="space-y-6 p-4 lg:p-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold">مرکز مدیریت سوپرادمین</h1>
              <p className="text-sm text-muted-foreground mt-1">مدیریت کامل پلتفرم FactoryOS</p>
            </div>
            <Button variant="outline" size="sm" icon={<RefreshCw className="h-4 w-4" />}>
              بروزرسانی
            </Button>
          </div>

          <Tabs tabs={tabs} activeTab={tab} onChange={setTab} variant="pills" />

          {tab === "overview" && <AdminOverview />}
          {tab === "factories" && <AdminFactories />}
          {tab === "licenses" && <AdminLicenses />}
          {tab === "features" && <AdminFeatures />}
          {tab === "modules" && <AdminModules />}
          {tab === "health" && <AdminHealth />}
        </div>
      </AppShell>
    </PermissionGate>
  );
}

function AdminOverview() {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricsCard title="کارخانه‌ها" value={12} icon={<Factory className="h-5 w-5" />} description="۴ در حال بررسی" trend={8} />
        <MetricsCard title="کاربران" value={1248} icon={<Users className="h-5 w-5" />} description="۱۵۶ فعال امروز" trend={12} />
        <MetricsCard title="لایسنس فعال" value={11} icon={<BadgeCheck className="h-5 w-5" />} description="۱ منقضی شده" />
        <MetricsCard title="سرورها" value={8} icon={<Server className="h-5 w-5" />} description="همگی آنلاین" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <CardHeader><CardTitle>وضعیت لایسنس‌ها</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={[
                { factory: "فولاد اهواز", plan: "Enterprise", status: "active", end: "۱۴۰۶/۰۱/۰۱", users: 42 },
                { factory: "سیمان تهران", plan: "Professional", status: "active", end: "۱۴۰۵/۰۶/۱۵", users: 18 },
                { factory: "پتروشیمی", plan: "Enterprise", status: "grace_period", end: "۱۴۰۵/۰۳/۲۰", users: 85 },
                { factory: "خودروسازی", plan: "Trial", status: "active", end: "۱۴۰۴/۰۸/۰۱", users: 156 },
              ]}
              columns={[
                { key: "factory", title: "کارخانه" },
                { key: "plan", title: "پلن" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "end", title: "انقضا" },
              ]}
            />
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>فعالیت اخیر</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { action: "کارخانه جدید ثبت شد", detail: "سیمان تهران", time: "۱۰ دقیقه پیش" },
                { action: "لایسنس تمدید شد", detail: "فولاد اهواز", time: "۱ ساعت پیش" },
                { action: "ماژول AI فعال شد", detail: "پتروشیمی", time: "۳ ساعت پیش" },
                { action: "Feature Flag تغییر کرد", detail: "SSO", time: "۵ ساعت پیش" },
                { action: "به‌روزرسانی نسخه", detail: "v۱.۲.۰", time: "دیروز" },
              ].map((item, i) => (
                <div key={i} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                  <div>
                    <p className="text-sm">{item.action}</p>
                    <p className="text-xs text-muted-foreground">{item.detail}</p>
                  </div>
                  <span className="text-xs text-muted-foreground">{item.time}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function AdminFactories() {
  const factories = [
    { id: "1", name: "فولاد اهواز", location: "اهواز", users: 42, status: "active", plan: "Enterprise" as LicensePlan, modules: 6 },
    { id: "2", name: "سیمان تهران", location: "تهران", users: 18, status: "active", plan: "Professional" as LicensePlan, modules: 4 },
    { id: "3", name: "پتروشیمی بندر امام", location: "بندر امام", users: 85, status: "active", plan: "Enterprise" as LicensePlan, modules: 8 },
    { id: "4", name: "خودروسازی تبریز", location: "تبریز", users: 156, status: "trial", plan: "Trial" as LicensePlan, modules: 3 },
  ];

  return (
    <Card>
      <CardHeader>
        <CardTitle>مدیریت کارخانه‌ها</CardTitle>
        <CardDescription>۱۲ کارخانه در سیستم ثبت شده است</CardDescription>
      </CardHeader>
      <CardContent>
        <DataTable
          data={factories}
          columns={[
            { key: "name", title: "نام" },
            { key: "location", title: "موقعیت" },
            { key: "users", title: "کاربران" },
            { key: "plan", title: "پلن" },
            { key: "modules", title: "ماژول‌ها" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "actions", title: "عملیات", render: () => <Button size="sm" variant="outline">مدیریت</Button> },
          ]}
        />
      </CardContent>
    </Card>
  );
}

function AdminLicenses() {
  const { license, isExpired, daysRemaining } = useLicenseStore();

  return (
    <div className="space-y-4">
      <Card>
        <CardHeader><CardTitle>لایسنس فعلی</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { label: "پلن", value: license?.plan },
              { label: "وضعیت", value: license?.status },
              { label: "روز باقی‌مانده", value: daysRemaining() },
              { label: "کاربران", value: `${license?.maxUsers}` },
              { label: "خطوط تولید", value: `${license?.maxProductionLines}` },
              { label: "PLC", value: `${license?.maxPLCs}` },
              { label: "فضای ذخیره‌سازی", value: `${license?.maxStorage}GB` },
              { label: "API Calls/روز", value: `${license?.maxApiCalls?.toLocaleString()}` },
            ].map((i) => (
              <div key={i.label} className="rounded-lg bg-muted/50 p-3">
                <p className="text-xs text-muted-foreground">{i.label}</p>
                <p className="text-lg font-bold mt-0.5">{i.value ?? "—"}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>ماژول‌های لایسنس</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {license?.modules.map((m) => (
              <div key={m.key} className="flex items-center gap-2 rounded-lg border border-border p-3">
                <div className={`h-2 w-2 rounded-full ${m.enabled ? "bg-green-500" : "bg-red-500"}`} />
                <span className="text-sm">{m.name}</span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function AdminFeatures() {
  const { flags, toggleFlag, isEnabled } = useFeatureFlagStore();

  return (
    <Card>
      <CardHeader>
        <CardTitle>Feature Flag Management</CardTitle>
        <CardDescription>فعال/غیرفعال کردن قابلیت‌های سیستم</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {flags.map((flag) => (
            <div key={flag.id} className="flex items-center justify-between rounded-lg border border-border p-4">
              <div>
                <p className="text-sm font-medium">{flag.name}</p>
                <p className="text-xs text-muted-foreground">{flag.description}</p>
              </div>
              <label className="relative inline-flex h-6 w-11 items-center rounded-full cursor-pointer transition-colors"
                style={{ backgroundColor: flag.enabled ? "hsl(var(--primary))" : "hsl(var(--muted))" }}>
                <input
                  type="checkbox"
                  checked={flag.enabled}
                  onChange={() => toggleFlag(flag.key)}
                  className="sr-only peer"
                />
                <span className="h-4 w-4 rounded-full bg-white shadow-sm transition-transform peer-checked:translate-x-5" />
              </label>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}

function AdminModules() {
  const { license } = useLicenseStore();
  const { portals } = usePortalStore();

  return (
    <Card>
      <CardHeader>
        <CardTitle>ماژول‌های سیستم</CardTitle>
        <CardDescription>مدیریت ماژول‌های فعال و موجود</CardDescription>
      </CardHeader>
      <CardContent>
        <DataTable
          data={[
            { name: "هسته اصلی", key: "core", status: "active", portals: 5 },
            { name: "هوش مصنوعی", key: "ai", status: "active", portals: 4 },
            { name: "گزارش‌ها", key: "reports", status: "active", portals: 2 },
            { name: "تحلیل داده", key: "analytics", status: "active", portals: 1 },
            { name: "انبار", key: "inventory", status: "inactive", portals: 2 },
            { name: "منابع انسانی", key: "hr", status: "inactive", portals: 1 },
            { name: "کنترل کیفیت", key: "quality", status: "inactive", portals: 2 },
            { name: "انرژی", key: "energy", status: "inactive", portals: 1 },
          ]}
          columns={[
            { key: "name", title: "ماژول" },
            { key: "key", title: "کلید" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "portals", title: "پورتال‌ها" },
            { key: "actions", title: "عملیات", render: () => <Button size="sm" variant="outline">مدیریت</Button> },
          ]}
        />
      </CardContent>
    </Card>
  );
}

function AdminHealth() {
  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "CPU", value: "۴۵٪", status: "good" },
          { label: "RAM", value: "۶۲٪", status: "warning" },
          { label: "Disk", value: "۲۸٪", status: "good" },
          { label: "Network", value: "۱۲٪", status: "good" },
        ].map((m) => (
          <Card key={m.label}>
            <CardContent className="p-4 flex items-center justify-between">
              <span className="text-sm text-muted-foreground">{m.label}</span>
              <div className="flex items-center gap-2">
                <span className="text-lg font-bold">{m.value}</span>
                <div className={`h-2 w-2 rounded-full ${m.status === "good" ? "bg-green-500" : "bg-amber-500"}`} />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
      <Card>
        <CardHeader><CardTitle>سرویس‌های سیستمی</CardTitle></CardHeader>
        <CardContent>
          <DataTable
            data={[
              { service: "API Gateway", status: "active", uptime: "۹۹.۹۹٪", version: "v۲.۴.۱" },
              { service: "Database", status: "active", uptime: "۱۰۰٪", version: "PostgreSQL 16" },
              { service: "Redis Cache", status: "active", uptime: "۱۰۰٪", version: "v۷.۲" },
              { service: "Message Queue", status: "active", uptime: "۹۹.۹۵٪", version: "RabbitMQ ۳.۱۳" },
              { service: "Backup Service", status: "active", uptime: "۹۹.۹۹٪", version: "v۱.۰" },
            ]}
            columns={[
              { key: "service", title: "سرویس" },
              { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
              { key: "uptime", title: "Uptime" },
              { key: "version", title: "نسخه" },
            ]}
          />
        </CardContent>
      </Card>
    </div>
  );
}
