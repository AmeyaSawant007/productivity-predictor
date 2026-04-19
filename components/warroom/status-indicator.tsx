'use client';

import { WarRoomStatus } from '@/lib/types';
import { Card } from '@/components/ui/card';
import { AlertTriangle, TrendingUp, AlertCircle, Zap } from 'lucide-react';

interface StatusIndicatorProps {
  status: WarRoomStatus;
}

const statusConfig = {
  thriving: {
    bgColor: 'bg-emerald-900/20',
    borderColor: 'border-emerald-700/50',
    textColor: 'text-emerald-200',
    dotColor: 'bg-emerald-500',
    icon: TrendingUp,
    label: 'THRIVING',
    description: 'Your digital wellbeing is optimal',
  },
  balanced: {
    bgColor: 'bg-blue-900/20',
    borderColor: 'border-blue-700/50',
    textColor: 'text-blue-200',
    dotColor: 'bg-blue-500',
    icon: TrendingUp,
    label: 'BALANCED',
    description: 'Digital health is stable',
  },
  distracted: {
    bgColor: 'bg-amber-900/20',
    borderColor: 'border-amber-700/50',
    textColor: 'text-amber-200',
    dotColor: 'bg-amber-500',
    icon: AlertCircle,
    label: 'DISTRACTED',
    description: 'Attention fragmentation detected',
  },
  overloaded: {
    bgColor: 'bg-red-900/20',
    borderColor: 'border-red-700/50',
    textColor: 'text-red-200',
    dotColor: 'bg-red-500',
    icon: AlertTriangle,
    label: 'OVERLOADED',
    description: 'Digital wellbeing requires attention',
  },
  unknown: {
    bgColor: 'bg-slate-900/20',
    borderColor: 'border-slate-700/50',
    textColor: 'text-slate-400',
    dotColor: 'bg-slate-500',
    icon: Zap,
    label: 'UNKNOWN',
    description: 'Insufficient data for analysis',
  },
};

export function WarRoomStatusIndicator({ status }: StatusIndicatorProps) {
  const config = statusConfig[status.status as keyof typeof statusConfig];
  const Icon = config.icon;

  return (
    <Card className={`${config.bgColor} border-2 ${config.borderColor} overflow-hidden`}>
      <div className="p-8">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-4">
              <div className={`w-3 h-3 rounded-full ${config.dotColor} animate-pulse`} />
              <span className={`text-sm font-semibold tracking-widest ${config.textColor}`}>
                {config.label}
              </span>
            </div>

            <div className="mb-6">
              <h2 className={`text-4xl font-bold ${config.textColor} mb-2`}>
                {status.overall_score.toFixed(0)}/100
              </h2>
              <p className="text-slate-300">{config.description}</p>
            </div>

            <div className="space-y-2">
              <div className="flex items-start gap-3">
                <Icon className={`w-5 h-5 ${config.textColor} flex-shrink-0 mt-0.5`} />
                <div>
                  <p className="text-sm font-semibold text-slate-200">Primary Threat</p>
                  <p className="text-sm text-slate-400">{status.primary_threat}</p>
                </div>
              </div>
              {status.secondary_threat && (
                <div className="flex items-start gap-3">
                  <Icon className={`w-5 h-5 ${config.textColor} flex-shrink-0 mt-0.5`} />
                  <div>
                    <p className="text-sm font-semibold text-slate-200">Secondary Concern</p>
                    <p className="text-sm text-slate-400">{status.secondary_threat}</p>
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="ml-8">
            <div
              className={`w-40 h-40 rounded-full flex items-center justify-center ${config.bgColor} border-2 ${config.borderColor}`}
            >
              <div className="text-center">
                <Icon className={`w-16 h-16 ${config.textColor} mx-auto mb-2`} />
                <p className={`text-xs font-semibold ${config.textColor} tracking-wider`}>
                  {config.label}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Card>
  );
}
