"use client";
import { ThemeProvider } from "next-themes";
import { Toaster } from "react-hot-toast";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";
import { AuthFlow } from "@/components/layout/auth-flow";

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient({ defaultOptions: { queries: { refetchOnWindowFocus: false } } }));

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider attribute="class" defaultTheme="light" enableSystem={false}>
        <AuthFlow>
          {children}
        </AuthFlow>
        <Toaster position="top-center" reverseOrder={false} />
      </ThemeProvider>
    </QueryClientProvider>
  );
}
