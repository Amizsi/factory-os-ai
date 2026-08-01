"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/stores/auth-store";

export default function HomePage() {
  const router = useRouter();
  const { isAuthenticated, authStep } = useAuthStore();

  useEffect(() => {
    // Dev mode auto-logs-in via the auth store (not localStorage), so check
    // the store state first; fall back to persisted localStorage for real sessions.
    if (isAuthenticated && authStep === "ready") {
      router.replace("/dashboard");
      return;
    }

    const authData = localStorage.getItem("factoryos-auth");
    if (authData) {
      try {
        const parsed = JSON.parse(authData);
        if (parsed?.state?.isAuthenticated) {
          router.replace("/dashboard");
          return;
        }
      } catch {}
    }
    // Otherwise let AuthFlow handle it
  }, [router, isAuthenticated, authStep]);

  return null;
}
