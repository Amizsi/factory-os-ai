import { create } from "zustand";
import type { UseBoundStore, StoreApi as ZustandStoreApi } from "zustand";

export interface LoginDevice {
  id: string;
  name: string;
  ip: string;
  os: string;
  browser: string;
  lastLogin: string;
  trusted: boolean;
  current: boolean;
}

export interface LoginHistoryEntry {
  id: string;
  ip: string;
  device: string;
  location?: string;
  success: boolean;
  timestamp: string;
  method: "password" | "2fa" | "sso" | "magic_link";
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  avatar?: string;
  phone?: string;
  is_superuser: boolean;
  mfa_enabled: boolean;
  mfa_method?: string;
  timezone?: string;
  language?: string;
  role: "superadmin" | "factory_admin" | "manager" | "supervisor" | "operator";
  department?: string;
  shift?: string;
}

export type AuthStep = "login" | "mfa" | "factory_select" | "license_check" | "portal_select" | "ready";

type AuthStateData = {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  authStep: AuthStep;
  rememberMe: boolean;
  loginAttempts: number;
  lockedUntil: string | null;
  sessionId: string | null;
  sessionExpiresAt: string | null;
  devices: LoginDevice[];
  loginHistory: LoginHistoryEntry[];
  selectedFactoryId: string | null;
  availableFactories: { id: string; name: string; logo?: string }[];
};

interface AuthState extends AuthStateData {
  setAuth: (user: User, access: string, refresh: string) => void;
  setUser: (user: User) => void;
  setAuthStep: (step: AuthStep) => void;
  setRememberMe: (r: boolean) => void;
  incrementLoginAttempt: () => void;
  resetLoginAttempts: () => void;
  setLockedUntil: (time: string | null) => void;
  setSessionId: (id: string) => void;
  addDevice: (device: LoginDevice) => void;
  removeDevice: (id: string) => void;
  trustDevice: (id: string) => void;
  addLoginHistory: (entry: LoginHistoryEntry) => void;
  setAvailableFactories: (factories: { id: string; name: string; logo?: string }[]) => void;
  selectFactory: (id: string) => void;
  clearFactory: () => void;
  logout: () => void;
}

const STORAGE_KEY = "factoryos-auth";

/**
 * Build the initial state, checking dev flag and localStorage.
 * Called once inside _createStore() on the first useAuthStore() call.
 *
 * In development mode, auto-login with a superadmin user so we can see real pages.
 * process.env.NODE_ENV is "development" on the server and replaced with "development"
 * at compile time on the client, so both SSR and client hydration agree.
 */
function buildInitialState(): AuthStateData {
  if (process.env.NODE_ENV === "development") {
    return {
      user: {
        id: "dev-admin", email: "admin@factoryos.com",
        full_name: "مدیر کل سیستم",
        is_superuser: true, mfa_enabled: false,
        role: "superadmin", language: "fa",
        phone: "09121111111", timezone: "Asia/Tehran",
      },
      accessToken: "dev_access", refreshToken: "dev_refresh",
      isAuthenticated: true, authStep: "ready",
      rememberMe: false, loginAttempts: 0, lockedUntil: null,
      sessionId: null, sessionExpiresAt: null,
      devices: [], loginHistory: [],
      selectedFactoryId: null, availableFactories: [],
    };
  }

  // Try reading persisted auth from localStorage
  if (typeof window !== "undefined") {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed?.state?.isAuthenticated) {
          return {
            ...parsed.state,
            rememberMe: false, loginAttempts: 0, lockedUntil: null,
            devices: parsed.state.devices ?? [],
            loginHistory: [],
          };
        }
      }
    } catch { /* ignore read errors */ }
  }

  // Default: not authenticated
  return {
    user: null, accessToken: null, refreshToken: null,
    isAuthenticated: false, authStep: "login",
    rememberMe: false, loginAttempts: 0, lockedUntil: null,
    sessionId: null, sessionExpiresAt: null,
    devices: [], loginHistory: [],
    selectedFactoryId: null, availableFactories: [],
  };
}

function saveState(s: AuthState) {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({
      state: {
        user: s.user, accessToken: s.accessToken, refreshToken: s.refreshToken,
        isAuthenticated: s.isAuthenticated, authStep: s.authStep,
        rememberMe: s.rememberMe, devices: s.devices,
        selectedFactoryId: s.selectedFactoryId, availableFactories: s.availableFactories,
      },
      version: 0,
    }));
  } catch { /* ignore write errors */ }
}

// Lazy store: create on first use, so providers can call __setDevAuthReady() first
let _store: UseBoundStore<ZustandStoreApi<AuthState>> | null = null;

function getStore() {
  if (!_store) {
    _store = create<AuthState>()((set, get) => ({
      ...buildInitialState(),

      setAuth: (user, access, refresh) => {
        const updates = {
          user, accessToken: access, refreshToken: refresh,
          isAuthenticated: true, loginAttempts: 0,
          authStep: (user.mfa_enabled ? "mfa" : "factory_select") as AuthStep,
        };
        set(updates);
        saveState({ ...get(), ...updates });
      },

      setUser: (user) => { set({ user }); saveState(get()); },
      setAuthStep: (step) => { set({ authStep: step }); saveState(get()); },
      setRememberMe: (r) => set({ rememberMe: r }),

      incrementLoginAttempt: () => {
        const attempts = get().loginAttempts + 1;
        const updates: Partial<AuthState> = { loginAttempts: attempts };
        if (attempts >= 5) {
          updates.lockedUntil = new Date(Date.now() + 15 * 60 * 1000).toISOString();
        }
        set(updates);
      },

      resetLoginAttempts: () => set({ loginAttempts: 0, lockedUntil: null }),
      setLockedUntil: (time) => set({ lockedUntil: time }),
      setSessionId: (id) => set({ sessionId: id }),

      addDevice: (device) => set((s) => ({ devices: [...s.devices.filter((d) => d.id !== device.id), device] })),
      removeDevice: (id) => set((s) => ({ devices: s.devices.filter((d) => d.id !== id) })),
      trustDevice: (id) => set((s) => ({ devices: s.devices.map((d) => (d.id === id ? { ...d, trusted: true } : d)) })),

      addLoginHistory: (entry) => set((s) => ({ loginHistory: [entry, ...s.loginHistory].slice(0, 100) })),

      setAvailableFactories: (factories) => { set({ availableFactories: factories }); saveState(get()); },
      selectFactory: (id) => { set({ selectedFactoryId: id }); saveState(get()); },
      clearFactory: () => { set({ selectedFactoryId: null }); saveState(get()); },

      logout: () => {
        set({
          user: null, accessToken: null, refreshToken: null,
          isAuthenticated: false, authStep: "login",
          selectedFactoryId: null, sessionId: null,
        });
        try { localStorage.removeItem(STORAGE_KEY); } catch {}
      },
    }));
  }
  return _store;
}

// The hook — wraps the lazy store with zustand's selector API
export const useAuthStore = ((selector?: any) => getStore()(selector)) as unknown as UseBoundStore<ZustandStoreApi<AuthState>>;
useAuthStore.getState = () => getStore().getState();
useAuthStore.setState = (partial: any) => getStore().setState(partial);
useAuthStore.subscribe = (listener: any) => getStore().subscribe(listener);
useAuthStore.destroy = () => getStore().destroy();
