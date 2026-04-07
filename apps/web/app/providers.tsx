'use client';

import { ThemeProvider } from 'next-themes';
import type { ReactNode } from 'react';

import { AuthBootstrap } from '@/components/auth/AuthBootstrap';
import { ToastViewport } from '@/components/feedback/ToastViewport';

export default function Providers({ children }: { children: ReactNode }) {
  return (
    <ThemeProvider attribute="class" defaultTheme="system" enableSystem disableTransitionOnChange>
      <AuthBootstrap />
      <ToastViewport />
      {children}
    </ThemeProvider>
  );
}
