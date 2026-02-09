'use client';

import { AuthProvider } from '../src/contexts/AuthContext';
import { ThemeProvider as NextThemesProvider } from 'next-themes';
import { Toaster } from '@/components/components/ui/toaster';
import Chatbot from '../src/components/Chatbot';

export function Providers({ children }) {
  return (
    <NextThemesProvider attribute="class" defaultTheme="system" enableSystem>
      <AuthProvider>
        {children}
        <Toaster />
        <Chatbot />
      </AuthProvider>
    </NextThemesProvider>
  );
}