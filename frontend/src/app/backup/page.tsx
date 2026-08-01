"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { Progress } from "@/components/ui/progress";
import { Database, Download, Upload, Clock, CheckCircle, AlertTriangle, RefreshCw } from "lucide-react";
import toast from "react-hot-toast";

export default function BackupPage() {
  const [backingUp, setBackingUp] = useState(false);

  const backups = [
    { id: "1", name: "Auto-Backup ۱۴۰۴/۰۵/۰۱", size: "۲.۴ GB", type: "اتوماتیک", date: "۱۴۰۴/۰۵/۰۱ - ۰۳:۰۰", status: "active" },
    { id: "2", name: "Pre-Update Backup", size: "۲.۳ GB", type: "دستی", date: "۱۴۰۴/۰۴/۳۰ - ۱۴:۲۲", status: "active" },
    { id: "3", name: "Weekly Backup", size: "۲.۴ GB", type: "اتوماتیک", date: "۱۴۰۴/۰۴/۲۴ - ۰۳:۰۰", status: "active" },
    { id: "4", name: "Manual Snapshot", size: "۲.۱ GB", type: "دستی", date: "۱۴۰۴/۰۴/۱۵ - ۱۰:۰۰", status: "active" },
  ];

  const handleBackup = () => {
    setBackingUp(true);
    setTimeout(() => { setBackingUp(false); toast.success("بک‌آپ با موفقیت ایجاد شد"); }, 2000);
  };

  return (
    <AppShell>
      <div className="space-y-6 p-4 lg:p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">مدیریت بک‌آپ</h1>
            <p className="text-sm text-muted-foreground mt-1">پشتیبان‌گیری و بازیابی اطلاعات</p>
          </div>
          <Button onClick={handleBackup} loading={backingUp} icon={<Database className="h-4 w-4" />}>
            ایجاد بک‌آپ جدید
          </Button>
        </div>

        {/* Status Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card>
            <CardContent className="p-5 flex items-center gap-4">
              <div className="rounded-full bg-green-100 dark:bg-green-900/20 p-3">
                <CheckCircle className="h-6 w-6 text-green-600" />
              </div>
              <div>
                <p className="text-2xl font-bold tabular-nums">۱۲</p>
                <p className="text-xs text-muted-foreground">بک‌آپ فعال</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5 flex items-center gap-4">
              <div className="rounded-full bg-blue-100 dark:bg-blue-900/20 p-3">
                <Database className="h-6 w-6 text-blue-600" />
              </div>
              <div>
                <p className="text-2xl font-bold tabular-nums">۲۸.۵ GB</p>
                <p className="text-xs text-muted-foreground">حجم کل</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5 flex items-center gap-4">
              <div className="rounded-full bg-amber-100 dark:bg-amber-900/20 p-3">
                <Clock className="h-6 w-6 text-amber-600" />
              </div>
              <div>
                <p className="text-2xl font-bold tabular-nums">روزانه</p>
                <p className="text-xs text-muted-foreground">برنامه بک‌آپ</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-5 flex items-center gap-4">
              <div className="rounded-full bg-purple-100 dark:bg-purple-900/20 p-3">
                <RefreshCw className="h-6 w-6 text-purple-600" />
              </div>
              <div>
                <p className="text-2xl font-bold tabular-nums">۹۹.۹٪</p>
                <p className="text-xs text-muted-foreground">موفقیت</p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Backup Schedule */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <Card>
            <CardHeader><CardTitle>برنامه بک‌آپ خودکار</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm">بک‌آپ روزانه</span>
                <label className="relative inline-flex h-6 w-11 items-center rounded-full bg-primary cursor-pointer has-[:checked]:bg-primary">
                  <input type="checkbox" defaultChecked className="sr-only peer" />
                  <span className="h-4 w-4 rounded-full bg-white shadow-sm transition-all peer-checked:translate-x-5" />
                </label>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">نگهداری ۳۰ روز</span>
                <label className="relative inline-flex h-6 w-11 items-center rounded-full bg-primary cursor-pointer has-[:checked]:bg-primary">
                  <input type="checkbox" defaultChecked className="sr-only peer" />
                  <span className="h-4 w-4 rounded-full bg-white shadow-sm transition-all peer-checked:translate-x-5" />
                </label>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm">Snapshot قبل از به‌روزرسانی</span>
                <label className="relative inline-flex h-6 w-11 items-center rounded-full bg-primary cursor-pointer has-[:checked]:bg-primary">
                  <input type="checkbox" defaultChecked className="sr-only peer" />
                  <span className="h-4 w-4 rounded-full bg-white shadow-sm transition-all peer-checked:translate-x-5" />
                </label>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>فضای مصرفی</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <Progress value={35} variant="default" size="lg" showLabel label="۲۸.۵GB از ۸۰GB" />
              <div className="grid grid-cols-2 gap-4 text-sm pt-2">
                <div className="flex items-center gap-2">
                  <div className="h-3 w-3 rounded bg-primary" />
                  <span className="text-muted-foreground">دیتابیس</span>
                  <span className="font-medium mr-auto">۱۸.۲GB</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="h-3 w-3 rounded bg-green-500" />
                  <span className="text-muted-foreground">فایل‌ها</span>
                  <span className="font-medium mr-auto">۶.۸GB</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="h-3 w-3 rounded bg-amber-500" />
                  <span className="text-muted-foreground">تنظیمات</span>
                  <span className="font-medium mr-auto">۲.۱GB</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="h-3 w-3 rounded bg-purple-500" />
                  <span className="text-muted-foreground">لاگ‌ها</span>
                  <span className="font-medium mr-auto">۱.۴GB</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Backup List */}
        <Card>
          <CardHeader>
            <CardTitle>بک‌آپ‌ها</CardTitle>
            <CardDescription>لیست بک‌آپ‌های موجود</CardDescription>
          </CardHeader>
          <CardContent>
            <DataTable
              data={backups}
              columns={[
                { key: "name", title: "نام" },
                { key: "size", title: "حجم" },
                { key: "type", title: "نوع" },
                { key: "date", title: "تاریخ" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "actions", title: "عملیات", render: () => (
                  <div className="flex items-center gap-2">
                    <Button size="xs" variant="ghost" icon={<Download className="h-3 w-3" />} />
                    <Button size="xs" variant="ghost" icon={<Upload className="h-3 w-3" />} />
                  </div>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
