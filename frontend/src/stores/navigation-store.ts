import { create } from "zustand";
import { persist } from "zustand/middleware";

export interface NavItem {
  id: string;
  label: string;
  icon: string;
  href?: string;
  items?: NavItem[];
  badge?: number;
  permission?: string;
  module?: string;
  featureFlag?: string;
}

export interface NavSection {
  id: string;
  label: string;
  items: NavItem[];
  permission?: string;
  module?: string;
  featureFlag?: string;
  collapsed?: boolean;
}

export interface RecentPage {
  href: string;
  label: string;
  icon: string;
  visitedAt: number;
}

interface NavigationState {
  sections: NavSection[];
  favorites: string[];
  recentPages: RecentPage[];
  hiddenItems: string[];
  searchOpen: boolean;
  sidebarCollapsed: boolean;

  setSections: (sections: NavSection[]) => void;
  toggleFavorite: (itemId: string) => void;
  isFavorite: (itemId: string) => boolean;
  addRecentPage: (page: RecentPage) => void;
  toggleHidden: (itemId: string) => void;
  isHidden: (itemId: string) => boolean;
  setSearchOpen: (open: boolean) => void;
  toggleSidebar: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
}

const MAX_RECENT = 10;

export const useNavigationStore = create<NavigationState>()(
  persist(
    (set, get) => ({
      sections: [],
      favorites: [],
      recentPages: [],
      hiddenItems: [],
      searchOpen: false,
      sidebarCollapsed: false,

      setSections: (sections) => set({ sections }),

      toggleFavorite: (itemId) => {
        const favs = get().favorites;
        const updated = favs.includes(itemId)
          ? favs.filter((id) => id !== itemId)
          : [...favs, itemId];
        set({ favorites: updated });
      },

      isFavorite: (itemId) => get().favorites.includes(itemId),

      addRecentPage: (page) => {
        const recent = get().recentPages.filter((p) => p.href !== page.href);
        set({ recentPages: [page, ...recent].slice(0, MAX_RECENT) });
      },

      toggleHidden: (itemId) => {
        const hidden = get().hiddenItems;
        set({
          hiddenItems: hidden.includes(itemId)
            ? hidden.filter((id) => id !== itemId)
            : [...hidden, itemId],
        });
      },

      isHidden: (itemId) => get().hiddenItems.includes(itemId),

      setSearchOpen: (open) => set({ searchOpen: open }),
      toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
      setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),
    }),
    {
      name: "factoryos-navigation",
      partialize: (state) => ({
        favorites: state.favorites,
        recentPages: state.recentPages,
        hiddenItems: state.hiddenItems,
        sidebarCollapsed: state.sidebarCollapsed,
      }),
    }
  )
);
