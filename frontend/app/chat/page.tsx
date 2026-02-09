'use client';

import React from 'react';
import ChatWidget from '../../src/components/ChatWidget';
import ProtectedRoute from '../../src/components/ProtectedRoute';

export default function ChatPage() {
  return (
    <ProtectedRoute>
      <div className="container mx-auto p-4 bg-black">
        <h1 className="text-2xl font-bold mb-4">AI Chat Assistant</h1>
        <div className="max-w-4xl mx-auto">
          <ChatWidget />
        </div>
      </div>
    </ProtectedRoute>
  );
}