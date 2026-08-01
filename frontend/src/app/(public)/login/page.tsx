"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { authAPI } from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import toast from "react-hot-toast";
import { Eye, EyeOff, Loader2 } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [step, setStep] = useState<"login" | "mfa">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [sessionId, setSessionId] = useState("");
  const [mfaMethod, setMfaMethod] = useState("totp");
  const [mfaCode, setMfaCode] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await authAPI.login({ email, password });
      if (data.require_mfa) {
        setSessionId(data.session_id);
        setMfaMethod(data.method);
        setStep("mfa");
        toast.success("کد احراز هویت دو مرحله‌ای ارسال شد");
      } else {
        setAuth(data.user, data.access_token, data.refresh_token);
        toast.success("ورود موفق");
        router.push("/dashboard");
      }
    } catch (err: any) {
      toast.error(err.response?.data?.error || "خطا در ورود");
    } finally {
      setLoading(false);
    }
  };

  const handleMFA = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await authAPI.verifyMFA({ code: mfaCode, session_id: sessionId, method: mfaMethod });
      setAuth(data.user, data.access_token, data.refresh_token);
      toast.success("ورود موفق");
      router.push("/dashboard");
    } catch (err: any) {
      toast.error(err.response?.data?.error || "کد نامعتبر");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-gray-950 dark:to-gray-900 p-4">
      <div className="w-full max-w-md">
        <div className="rounded-2xl border border-border bg-card p-8 shadow-xl">
          <div className="text-center mb-8">
            <div className="text-4xl mb-2">⚙️</div>
            <h1 className="text-2xl font-bold">FactoryOS</h1>
            <p className="text-sm text-muted-foreground mt-1">سیستم عامل صنعتی</p>
          </div>

          {step === "login" ? (
            <form onSubmit={handleLogin} className="space-y-4">
              <Input label="ایمیل" type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                placeholder="example@factory.com" required />
              <div className="relative">
                <Input label="رمز عبور" type={showPassword ? "text" : "password"} value={password}
                  onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required />
                <button type="button" onClick={() => setShowPassword(!showPassword)}
                  className="absolute left-3 top-[38px] text-muted-foreground">
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              <div className="flex items-center justify-between text-sm">
                <label className="flex items-center gap-2">
                  <input type="checkbox" className="rounded border-border" /> مرا به خاطر بسپار
                </label>
                <a href="/forgot-password" className="text-primary hover:underline">فراموشی رمز</a>
              </div>
              <Button type="submit" className="w-full" loading={loading}>
                {loading ? "در حال ورود..." : "ورود"}
              </Button>
            </form>
          ) : (
            <form onSubmit={handleMFA} className="space-y-4">
              <div className="text-center">
                <p className="text-sm text-muted-foreground mb-4">
                  کد ارسال شده به {mfaMethod === "email" ? "ایمیل" : mfaMethod === "sms" ? "پیامک" : "برنامه احراز هویت"} خود را وارد کنید
                </p>
              </div>
              <Input label="کد تأیید" value={mfaCode} onChange={(e) => setMfaCode(e.target.value)}
                placeholder="۶ رقم" maxLength={6} required />
              <Button type="submit" className="w-full" loading={loading}>
                {loading ? "در حال تأیید..." : "تأیید"}
              </Button>
              <button type="button" onClick={() => setStep("login")} className="w-full text-center text-sm text-primary hover:underline">
                بازگشت
              </button>
            </form>
          )}

          <div className="mt-6 text-center text-xs text-muted-foreground">
            &copy; 2026 FactoryOS. All rights reserved.
          </div>
        </div>
      </div>
    </div>
  );
}
