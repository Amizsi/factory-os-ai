"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { usersAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, User } from "lucide-react";

export default function UsersPage() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["users", search],
    queryFn: () => usersAPI.list({ search }).then((r) => r.data),
  });

  const users = data?.data || data || [];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مدیریت کاربران</h1>

        <DataTable
          data={Array.isArray(users) ? users : []}
          loading={isLoading}
          searchPlaceholder="جستجوی کاربر..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/users/${item.id}`}
          actions={
            <Button onClick={() => window.location.href = "/users/new"}>
              <Plus className="h-4 w-4" /> کاربر جدید
            </Button>
          }
          columns={[
            { key: "full_name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-sm font-bold">
                  {item.full_name?.charAt(0) || "U"}
                </div>
                <div>
                  <p className="font-medium">{item.full_name}</p>
                  <p className="text-xs text-muted-foreground">{item.email}</p>
                </div>
              </div>
            )},
            { key: "role_name", title: "نقش" },
            { key: "is_locked", title: "وضعیت", render: (item) => (
              item.is_locked ? <StatusBadge status="locked" /> : <StatusBadge status={item.is_active ? "active" : "inactive"} />
            )},
            { key: "mfa_enabled", title: "۲FA", render: (item) => item.mfa_enabled ? "✅" : "❌" },
            { key: "last_login", title: "آخرین ورود", render: (item) => item.last_login ? new Date(item.last_login).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
