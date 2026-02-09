'use client';

import DashboardClient from './DashboardClient';
import ProtectedRoute from '../../src/components/ProtectedRoute';

export default function DashboardPage() {
  return (
    <ProtectedRoute>
      <DashboardClient />
    </ProtectedRoute>
  );
}