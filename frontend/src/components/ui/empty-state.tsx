import React from "react";
import { cn } from "@/lib/utils";
import { Inbox, SearchX, FolderOpen } from "lucide-react";
import { Button } from "./button";

export interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description?: string;
  action?: { label: string; onClick: () => void };
  variant?: "default" | "search" | "file";
  className?: string;
}

export function EmptyState({ icon, title, description, action, variant = "default", className }: EmptyStateProps) {
  const icons = {
    default: <Inbox className="h-12 w-12" />,
    search: <SearchX className="h-12 w-12" />,
    file: <FolderOpen className="h-12 w-12" />,
  };

  return (
    <div className={cn("flex flex-col items-center justify-center py-16 px-4", className)}>
      <div className="text-muted-foreground/40 mb-4">
        {icon || icons[variant]}
      </div>
      <h3 className="text-lg font-semibold text-foreground mb-1">{title}</h3>
      {description && (
        <p className="text-sm text-muted-foreground text-center max-w-sm mb-6">{description}</p>
      )}
      {action && (
        <Button onClick={action.onClick} size="sm">
          {action.label}
        </Button>
      )}
    </div>
  );
}
