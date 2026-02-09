'use client';

import { Providers } from './providers';

export default function ClientWrapper({ children }) {
  return <Providers>{children}</Providers>;
}