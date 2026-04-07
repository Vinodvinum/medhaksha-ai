import type { Metadata } from 'next';
import type { ReactNode } from 'react';

import Providers from './providers';
import './globals.css';

export const metadata: Metadata = {
  title: 'AI Learning Platform',
  description: 'Modern SaaS learning platform for Data Analyst, Data Scientist, and AI Engineer tracks.',
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}