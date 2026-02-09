'use client';

import LoginClient from './LoginClient';
import { useAuth } from '../../src/contexts/AuthContext';
import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

export default function LoginPage() {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    // If user is already logged in, redirect to dashboard
    if (!loading && user) {
      router.push('/dashboard');
    }
  }, [user, loading, router]);

  // Show nothing while checking authentication state
  if (!loading && user) {
    return null;
  }

  return <LoginClient />;
}