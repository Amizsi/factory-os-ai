"use client";
import React from "react";
import { cn } from "@/lib/utils";
import { useWorkspaceStore } from "@/stores/workspace-store";

export interface AdaptiveContainerProps {
  children: React.ReactNode;
  className?: string;
  as?: "div" | "main" | "section";
  /** Maximum width constraint */
  maxWidth?: "sm" | "md" | "lg" | "xl" | "full";
  /** Remove padding when in compact mode */
  noPadding?: boolean;
}

const maxWidths = {
  sm: "max-w-3xl",
  md: "max-w-5xl",
  lg: "max-w-7xl",
  xl: "max-w-[90rem]",
  full: "max-w-full",
};

export function AdaptiveContainer({
  children, className, as: Tag = "div", maxWidth = "xl", noPadding,
}: AdaptiveContainerProps) {
  const { layout } = useWorkspaceStore();

  const paddingMap = {
    compact: "p-3 lg:p-4",
    default: "p-4 lg:p-6",
    comfortable: "p-6 lg:p-8",
  };

  return (
    <Tag
      className={cn(
        "mx-auto w-full",
        maxWidths[maxWidth],
        !noPadding && paddingMap[layout],
        className
      )}
    >
      {children}
    </Tag>
  );
}
