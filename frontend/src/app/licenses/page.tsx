"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { BadgeCheck, Plus } from "lucide-react";

export default function LicensesPage() {
  const licenses = [
    { tenant: "فولاد", plan: "طلایی", start: "۱۴۰۴/۰۱/۰۱", end: "۱۴۰۶/۰۱/۰۱", status: "active", days: "۱۵۶", users: "۴۲" },
    { tenant: "سیمان", plan: "نقره‌ای", start: "۱۴۰۴/۰۶/۱۵", end: "۱۴۰۵/۰۶/۱۵", status: "active", days: "۲۱", users: "۱۸" },
    { tenant: "پتروشیمی", plan: "طلایی", start: "۱۴۰۳/۰۱/۰۱", end: "۱۴۰۵/۰۳/۲۰", status: "grace_period", days: "۰", users: "۸۵" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">لایسنس‌ها</h1>
          <Button><Plus className="h-4 w-4" /> لایسنس جدید</Button>
        </div>

        <DataTable
          data={licenses}
          columns={[
            { key: "tenant", title: "کارخانه" },
            { key: "plan", title: "پلن" },
            { key: "end", title: "انقضا" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "days", title: "روز مانده" },
            { key: "users", title: "کاربران" },
            { key: "actions", title: "عملیات", render: () => <Button size="sm" variant="outline">تمدید</Button> },
          ]}
        />
      </div>
    </AppShell>
  );
}
