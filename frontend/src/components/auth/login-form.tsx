"use client";
import { useState, useEffect } from "react";
import { useAuthStore, type User } from "@/stores/auth-store";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { Eye, EyeOff, Loader2, Factory, AlertCircle, Lock, Mail } from "lucide-react";

/**
 * Dev users for testing different roles
 */
const DEV_USERS: { email: string; password: string; user: User }[] = [
  {
    email: "admin@factoryos.com",
    password: "admin123",
    user: {
      id: "dev-admin", email: "admin@factoryos.com", full_name: "مدیر کل سیستم",
      is_superuser: true, mfa_enabled: false, role: "superadmin", language: "fa",
      phone: "09121111111", timezone: "Asia/Tehran",
    },
  },
  {
    email: "factory@factoryos.com",
    password: "factory123",
    user: {
      id: "dev-factory", email: "factory@factoryos.com", full_name: "مدیر کارخانه فولاد",
      is_superuser: false, mfa_enabled: false, role: "factory_admin", language: "fa",
      phone: "09122222222", timezone: "Asia/Tehran",
    },
  },
  {
    email: "manager@factoryos.com",
    password: "mgr123",
    user: {
      id: "dev-mgr", email: "manager@factoryos.com", full_name: "مدیر واحد تولید",
      is_superuser: false, mfa_enabled: false, role: "manager", language: "fa",
      phone: "09123333333", timezone: "Asia/Tehran",
    },
  },
  {
    email: "supervisor@factoryos.com",
    password: "sup123",
    user: {
      id: "dev-sup", email: "supervisor@factoryos.com", full_name: "سرشیفت خط A",
      is_superuser: false, mfa_enabled: false, role: "supervisor", language: "fa",
      phone: "09124444444", timezone: "Asia/Tehran",
    },
  },
  {
    email: "operator@factoryos.com",
    password: "op123",
    user: {
      id: "dev-op", email: "operator@factoryos.com", full_name: "اپراتور خط تولید",
      is_superuser: false, mfa_enabled: false, role: "operator", language: "fa",
      phone: "09125555555", timezone: "Asia/Tehran",
    },
  },
  {
    email: "mfa@factoryos.com",
    password: "mfa123",
    user: {
      id: "dev-mfa", email: "mfa@factoryos.com", full_name: "کاربر دارای MFA",
      is_superuser: false, mfa_enabled: true, mfa_method: "authenticator",
      role: "factory_admin", language: "fa",
      phone: "09126666666", timezone: "Asia/Tehran",
    },
  },
];

export function LoginForm() {
  const { setAuth, incrementLoginAttempt, resetLoginAttempts, loginAttempts, lockedUntil, rememberMe, setRememberMe } = useAuthStore();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (lockedUntil && new Date(lockedUntil) > new Date()) {
      const remaining = Math.ceil((new Date(lockedUntil).getTime() - Date.now()) / 60000);
      setError(`حساب شما به دلیل تلاش‌های ناموفق قفل شده است. ${remaining} دقیقه دیگر تلاش کنید.`);
    }
  }, [lockedUntil]);

  const isLocked = lockedUntil && new Date(lockedUntil) > new Date();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLocked) return;
    setError("");

    if (!email || !password) {
      setError("لطفاً ایمیل و رمز عبور را وارد کنید");
      return;
    }

    setLoading(true);
    await new Promise((r) => setTimeout(r, 800));

    // Dev authentication
    const found = DEV_USERS.find((u) => u.email === email && u.password === password);
    if (found) {
      resetLoginAttempts();
      const tokens = {
        access: `dev_access_${Date.now()}`,
        refresh: `dev_refresh_${Date.now()}`,
      };

      // Add login history
      useAuthStore.getState().addLoginHistory({
        id: `login-${Date.now()}`,
        ip: "192.168.1.100",
        device: navigator.userAgent,
        success: true,
        timestamp: new Date().toISOString(),
        method: "password",
      });

      setAuth(found.user, tokens.access, tokens.refresh);
    } else {
      incrementLoginAttempt();
      setError("ایمیل یا رمز عبور اشتباه است");
      useAuthStore.getState().addLoginHistory({
        id: `login-fail-${Date.now()}`,
        ip: "192.168.1.100",
        device: navigator.userAgent,
        success: false,
        timestamp: new Date().toISOString(),
        method: "password",
      });
    }
    setLoading(false);
  };

  const quickFill = (u: typeof DEV_USERS[0]) => {
    setEmail(u.email);
    setPassword(u.password);
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-background via-background to-primary/5">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center pb-2">
          <div className="flex justify-center mb-4">
            <div className="h-14 w-14 rounded-2xl bg-primary flex items-center justify-center shadow-lg shadow-primary/20">
              <Factory className="h-7 w-7 text-white" />
            </div>
          </div>
          <CardTitle className="text-2xl">ورود به FactoryOS</CardTitle>
          <CardDescription>سیستم عامل هوشمند مدیریت کارخانه</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="flex items-center gap-2 rounded-lg bg-red-50 dark:bg-red-900/20 p-3 text-sm text-red-600">
                <AlertCircle className="h-4 w-4 shrink-0" />
                {error}
              </div>
            )}

            <Input
              label="ایمیل"
              type="email"
              placeholder="example@factoryos.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              icon={<Mail className="h-4 w-4" />}
              dir="ltr"
              className="text-left"
              disabled={!!isLocked}
            />
            <Input
              label="رمز عبور"
              type={showPassword ? "text" : "password"}
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              icon={showPassword ? <EyeOff className="h-4 w-4 cursor-pointer" onClick={() => setShowPassword(false)} /> : <Eye className="h-4 w-4 cursor-pointer" onClick={() => setShowPassword(true)} />}
              dir="ltr"
              className="text-left"
              disabled={!!isLocked}
            />

            <div className="flex items-center justify-between text-sm">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="rounded border-border text-primary focus:ring-primary/50"
                />
                <span className="text-muted-foreground">مرا به خاطر بسپار</span>
              </label>
              <button type="button" className="text-primary hover:underline">فراموشی رمز عبور</button>
            </div>

            <Button type="submit" loading={loading} disabled={!!isLocked} className="w-full h-12 text-base">
              {loading ? "در حال ورود..." : "ورود به سیستم"}
            </Button>
          </form>

          <Separator className="my-6" />

          {/* Dev quick-login buttons */}
          <div className="space-y-1.5">
            <p className="text-xs text-center text-muted-foreground mb-3">— کاربران تست (توسعه) —</p>
            {DEV_USERS.map((u) => (
              <button
                key={u.email}
                onClick={() => quickFill(u)}
                className="flex w-full items-center justify-between rounded-lg px-3 py-2 text-xs hover:bg-muted transition-colors border border-border/50"
              >
                <span className="font-medium">{u.user.full_name}</span>
                <span className="text-muted-foreground" dir="ltr">{u.email}</span>
              </button>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
