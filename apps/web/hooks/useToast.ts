'use client';

import { useToastStore } from '@/store/useToastStore';

export function useToast() {
  const pushToast = useToastStore((state) => state.pushToast);

  return {
    success: (message: string, ttlMs?: number) => pushToast('success', message, ttlMs),
    error: (message: string, ttlMs?: number) => pushToast('error', message, ttlMs),
    info: (message: string, ttlMs?: number) => pushToast('info', message, ttlMs),
  };
}
