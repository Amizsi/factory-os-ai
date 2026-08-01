import React from "react";
import { cn, formatNumber } from "@/lib/utils";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

export interface MetricsCardProps {
  title: string;
  value: number | string;
  trend?: number;
  icon?: React.ReactNode;
  description?: string;
  subValue?: string;
  loading?: boolean;
  className?: string;
  onClick?: () => void;
}

export function MetricsCard({ title, value, trend, icon, description, subValue, loading, className, onClick }: MetricsCardProps) {
  if (loading) {
    return (
      <div className={cn("rounded-xl border border-border bg-card p-6 animate-pulse", className)}>
        <div className="space-y-3">
          <div className="h-4 w-24 bg-muted rounded" />
          <div className="h-8 w-16 bg-muted rounded" />
          <div className="h-3 w-32 bg-muted rounded" />
        </div>
      </div>
    );
  }

  return (
    <div
      className={cn(
        "rounded-xl border border-border bg-card p-6 shadow-sm transition-all duration-200",
        onClick && "cursor-pointer hover:shadow-md hover:border-primary/20",
        className
      )}
      onClick={onClick}
    >
      <div className="flex items-start justify-between">
        <div className="space-y-1 flex-1 min-w-0">
          <p className="text-sm text-muted-foreground truncate">{title}</p>
          <p className="text-2xl font-bold tabular-nums">
            {typeof value === "number" ? formatNumber(value) : value}
          </p>
          {subValue && <p className="text-xs text-muted-foreground">{subValue}</p>}
        </div>
        {icon && <div className="rounded-lg bg-primary/10 p-2.5 text-primary shrink-0">{icon}</div>}
      </div>
      {trend !== undefined && (
        <div className={cn(
          "mt-3 flex items-center gap-1 text-xs font-medium",
          trend > 0 ? "text-green-600 dark:text-green-400" :
          trend < 0 ? "text-red-600 dark:text-red-400" : "text-muted-foreground"
        )}>
          {trend > 0 ? <TrendingUp className="h-3 w-3" /> : trend < 0 ? <TrendingDown className="h-3 w-3" /> : <Minus className="h-3 w-3" />}
          <span>{Math.abs(trend)}%</span>
          <span className="text-muted-foreground">نسبت به ماه قبل</span>
        </div>
      )}
      {description && !trend && <p className="mt-2 text-xs text-muted-foreground">{description}</p>}
    </div>
  );
}
