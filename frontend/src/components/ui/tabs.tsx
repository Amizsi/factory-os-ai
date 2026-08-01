"use client";
import React, { useState } from "react";
import { cn } from "@/lib/utils";

export interface Tab {
  id: string;
  label: string;
  icon?: React.ReactNode;
  count?: number;
  disabled?: boolean;
}

export interface TabsProps {
  tabs: Tab[];
  activeTab?: string;
  onChange?: (tabId: string) => void;
  variant?: "default" | "pills" | "underline";
  className?: string;
}

export function Tabs({ tabs, activeTab, onChange, variant = "default", className }: TabsProps) {
  const [internalTab, setInternalTab] = useState(tabs[0]?.id);
  const currentTab = activeTab ?? internalTab;

  const handleChange = (tabId: string) => {
    setInternalTab(tabId);
    onChange?.(tabId);
  };

  const variants = {
    default: {
      container: "border-b border-border",
      tab: "px-4 py-3 text-sm font-medium transition-colors border-b-2 border-transparent -mb-px",
      active: "border-primary text-primary",
      inactive: "text-muted-foreground hover:text-foreground hover:border-border",
    },
    pills: {
      container: "p-1 bg-muted rounded-xl inline-flex",
      tab: "px-4 py-2 text-sm font-medium rounded-lg transition-all",
      active: "bg-card text-foreground shadow-sm",
      inactive: "text-muted-foreground hover:text-foreground",
    },
    underline: {
      container: "border-b border-border",
      tab: "px-3 py-2 text-sm transition-colors relative",
      active: "text-primary after:absolute after:bottom-0 after:left-0 after:right-0 after:h-0.5 after:bg-primary",
      inactive: "text-muted-foreground hover:text-foreground",
    },
  };

  const s = variants[variant];

  return (
    <div className={cn(s.container, className)}>
      <div className="flex items-center gap-1">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => handleChange(tab.id)}
            disabled={tab.disabled}
            className={cn(
              s.tab,
              currentTab === tab.id ? s.active : s.inactive,
              tab.disabled && "opacity-50 cursor-not-allowed",
              "flex items-center gap-2 whitespace-nowrap"
            )}
          >
            {tab.icon}
            {tab.label}
            {tab.count !== undefined && (
              <span className={cn(
                "text-xs rounded-full px-1.5 py-0.5",
                currentTab === tab.id
                  ? "bg-primary/10 text-primary"
                  : "bg-muted-foreground/10 text-muted-foreground"
              )}>
                {tab.count}
              </span>
            )}
          </button>
        ))}
      </div>
    </div>
  );
}
