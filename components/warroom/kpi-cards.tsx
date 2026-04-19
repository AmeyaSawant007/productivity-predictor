'use client';

import { Metrics } from '@/lib/types';
import { Card } from '@/components/ui/card';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface KPICardsProps {
  metrics: Metrics;
}

const kpiConfig = {
  focus_score: {
    label: 'Focus Score',
    icon: '🎯',
    color: 'from-blue-500 to-blue-600',
    bgLight: 'bg-blue-50 dark:bg-blue-900/20',
  },
  productivity_score: {
    label: 'Productivity',
    icon: '⚡',
    color: 'from-amber-500 to-amber-600',
    bgLight: 'bg-amber-50 dark:bg-amber-900/20',
  },
  sleep_quality_score: {
    label: 'Sleep Quality',
    icon: '😴',
    color: 'from-purple-500 to-purple-600',
    bgLight: 'bg-purple-50 dark:bg-purple-900/20',
  },
  notification_load_score: {
    label: 'Notification Load',
    icon: '📢',
    color: 'from-red-500 to-red-600',
    bgLight: 'bg-red-50 dark:bg-red-900/20',
  },
  device_dependency_score: {
    label: 'Device Dependency',
    icon: '📱',
    color: 'from-cyan-500 to-cyan-600',
    bgLight: 'bg-cyan-50 dark:bg-cyan-900/20',
  },
};

function KPICard({
  label,
  value,
  icon,
  color,
  bgLight,
  trend,
}: {
  label: string;
  value: number;
  icon: string;
  color: string;
  bgLight: string;
  trend: 'up' | 'down' | 'stable';
}) {
  const TrendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus;
  const trendColor =
    trend === 'up' ? 'text-emerald-500' : trend === 'down' ? 'text-red-500' : 'text-slate-500';

  return (
    <Card className="bg-slate-800/50 border-slate-700/50 overflow-hidden hover:border-slate-600/50 transition-colors">
      <div className="p-6">
        <div className="flex items-start justify-between mb-4">
          <div>
            <p className="text-sm text-slate-400 mb-1">{label}</p>
            <h3 className="text-3xl font-bold text-slate-50">{value.toFixed(1)}</h3>
          </div>
          <span className="text-3xl">{icon}</span>
        </div>

        <div className="flex items-center justify-between">
          <div className="w-full bg-slate-700/50 rounded-full h-2 mr-3">
            <div
              className={`bg-gradient-to-r ${color} h-2 rounded-full transition-all duration-500`}
              style={{ width: `${Math.min(value, 100)}%` }}
            />
          </div>
          <TrendIcon className={`w-4 h-4 ${trendColor} flex-shrink-0`} />
        </div>
      </div>
    </Card>
  );
}

export function KPICards({ metrics }: KPICardsProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
      <KPICard
        label={kpiConfig.focus_score.label}
        value={metrics.focus_score}
        icon={kpiConfig.focus_score.icon}
        color={kpiConfig.focus_score.color}
        bgLight={kpiConfig.focus_score.bgLight}
        trend={metrics.trend_focus}
      />
      <KPICard
        label={kpiConfig.productivity_score.label}
        value={metrics.productivity_score}
        icon={kpiConfig.productivity_score.icon}
        color={kpiConfig.productivity_score.color}
        bgLight={kpiConfig.productivity_score.bgLight}
        trend={metrics.trend_productivity}
      />
      <KPICard
        label={kpiConfig.sleep_quality_score.label}
        value={metrics.sleep_quality_score}
        icon={kpiConfig.sleep_quality_score.icon}
        color={kpiConfig.sleep_quality_score.color}
        bgLight={kpiConfig.sleep_quality_score.bgLight}
        trend={metrics.trend_sleep}
      />
      <KPICard
        label={kpiConfig.notification_load_score.label}
        value={metrics.notification_load_score}
        icon={kpiConfig.notification_load_score.icon}
        color={kpiConfig.notification_load_score.color}
        bgLight={kpiConfig.notification_load_score.bgLight}
        trend={metrics.trend_notifications}
      />
      <KPICard
        label={kpiConfig.device_dependency_score.label}
        value={metrics.device_dependency_score}
        icon={kpiConfig.device_dependency_score.icon}
        color={kpiConfig.device_dependency_score.color}
        bgLight={kpiConfig.device_dependency_score.bgLight}
        trend="stable"
      />
    </div>
  );
}
