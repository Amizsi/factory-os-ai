import React from "react";
import { cn } from "@/lib/utils";
import { Card, CardContent } from "./card";
import { Progress } from "./progress";
import { Badge, BadgeProps } from "./badge";
import { TrendingUp, TrendingDown } from "lucide-react";

export interface KPIWidgetProps {
  title: string;
  value: string | number;
  unit?: string;
  icon?: React.ReactNode;
  trend?: number;
  trendLabel?: string;
  progress?: number;
  progressLabel?: string;
  status?: BadgeProps["variant"];
  statusLabel?: string;
  loading?: boolean;
  className?: string;
  onClick?: () => void;
}

export function KPIWidget({
  title, value, unit, icon, trend, trendLabel,
  progress, progressLabel, status, statusLabel,
  loading, className, onClick,
}: KPIWidgetProps) {
  return (
    <Card
      hover={!!onClick}
      className={cn(onClick && "cursor-pointer", className)}
      onClick={onClick}
    >
      <CardContent className="p-5 space-y-3">
        <div className="flex items-start justify-between">
          <div className="space-y-1">
            <p className="text-xs text-muted-foreground font-medium">{title}</p>
            <p className="text-2xl font-bold tabular-nums leading-none">
              {value}
              {unit && <span className="text-sm font-normal text-muted-foreground mr-1">{unit}</span>}
            </p>
          </div>
          {icon && <div className="rounded-lg bg-primary/10 p-2 text-primary">{icon}</div>}
        </div>

        <div className="flex items-center gap-3 text-xs">
          {trend !== undefined && (
            <span className={cn(
              "inline-flex items-center gap-0.5 font-medium",
              trend > 0 ? "text-green-600" : trend < 0 ? "text-red-600" : "text-muted-foreground"
            )}>
              {trend > 0 ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
              {Math.abs(trend)}%
              {trendLabel && <span className="text-muted-foreground font-normal">{trendLabel}</span>}
            </span>
          )}
          {status && statusLabel && (
            <Badge variant={status} size="sm">{statusLabel}</Badge>
          )}
        </div>

        {progress !== undefined && (
          <Progress value={progress} size="sm" label={progressLabel} showLabel />
        )}
      </CardContent>
    </Card>
  );
}
