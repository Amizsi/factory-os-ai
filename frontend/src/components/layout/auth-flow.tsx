"use client";
import { useAuthStore } from "@/stores/auth-store";
import { LoginPage } from "@/app/login-page";
import { MfaPage } from "@/app/mfa-page";
import { FactorySelectPage } from "@/app/factory-select-page";
import { PortalSelectPage } from "@/app/portal-select-page";
import { usePathname } from "next/navigation";

/** Routes that bypass AuthFlow entirely (dev/debug) */
const BYPASS_ROUTES = ["/debug", "/init-auth"];

/**
 * AuthFlow orchestrates the authentication steps:
 * login → mfa → factory_select → license_check → portal_select → ready
 * It wraps the main app content and shows the appropriate step.
 */
export function AuthFlow({ children }: { children: React.ReactNode }) {
  const { authStep, isAuthenticated } = useAuthStore();
  const pathname = usePathname();

  // Bypass auth for dev/debug routes
  if (BYPASS_ROUTES.includes(pathname)) {
    return <>{children}</>;
  }

  // Not logged in → show login
  if (!isAuthenticated || authStep === "login") {
    return <LoginPage />;
  }

  // MFA required
  if (authStep === "mfa") {
    return <MfaPage />;
  }

  // Select factory (multi-tenant)
  if (authStep === "factory_select") {
    return <FactorySelectPage />;
  }

  // License check happens automatically in the background
  if (authStep === "license_check") {
    return <FactorySelectPage />;
  }

  // Portal selection
  if (authStep === "portal_select") {
    return <PortalSelectPage />;
  }

  // Ready — show the actual app
  return <>{children}</>;
}
