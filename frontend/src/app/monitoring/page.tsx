"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { ChartCard } from "@/components/ui/chart";
import { Progress } from "@/components/ui/progress";
import { StatusBadge } from "@/components/ui/badge";
import { Tabs } from "@/components/ui/tabs";
import { Activity, Cpu, HardDrive, Wifi, Server, Database, CheckCircle, AlertTriangle, Clock, Users, Zap, Thermometer } from "lucide-react";

const CPU_DATA = Array.from({ length: 24 }, (_, i) => ({ name: `${i}:00`, value: Math.floor(Math.random() * 40 + 20) }));
const RAM_DATA = Array.from({ length: 24 }, (_, i) => ({ name: `${i}:00`, value: Math.floor(Math.random() * 30 + 40) }));

export default function MonitoringPage() {
  const [tab, setTab] = useState("overview");

  const services = [
    { name: "API Gateway", status: "active", latency: "۴۵ms", uptime: "۹۹.۹۷٪" },
    { name: "وب سرور", status: "active", latency: "۱۲ms", uptime: "۹۹.۹۹٪" },
    { name: "دیتابیس اصلی", status: "active", latency: "۳ms", uptime: "۱۰۰٪" },
    { name: "دیتابیس کش", status: "active", latency: "۱ms", uptime: "۹۹.۹۹٪" },
    { name: "صف پیام", status: "active", latency: "۰ms", uptime: "۹۹.۹۵٪" },
    { name: "MQTT Broker", status: "active", latency: "۸ms", uptime: "۹۹.۸۸٪" },
    { name: "Redis Cache", status: "active", latency: "۰.۵ms", uptime: "۱۰۰٪" },
    { name: "Backup Service", status: "active", latency: "—", uptime: "۹۹.۹۹٪" },
  ];

  const tabs = [
    { id: "overview", label: "نمای کلی" },
    { id: "services", label: "سرویس‌ها" },
    { id: "database", label: "دیتابیس" },
    { id: "health", label: "سلامت" },
  ];

  return (
    <AppShell>
      <div className="space-y-6 p-4 lg:p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">مانیتورینگ سیستم</h1>
            <p className="text-sm text-muted-foreground mt-1">وضعیت لحظه‌ای سرورها و سرویس‌ها</p>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <span className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
            <span className="text-muted-foreground">Live</span>
          </div>
        </div>

        <Tabs tabs={tabs} activeTab={tab} onChange={setTab} />

        {tab === "overview" && (
          <>
            {/* System Metrics */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <MetricsCard title="CPU" value="۴۵٪" icon={<Cpu className="h-5 w-5" />} description="8 Core · ۳.۲GHz" trend={-5} />
              <MetricsCard title="RAM" value="۶۲٪" icon={<HardDrive className="h-5 w-5" />} description="۳۲GB · ۲۰GB used" trend={8} />
              <MetricsCard title="Disk" value="۲۸٪" icon={<Database className="h-5 w-5" />} description="۵۰۰GB · ۱۴۰GB used" />
              <MetricsCard title="Network" value="۱۲٪" icon={<Wifi className="h-5 w-5" />} description="۱Gbps · ۱۲۰Mbps" trend={-2} />
            </div>

            {/* Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <ChartCard title="CPU" description="۲۴ ساعت اخیر" type="area" data={CPU_DATA} dataKey="value" height={200} showGrid={false} />
              <ChartCard title="RAM" description="۲۴ ساعت اخیر" type="area" data={RAM_DATA} dataKey="value" height={200} showGrid={false} />
            </div>

            {/* Services */}
            <Card>
              <CardHeader>
                <CardTitle>وضعیت سرویس‌ها</CardTitle>
                <CardDescription>تمام سرویس‌ها فعال هستند</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {services.map((svc) => (
                    <div key={svc.name} className="flex items-center justify-between p-3 rounded-lg border border-border">
                      <div className="flex items-center gap-3">
                        <CheckCircle className="h-5 w-5 text-green-500" />
                        <div>
                          <p className="text-sm font-medium">{svc.name}</p>
                          <p className="text-xs text-muted-foreground">Uptime: {svc.uptime}</p>
                        </div>
                      </div>
                      <div className="text-left">
                        <p className="text-sm font-medium tabular-nums">{svc.latency}</p>
                        <StatusBadge status={svc.status} />
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Quick Stats */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <Card>
                <CardContent className="p-4 flex items-center gap-3">
                  <Users className="h-8 w-8 text-blue-500" />
                  <div>
                    <p className="text-lg font-bold tabular-nums">۲۴</p>
                    <p className="text-xs text-muted-foreground">کاربران فعال</p>
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 flex items-center gap-3">
                  <Zap className="h-8 w-8 text-amber-500" />
                  <div>
                    <p className="text-lg font-bold tabular-nums">۱.۲K</p>
                    <p className="text-xs text-muted-foreground">درخواست/دقیقه</p>
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 flex items-center gap-3">
                  <Clock className="h-8 w-8 text-green-500" />
                  <div>
                    <p className="text-lg font-bold tabular-nums">۹۹.۹۷٪</p>
                    <p className="text-xs text-muted-foreground">Uptime</p>
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardContent className="p-4 flex items-center gap-3">
                  <AlertTriangle className="h-8 w-8 text-red-500" />
                  <div>
                    <p className="text-lg font-bold tabular-nums">۰</p>
                    <p className="text-xs text-muted-foreground">خطاهای فعال</p>
                  </div>
                </CardContent>
              </Card>
            </div>
          </>
        )}

        {tab === "database" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <Card>
              <CardHeader><CardTitle>مشخصات دیتابیس</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                {[
                  { label: "ورژن", value: "PostgreSQL 16.2" },
                  { label: "اندازه", value: "۱۵۶ GB" },
                  { label: "جدول‌ها", value: "۱۲۴" },
                  { label: "اتصالات همزمان", value: "۱۸" },
                  { label: "Query Rate", value: "۲۳۰/s" },
                  { label: "Cache Hit Ratio", value: "۹۷٪" },
                ].map((i) => (
                  <div key={i.label} className="flex justify-between py-1">
                    <span className="text-sm text-muted-foreground">{i.label}</span>
                    <span className="text-sm font-medium">{i.value}</span>
                  </div>
                ))}
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>وضعیت Replication</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                {[
                  { label: "Primary", status: "active" as const },
                  { label: "Replica 1", status: "active" as const },
                  { label: "Replica 2", status: "active" as const },
                  { label: "Backup Server", status: "active" as const },
                ].map((i) => (
                  <div key={i.label} className="flex items-center justify-between py-2">
                    <div className="flex items-center gap-2">
                      <Database className="h-4 w-4 text-muted-foreground" />
                      <span className="text-sm">{i.label}</span>
                    </div>
                    <StatusBadge status={i.status} />
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        )}

        {tab === "health" && (
          <div className="space-y-4">
            <Card>
              <CardHeader><CardTitle>سلامت سیستم</CardTitle></CardHeader>
              <CardContent className="space-y-6">
                {[
                  { label: "CPU", value: 45 },
                  { label: "RAM", value: 62 },
                  { label: "Disk I/O", value: 28 },
                  { label: "Network", value: 12 },
                  { label: "Database Connections", value: 35 },
                ].map((i) => (
                  <div key={i.label}>
                    <div className="flex justify-between text-sm mb-1">
                      <span>{i.label}</span>
                      <span className={i.value > 80 ? "text-red-500" : i.value > 60 ? "text-amber-500" : "text-green-500"}>
                        {i.value}%
                      </span>
                    </div>
                    <Progress
                      value={i.value}
                      variant={i.value > 80 ? "danger" : i.value > 60 ? "warning" : "success"}
                      size="lg"
                    />
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </AppShell>
  );
}
