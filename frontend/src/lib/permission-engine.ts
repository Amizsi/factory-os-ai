import { useAuthStore } from "@/stores/auth-store";

export type ElementType =
  | "portal" | "menu" | "page" | "tab" | "card" | "widget"
  | "dashboard" | "form" | "field" | "button" | "action" | "table"
  | "column" | "row" | "filter" | "chart" | "kpi" | "report"
  | "export" | "import" | "api" | "workflow" | "notification"
  | "attachment" | "ai" | "setting";

export type PermissionAction =
  | "view" | "create" | "edit" | "delete" | "print" | "download"
  | "export_data" | "share" | "approve" | "reject" | "execute";

export interface ElementPermission {
  elementType: ElementType;
  elementId: string;
  action: PermissionAction;
  permissionCode: string;
}

const ELEMENT_PERMISSIONS: ElementPermission[] = [
  // Portal level
  { elementType: "portal", elementId: "ai", action: "view", permissionCode: "ai:view" },
  { elementType: "portal", elementId: "ai", action: "execute", permissionCode: "ai:execute" },
  { elementType: "portal", elementId: "production", action: "view", permissionCode: "production:view" },
  { elementType: "portal", elementId: "maintenance", action: "view", permissionCode: "maintenance:view" },
  { elementType: "portal", elementId: "reports", action: "view", permissionCode: "reports:view" },
  { elementType: "portal", elementId: "reports", action: "export_data", permissionCode: "reports:export" },
  { elementType: "portal", elementId: "settings", action: "view", permissionCode: "settings:view" },
  { elementType: "portal", elementId: "settings", action: "edit", permissionCode: "settings:edit" },

  // Form actions
  { elementType: "button", elementId: "create", action: "create", permissionCode: "data:create" },
  { elementType: "button", elementId: "edit", action: "edit", permissionCode: "data:edit" },
  { elementType: "button", elementId: "delete", action: "delete", permissionCode: "data:delete" },
  { elementType: "button", elementId: "approve", action: "approve", permissionCode: "data:approve" },
  { elementType: "button", elementId: "reject", action: "reject", permissionCode: "data:reject" },
  { elementType: "button", elementId: "export", action: "export_data", permissionCode: "data:export" },
  { elementType: "button", elementId: "import", action: "execute", permissionCode: "data:import" },

  // Dashboard
  { elementType: "dashboard", elementId: "create", action: "create", permissionCode: "dashboard:create" },
  { elementType: "widget", elementId: "*", action: "view", permissionCode: "widget:view" },

  // Reports
  { elementType: "report", elementId: "*", action: "view", permissionCode: "report:view" },
  { elementType: "report", elementId: "*", action: "export_data", permissionCode: "report:export" },
  { elementType: "report", elementId: "*", action: "share", permissionCode: "report:share" },

  // AI
  { elementType: "ai", elementId: "copilot", action: "view", permissionCode: "ai:copilot" },
  { elementType: "ai", elementId: "predictions", action: "view", permissionCode: "ai:predictions" },
  { elementType: "ai", elementId: "analytics", action: "execute", permissionCode: "ai:analytics" },

  // Settings
  { elementType: "setting", elementId: "workspace", action: "edit", permissionCode: "workspace:edit" },
  { elementType: "setting", elementId: "security", action: "view", permissionCode: "security:view" },
  { elementType: "setting", elementId: "security", action: "edit", permissionCode: "security:edit_policy" },

  // Users/Roles management
  { elementType: "page", elementId: "users", action: "view", permissionCode: "user:view" },
  { elementType: "page", elementId: "users", action: "create", permissionCode: "user:create" },
  { elementType: "page", elementId: "users", action: "edit", permissionCode: "user:edit" },
  { elementType: "page", elementId: "users", action: "delete", permissionCode: "user:delete" },
  { elementType: "page", elementId: "roles", action: "view", permissionCode: "role:view" },
  { elementType: "page", elementId: "roles", action: "create", permissionCode: "role:create" },
  { elementType: "page", elementId: "licenses", action: "view", permissionCode: "license:view" },
  { elementType: "page", elementId: "licenses", action: "edit", permissionCode: "license:edit" },
];

// Pre-defined role permissions
const ROLE_PERMISSIONS: Record<string, string[]> = {
  superadmin: ["*"], // All permissions
  factory_admin: [
    "ai:view", "ai:execute", "ai:copilot", "ai:predictions",
    "production:view", "maintenance:view", "reports:view", "reports:export",
    "dashboard:create", "widget:view", "report:view", "report:export", "report:share",
    "data:create", "data:edit", "data:delete", "data:approve", "data:reject", "data:export", "data:import",
    "settings:view", "settings:edit", "workspace:edit",
    "user:view", "user:create", "user:edit", "role:view",
    "license:view", "security:view",
  ],
  manager: [
    "production:view", "maintenance:view", "reports:view", "reports:export",
    "widget:view", "report:view", "report:export",
    "data:create", "data:edit", "data:approve", "data:reject",
    "ai:view", "ai:analytics",
    "settings:view", "workspace:edit",
    "user:view",
  ],
  supervisor: [
    "production:view", "maintenance:view",
    "widget:view", "report:view",
    "data:create", "data:edit", "data:approve",
    "settings:view",
  ],
  operator: [
    "production:view",
    "widget:view",
    "data:create",
  ],
};

let _customPermissions: string[] = [];

export function setCustomPermissions(perms: string[]) {
  _customPermissions = perms;
}

function getUserPermissions(): string[] {
  const { user } = useAuthStore.getState();
  if (!user) return [];

  if (user.is_superuser) return ["*"];

  const rolePerms = ROLE_PERMISSIONS[user.role] ?? [];
  return Array.from(new Set([...rolePerms, ..._customPermissions]));
}

/**
 * Check if a user has permission for a specific element + action.
 * Supports wildcards: "*" means all, "ai:*" means all actions on AI.
 */
export function canAccess(
  elementType: ElementType,
  elementId: string,
  action: PermissionAction = "view"
): boolean {
  const perms = getUserPermissions();
  if (perms.includes("*")) return true;

  // Find matching permission rule
  const rule = ELEMENT_PERMISSIONS.find(
    (p) => p.elementType === elementType && (p.elementId === elementId || p.elementId === "*") && p.action === action
  );
  if (!rule) {
    // If no rule defined, default to true for view actions, false for others
    return action === "view";
  }

  return perms.includes(rule.permissionCode) || perms.includes("*");
}

/**
 * Check if user has access to a specific permission code.
 */
export function hasPermission(code: string): boolean {
  const perms = getUserPermissions();
  if (perms.includes("*")) return true;
  return perms.includes(code);
}

/**
 * Get allowed actions for an element.
 */
export function getAllowedActions(elementType: ElementType, elementId: string): PermissionAction[] {
  const perms = getUserPermissions();
  if (perms.includes("*")) {
    return ["view", "create", "edit", "delete", "print", "download", "export_data", "share", "approve", "reject", "execute"];
  }

  const rules = ELEMENT_PERMISSIONS.filter(
    (p) => p.elementType === elementType && (p.elementId === elementId || p.elementId === "*")
  );

  return rules
    .filter((r) => perms.includes(r.permissionCode))
    .map((r) => r.action);
}

export { ROLE_PERMISSIONS, ELEMENT_PERMISSIONS };
