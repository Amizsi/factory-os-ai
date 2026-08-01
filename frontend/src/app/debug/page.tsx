"use client";
import { useEffect, useState } from "react";
import { useAuthStore } from "@/stores/auth-store";

export default function DebugPage() {
  const { isAuthenticated, authStep, user, accessToken } = useAuthStore();
  const [lsValue, setLsValue] = useState<string>("checking...");
  const [lsKeys, setLsKeys] = useState<string[]>([]);

  useEffect(() => {
    try {
      const raw = localStorage.getItem("factoryos-auth");
      setLsValue(raw ? `FOUND: ${raw.substring(0, 300)}` : "NOT FOUND");
      setLsKeys(Object.keys(localStorage));
    } catch (e) {
      setLsValue(`Error: ${e}`);
    }
  }, []);

  const setAuth = () => {
    const authState = {
      state: {
        user: {
          id: "dev-admin",
          email: "admin@factoryos.com",
          full_name: "مدیر کل سیستم",
          is_superuser: true,
          mfa_enabled: false,
          role: "superadmin",
          language: "fa",
          phone: "09121111111",
          timezone: "Asia/Tehran",
        },
        accessToken: "dev_access_" + Date.now(),
        refreshToken: "dev_refresh_" + Date.now(),
        isAuthenticated: true,
        authStep: "ready",
        rememberMe: false,
        devices: [],
        loginHistory: [],
        selectedFactoryId: "factory-1",
        availableFactories: [{ id: "factory-1", name: "کارخانه فولاد اهواز" }],
      },
      version: 0,
    };
    localStorage.setItem("factoryos-auth", JSON.stringify(authState));
    window.location.href = "/dashboard";
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-8" dir="ltr">
      <div className="max-w-2xl w-full space-y-4 font-mono text-sm">
        <h1 className="text-2xl font-bold">Auth Debug</h1>
        
        <div className="bg-gray-100 dark:bg-gray-800 p-4 rounded overflow-auto">
          <div className="font-bold mb-2">Zustand Store:</div>
          <pre>{JSON.stringify({ isAuthenticated, authStep, userEmail: user?.email, hasAccessToken: !!accessToken }, null, 2)}</pre>
        </div>
        
        <div className="bg-gray-100 dark:bg-gray-800 p-4 rounded overflow-auto">
          <div className="font-bold mb-2">localStorage [factoryos-auth]:</div>
          <pre className="whitespace-pre-wrap break-all">{lsValue}</pre>
        </div>

        <div className="bg-gray-100 dark:bg-gray-800 p-4 rounded overflow-auto">
          <div className="font-bold mb-2">All localStorage keys:</div>
          <pre>{JSON.stringify(lsKeys)}</pre>
        </div>

        <div className="flex gap-2 flex-wrap">
          <button onClick={setAuth} className="bg-green-600 text-white px-6 py-3 rounded-lg font-bold hover:bg-green-700">
            ✅ Set Auth & Go to Dashboard
          </button>
          <button onClick={() => { localStorage.removeItem("factoryos-auth"); window.location.reload(); }} className="bg-red-500 text-white px-4 py-2 rounded hover:bg-red-600">
            Clear Auth & Reload
          </button>
          <button onClick={() => window.location.reload()} className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600">
            Just Reload
          </button>
        </div>
      </div>
    </div>
  );
}
