"use client";
import React from "react";
import { useAuthStore } from "@/stores/auth-store";
import { ErrorState } from "../ui/error-state";
import { LoadingState } from "../ui/loading-state";

export interface PermissionGateProps {
  /** Permission code to check (e.g. "user:create") */
  permission?: string;
  /** Module name that must be purchased */
  module?: string;
  /** Feature flag name */
  feature?: string;
  /** Fallback when access denied */
  fallback?: React.ReactNode;
  /** Show error state instead of nothing */
  showError?: boolean;
  /** Loading state */
  loading?: boolean;
  children: React.ReactNode;
}

// Store for enabled features/modules (populated at login)
let _enabledFeatures: string[] = [];
let _enabledModules: string[] = [];

export function setEnabledFeatures(features: string[]) {
  _enabledFeatures = features;
}

export function setEnabledModules(modules: string[]) {
  _enabledModules = modules;
}

export function isFeatureEnabled(feature: string): boolean {
  return _enabledFeatures.includes(feature);
}

export function isModuleEnabled(module: string): boolean {
  return _enabledModules.includes(module);
}

// Permission check — mock implementation using user roles
function checkPermission(code: string): boolean {
  const { user } = useAuthStore.getState();
  if (!user) return false;
  if (user.is_superuser) return true;

  // In production, this would check against the user's assigned permissions
  // For now, superuser has all access, regular users have limited access
  const publicPermissions = [
    "dashboard:view", "factory:view", "monitoring:view",
    "notification:view", "profile:view",
  ];
  return publicPermissions.includes(code);
}

export function PermissionGate({
  permission, module, feature, fallback, showError = false, loading, children,
}: PermissionGateProps) {
  const { user } = useAuthStore();

  if (loading) return <LoadingState fullPage />;
  if (!user) return null;

  const hasPermission = permission ? checkPermission(permission) : true;
  const hasModule = module ? isModuleEnabled(module) : true;
  const hasFeature = feature ? isFeatureEnabled(feature) : true;

  if (!hasPermission || !hasModule || !hasFeature) {
    if (fallback) return <>{fallback}</>;
    if (showError) {
      return (
        <ErrorState
          title="دسترسی محدود"
          message="شما مجوز لازم برای مشاهده این بخش را ندارید."
        />
      );
    }
    return null;
  }

  return <>{children}</>;
}
