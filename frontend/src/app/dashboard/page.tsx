"use client";
import { useAuthStore } from "@/stores/auth-store";
import { useWorkspaceStore } from "@/stores/workspace-store";
import { useNotificationStore } from "@/stores/notification-store";
import { useRouter } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { KPIWidget } from "@/components/ui/kpi-widget";
import { ChartCard } from "@/components/ui/chart";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import {
  Settings, Factory, Users, Activity, Bell, TrendingUp,
  BarChart3, Brain, Plus, Layout, Eye,
} from "lucide-react";

const CHART_DATA = [
  { name: "شنبه", value: 400 }, { name: "یکشنبه", value: 300 },
  { name: "دوشنبه", value: 600 }, { name: "سه‌شنبه", value: 800 },
  { name: "چهارشنبه", value: 500 }, { name: "پنجشنبه", value: 700 },
  { name: "جمعه", value: 200 },
];

export default function DashboardPage() {
  const { user } = useAuthStore();
  const { widgets } = useWorkspaceStore();
  const { notifications, unreadCount } = useNotificationStore();
  const router = useRouter();

  return (
    <div className="space-y-6 p-4 lg:p-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            خوش آمدید، {user?.full_name || "کاربر"} 👋
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            {new Date().toLocaleDateString("fa-IR", { weekday: "long", year: "numeric", month: "long", day: "numeric" })}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" icon={<Layout className="h-4 w-4" />} onClick={() => router.push("/settings/workspace")}>
            تنظیمات فضا
          </Button>
          <Button size="sm" icon={<Plus className="h-4 w-4" />}>
            ویجت جدید
          </Button>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricsCard
          title="کارخانه‌ها"
          value={12}
          trend={8}
          icon={<Factory className="h-5 w-5" />}
          description="کل کارخانه‌های فعال"
        />
        <MetricsCard
          title="کاربران"
          value={156}
          trend={12}
          icon={<Users className="h-5 w-5" />}
          description="کاربران فعال سیستم"
        />
        <MetricsCard
          title="تحلیل‌ها"
          value={1234}
          trend={-3}
          icon={<BarChart3 className="h-5 w-5" />}
          description="تحلیل انجام شده امروز"
        />
        <MetricsCard
          title="اعلان‌ها"
          value={unreadCount}
          trend={undefined}
          icon={<Bell className="h-5 w-5" />}
          description={`${notifications.length} کل اعلان`}
        />
      </div>

      {/* Widgets Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {widgets.map((widget) => {
          switch (widget.type) {
            case "stats":
              return (
                <KPIWidget
                  key={widget.id}
                  title="وضعیت سیستم"
                  value="۹۸٪"
                  unit="سلامت"
                  icon={<Activity className="h-5 w-5" />}
                  trend={2}
                  progress={98}
                  progressLabel="uptime"
                  status="success"
                  statusLabel="فعال"
                />
              );
            case "recent":
              return (
                <Card key={widget.id} className="md:col-span-2">
                  <CardHeader>
                    <CardTitle>فعالیت‌های اخیر</CardTitle>
                    <CardDescription>۱۰ فعالیت آخر سیستم</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {[
                        { action: "کارخانه جدید اضافه شد", time: "۲ دقیقه پیش", user: "مدیر سیستم", type: "create" },
                        { action: "لایسنس آپدیت شد", time: "۱۵ دقیقه پیش", user: "admin", type: "update" },
                        { action: "کاربر جدید دعوت شد", time: "۱ ساعت پیش", user: "مدیر", type: "invite" },
                        { action: "تحلیل هفتگی اجرا شد", time: "۳ ساعت پیش", user: "سیستم", type: "analyze" },
                        { action: "خطا در اتصال MQTT", time: "۵ ساعت پیش", user: "سیستم", type: "error" },
                      ].map((item, i) => (
                        <div key={i} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                          <div className="flex items-center gap-3">
                            <div className={cn(
                              "h-2 w-2 rounded-full",
                              item.type === "error" ? "bg-red-500" :
                              item.type === "create" ? "bg-green-500" :
                              item.type === "update" ? "bg-amber-500" : "bg-blue-500"
                            )} />
                            <div>
                              <p className="text-sm">{item.action}</p>
                              <p className="text-xs text-muted-foreground">{item.user}</p>
                            </div>
                          </div>
                          <span className="text-xs text-muted-foreground">{item.time}</span>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              );
            case "chart":
              return (
                <ChartCard
                  key={widget.id}
                  title="روند هفتگی"
                  description="تغییرات ۷ روز اخیر"
                  type="area"
                  data={CHART_DATA}
                  dataKey="value"
                  height={200}
                  showGrid={false}
                  className="md:col-span-2"
                />
              );
            case "notifications":
              return (
                <Card key={widget.id}>
                  <CardHeader>
                    <CardTitle>اعلان‌ها</CardTitle>
                    <CardDescription>{unreadCount} عدد خوانده نشده</CardDescription>
                  </CardHeader>
                  <CardContent>
                    {notifications.length === 0 ? (
                      <EmptyState title="اعلانی نیست" variant="default" />
                    ) : (
                      <div className="space-y-2">
                        {notifications.slice(0, 5).map((n) => (
                          <div key={n.id} className="flex items-start gap-2 p-2 rounded-lg hover:bg-muted">
                            <Bell className="h-4 w-4 text-muted-foreground mt-0.5" />
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium">{n.title}</p>
                              <p className="text-xs text-muted-foreground truncate">{n.message}</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </CardContent>
                </Card>
              );
            default:
              return null;
          }
        })}
      </div>
    </div>
  );
}
