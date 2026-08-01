"use client";
import { useState, useRef, useEffect } from "react";
import { useAuthStore } from "@/stores/auth-store";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { AlertCircle, Shield, Smartphone, ArrowLeft } from "lucide-react";

// In development mode, this code is always valid
const DEV_MFA_CODE = "12345";

export function MfaForm() {
  const { setAuthStep, user, logout } = useAuthStore();
  const [code, setCode] = useState(["", "", "", "", ""]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const inputRefs = useRef<(HTMLInputElement | null)[]>([]);

  useEffect(() => {
    inputRefs.current[0]?.focus();
  }, []);

  const handleCodeChange = (index: number, value: string) => {
    if (value.length > 1) {
      // Handle paste
      const digits = value.replace(/\D/g, "").slice(0, 5).split("");
      const newCode = [...code];
      digits.forEach((d, i) => {
        if (i < 5) newCode[i] = d;
      });
      setCode(newCode);
      const nextIndex = Math.min(digits.length, 4);
      inputRefs.current[nextIndex]?.focus();
      return;
    }

    if (value && !/^\d$/.test(value)) return;

    const newCode = [...code];
    newCode[index] = value;
    setCode(newCode);

    if (value && index < 4) {
      inputRefs.current[index + 1]?.focus();
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent) => {
    if (e.key === "Backspace" && !code[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  };

  const handleVerify = async () => {
    const fullCode = code.join("");
    if (fullCode.length !== 5) {
      setError("لطفاً کد تأیید را کامل وارد کنید");
      return;
    }

    setLoading(true);
    setError("");
    await new Promise((r) => setTimeout(r, 600));

    // Dev: accept "12345" as valid
    if (fullCode === DEV_MFA_CODE) {
      setAuthStep("factory_select");
    } else {
      setError("کد تأیید نامعتبر است");
      // Shake animation would go here
      setCode(["", "", "", "", ""]);
      inputRefs.current[0]?.focus();
    }
    setLoading(false);
  };

  const handleBackupCode = () => {
    // In production, this would show backup code input
    setError("در حالت توسعه، از کد ۱۲۳۴۵ استفاده کنید");
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-background via-background to-primary/5">
      <Card className="w-full max-w-sm">
        <CardHeader className="text-center pb-2">
          <div className="flex justify-center mb-4">
            <div className="h-14 w-14 rounded-2xl bg-violet-100 dark:bg-violet-900/30 flex items-center justify-center">
              <Shield className="h-7 w-7 text-violet-600" />
            </div>
          </div>
          <CardTitle className="text-2xl">تأیید دو مرحله‌ای</CardTitle>
          <CardDescription>
            کد تأیید را وارد کنید<br />
            <span className="text-xs text-muted-foreground mt-1 block">
              کد به {user?.email} ارسال شده است
            </span>
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {error && (
            <div className="flex items-center gap-2 rounded-lg bg-red-50 dark:bg-red-900/20 p-3 text-sm text-red-600">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {error}
            </div>
          )}

          {/* Code Input */}
          <div className="flex items-center justify-center gap-3" dir="ltr">
            {code.map((digit, i) => (
              <input
                key={i}
                ref={(el) => { inputRefs.current[i] = el; }}
                type="text"
                inputMode="numeric"
                maxLength={1}
                value={digit}
                onChange={(e) => handleCodeChange(i, e.target.value)}
                onKeyDown={(e) => handleKeyDown(i, e)}
                className="h-14 w-12 rounded-xl border border-border bg-background text-center text-xl font-bold tabular-nums focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none transition-all"
              />
            ))}
          </div>

          <div className="text-center text-xs text-muted-foreground">
            کد توسعه: <code className="bg-muted px-2 py-0.5 rounded font-mono">12345</code>
          </div>

          <Button onClick={handleVerify} loading={loading} className="w-full h-12 text-base">
            تأیید کد
          </Button>

          <div className="flex items-center justify-between text-sm">
            <button onClick={handleBackupCode} className="text-muted-foreground hover:text-foreground transition-colors">
              استفاده از کد پشتیبان
            </button>
            <button onClick={() => setAuthStep("login")} className="flex items-center gap-1 text-primary hover:underline">
              <ArrowLeft className="h-3 w-3" />
              بازگشت
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
