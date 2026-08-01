"use client";

import { useEffect } from "react";

export default function InitAuthPage() {
  useEffect(() => {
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
        accessToken: "dev_access_init",
        refreshToken: "dev_refresh_init",
        isAuthenticated: true,
        authStep: "ready",
        rememberMe: false,
        devices: [],
        loginHistory: [],
        selectedFactoryId: null,
        availableFactories: [],
      },
      version: 0,
    };
    localStorage.setItem("factoryos-auth", JSON.stringify(authState));
    window.location.href = "/dashboard";
  }, []);

  return <div className="min-h-screen flex items-center justify-center text-lg">در حال ورود خودکار...</div>;
}
