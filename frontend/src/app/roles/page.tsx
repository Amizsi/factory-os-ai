"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { rolesAPI, permissionsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { StatusBadge } from "@/components/ui/badge";
import { toast } from "react-hot-toast";
import { Shield, Check, X, ChevronLeft } from "lucide-react";

export default function RolesPage() {
  const [selectedRole, setSelectedRole] = useState<any>(null);

  const { data: roles, isLoading } = useQuery({
    queryKey: ["roles"],
    queryFn: () => rolesAPI.list().then((r) => r.data?.data || r.data || []),
  });

  const { data: permGroups } = useQuery({
    queryKey: ["permission-groups"],
    queryFn: () => permissionsAPI.groups().then((r) => r.data),
  });

  const { data: rolePermissions } = useQuery({
    queryKey: ["role-permissions", selectedRole?.id],
    queryFn: () => rolesAPI.permissions(selectedRole.id).then((r) => r.data),
    enabled: !!selectedRole,
  });

  const updatePerms = useMutation({
    mutationFn: (data: any) => rolesAPI.updatePermissions(selectedRole.id, data),
    onSuccess: () => { toast.success("مجوزها ذخیره شد"); },
  });

  const roleList = Array.isArray(roles) ? roles : [];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">نقش‌ها و مجوزها</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Role List */}
          <Card className="lg:col-span-1">
            <CardHeader>
              <CardTitle>نقش‌ها</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-1">
                {roleList.map((role: any) => (
                  <button key={role.id}
                    onClick={() => setSelectedRole(role)}
                    className={`w-full flex items-center gap-3 rounded-lg px-3 py-2.5 text-right text-sm transition-colors ${
                      selectedRole?.id === role.id ? "bg-primary/10 text-primary" : "hover:bg-muted"
                    }`}>
                    <Shield className="h-4 w-4 shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="font-medium truncate">{role.name}</p>
                      <p className="text-xs text-muted-foreground">{role.user_count || 0} کاربر</p>
                    </div>
                    <ChevronLeft className="h-4 w-4 opacity-50" />
                  </button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Permission Matrix */}
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>
                {selectedRole ? `مجوزهای ${selectedRole.name}` : "یک نقش را انتخاب کنید"}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {selectedRole ? (
                <div className="space-y-6">
                  {permGroups?.map((group: any) => (
                    <div key={group.group}>
                      <h4 className="text-sm font-medium text-muted-foreground mb-2">{group.group}</h4>
                      <div className="space-y-1">
                        {group.permissions.map((perm: any) => {
                          const granted = rolePermissions?.find((rp: any) => rp.code === perm.code);
                          const isGranted = granted?.is_granted ?? false;
                          return (
                            <div key={perm.code} className="flex items-center justify-between rounded-lg px-3 py-2 hover:bg-muted">
                              <div>
                                <p className="text-sm">{perm.name}</p>
                                <p className="text-xs text-muted-foreground">{perm.code}</p>
                              </div>
                              <button
                                onClick={() => {
                                  const current = rolePermissions || [];
                                  const existing = current.find((rp: any) => rp.code === perm.code);
                                  const newPerms = existing
                                    ? current.map((rp: any) => rp.code === perm.code ? { ...rp, is_granted: !rp.is_granted } : rp)
                                    : [...current, { code: perm.code, permission_id: perm.id, is_granted: true, is_denied: false }];
                                  // Update locally would need mutation
                                  updatePerms.mutate(newPerms);
                                }}
                                className={`h-7 w-7 rounded-md flex items-center justify-center ${
                                  isGranted ? "bg-green-100 text-green-700" : "bg-muted text-muted-foreground"
                                }`}>
                                {isGranted ? <Check className="h-4 w-4" /> : <X className="h-4 w-4" />}
                              </button>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                  <Button onClick={() => updatePerms.mutate(rolePermissions || [])} className="mt-4">
                    ذخیره مجوزها
                  </Button>
                </div>
              ) : (
                <p className="text-muted-foreground text-center py-12">یک نقش را از لیست انتخاب کنید</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
