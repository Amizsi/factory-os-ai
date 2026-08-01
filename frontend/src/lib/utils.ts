import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date, locale = "fa-IR"): string {
  return new Date(date).toLocaleDateString(locale, {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatNumber(num: number): string {
  return new Intl.NumberFormat("fa-IR").format(num);
}

export function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    active: "text-green-600 bg-green-50 dark:bg-green-900/20",
    inactive: "text-gray-600 bg-gray-50 dark:bg-gray-900/20",
    pending: "text-yellow-600 bg-yellow-50 dark:bg-yellow-900/20",
    suspended: "text-red-600 bg-red-50 dark:bg-red-900/20",
    archived: "text-blue-600 bg-blue-50 dark:bg-blue-900/20",
    locked: "text-red-600 bg-red-50 dark:bg-red-900/20",
    resolved: "text-green-600 bg-green-50 dark:bg-green-900/20",
    unresolved: "text-orange-600 bg-orange-50 dark:bg-orange-900/20",
  };
  return colors[status] || "text-gray-600 bg-gray-50";
}

export function getStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    active: "فعال",
    inactive: "غیرفعال",
    pending: "در انتظار",
    suspended: "تعلیق شده",
    archived: "بایگانی شده",
    deleted: "حذف شده",
    locked: "قفل شده",
    resolved: "رفع شده",
    unresolved: "بررسی نشده",
    in_progress: "در حال بررسی",
    open: "باز",
    closed: "بسته شده",
  };
  return labels[status] || status;
}
