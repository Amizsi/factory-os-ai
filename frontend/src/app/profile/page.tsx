"use client";
import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { useAuthStore } from "@/stores/auth-store";
import { authAPI } from "@/lib/api";
import toast from "react-hot-toast";
import { User, Shield, Key, Smartphone, History } from "lucide-react";

export default function ProfilePage() {
  const { user, setUser } = useAuthStore();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [saving, setSaving] = useState(false);
  const [showMFA, setShowMFA] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    try {
      const { data } = await authAPI.updateProfile({ full_name: fullName, phone });
      setUser(data);
      toast.success("پروفایل به‌روزرسانی شد");
    } catch {
      toast.error("خطا در ذخیره");
    } finally {
      setSaving(false);
    }
  };

  const toggleMFA = async () => {
    try {
      if (user?.mfa_enabled) {
        await authAPI.disableMFA();
        setUser({ ...user!, mfa_enabled: false });
        toast.success("۲FA غیرفعال شد");
      } else {
        const { data } = await authAPI.setupMFA("totp");
        setShowMFA(true);
        toast.success("کد QR نمایش داده شد");
      }
    } catch {
      toast.error("خطا");
    }
  };

  return (
    <AppShell>
      <div className="max-w-2xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">پروفایل</h1>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><User className="h-5 w-5" /> اطلاعات شخصی</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4 mb-6">
              <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center text-primary text-2xl font-bold">
                {user?.full_name?.charAt(0) || "U"}
              </div>
              <div>
                <p className="text-lg font-medium">{user?.full_name}</p>
                <p className="text-sm text-muted-foreground">{user?.email}</p>
              </div>
            </div>
            <Input label="نام و نام خانوادگی" value={fullName} onChange={(e) => setFullName(e.target.value)} />
            <Input label="تلفن همراه" value={phone} onChange={(e) => setPhone(e.target.value)} />
            <Button onClick={handleSave} loading={saving}>ذخیره تغییرات</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Shield className="h-5 w-5" /> امنیت</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">احراز هویت دو مرحله‌ای</p>
                <p className="text-sm text-muted-foreground">با فعال‌سازی، امنیت حساب شما افزایش می‌یابد</p>
              </div>
              <Button variant={user?.mfa_enabled ? "danger" : "primary"} onClick={toggleMFA}>
                {user?.mfa_enabled ? "غیرفعال کردن" : "فعال کردن"}
              </Button>
            </div>
            <hr className="border-border" />
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">تغییر رمز عبور</p>
                <p className="text-sm text-muted-foreground">توصیه می‌شود هر ۹۰ روز تغییر دهید</p>
              </div>
              <Button variant="outline">تغییر رمز</Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><History className="h-5 w-5" /> آخرین فعالیت‌ها</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { action: "ورود به سیستم", date: "۱۴۰۵/۰۵/۰۸ ۱۴:۳۲", ip: "10.0.0.1" },
                { action: "تغییر رمز عبور", date: "۱۴۰۵/۰۵/۰۱ ۱۰:۱۵", ip: "10.0.0.1" },
                { action: "فعال‌سازی ۲FA", date: "۱۴۰۵/۰۴/۲۵ ۰۹:۰۰", ip: "10.0.0.1" },
              ].map((item, i) => (
                <div key={i} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                  <p className="text-sm">{item.action}</p>
                  <div className="text-left">
                    <p className="text-sm text-muted-foreground">{item.date}</p>
                    <p className="text-xs text-muted-foreground">IP: {item.ip}</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
