'use client';

import { useRef } from 'react';
import Link from 'next/link';
import { apiClient } from '@/lib/api';

export function Header() {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      const result = await apiClient.uploadCSV(file);
      alert(`Upload successful: ${result.message}`);
      // Refresh the page to reload data
      window.location.reload();
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      alert(`Upload failed: ${message}`);
    }
  };

  return (
    <header className="border-b border-slate-700/50 bg-slate-900/50 backdrop-blur-sm sticky top-0 z-50">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-50">Digital War Room</h1>
            <p className="text-sm text-slate-400 mt-1">
              Real-time intelligence on your digital wellbeing
            </p>
          </div>
          <div className="flex items-center gap-4">
            <Link
              href="/predict"
              className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-md text-sm font-medium transition-colors"
            >
              Predict Wellbeing
            </Link>
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv"
              onChange={handleFileUpload}
              className="hidden"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md text-sm font-medium transition-colors"
            >
              Upload CSV
            </button>
            <div className="text-right">
              <p className="text-xs text-slate-500">v1.0 Analytics Engine</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
