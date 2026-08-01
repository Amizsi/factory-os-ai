import React from "react";
import {
  LayoutDashboard, Factory, Users, Shield, Key, BadgeCheck, Puzzle, Building2,
  Settings, ShieldCheck, ScrollText, Cable, Workflow, Bell, Headphones,
  Activity, Database, Clock, ClipboardCheck, History, AlertTriangle,
  Menu, X, Search, LogOut, User, ChevronDown, HelpCircle, ChevronLeft, ChevronRight,
  BarChart3, Brain, MessageSquare, Target, Cpu, Download, Plus, UserPlus,
  Flag, Globe, Smartphone, HeartPulse, Fingerprint, Code2, Settings2,
  GitCompare, Webhook, Inbox, FolderOpen, Sun, Moon, Monitor,
  Star, TrendingUp, TrendingDown, Loader2, RefreshCw, Home, ChevronsLeft, ChevronsRight,
  Minus, Play, ArrowLeft, Share2, Terminal, BookOpen, Video, FileText,
  Server, HardDrive, Wifi, Zap, Thermometer, Gauge, Layers, Eye,
} from "lucide-react";
import { cn } from "@/lib/utils";

// Map string icon names from navigation config to lucide components
const iconMap: Record<string, React.ComponentType<any>> = {
  LayoutDashboard, Factory, Users, Shield, Key, BadgeCheck, Puzzle, Building2,
  Settings, ShieldCheck, ScrollText, Cable, Workflow, Bell, Headphones,
  Activity, Database, Clock, ClipboardCheck, History, AlertTriangle,
  Menu, X, Search, LogOut, User, ChevronDown, HelpCircle, ChevronLeft, ChevronRight,
  BarChart3, Brain, MessageSquare, Target, Cpu, Download, Plus, UserPlus,
  Flag, Globe, Smartphone, HeartPulse, Fingerprint, Code2, Settings2,
  GitCompare, Webhook, Inbox, FolderOpen, Sun, Moon, Monitor,
  Star, TrendingUp, TrendingDown, Loader2, RefreshCw, Home, ChevronsLeft, ChevronsRight,
  Minus, Play, ArrowLeft, Share2, Terminal, BookOpen, Video, FileText,
  Server, HardDrive, Wifi, Zap, Thermometer, Gauge, Layers, Eye,
};

export function Icon({ name, className, ...props }: { name: string; className?: string } & Record<string, any>) {
  const LucideIcon = iconMap[name];
  if (!LucideIcon) return null;
  return <LucideIcon className={cn("h-4 w-4", className)} {...props} />;
}

export default iconMap;
