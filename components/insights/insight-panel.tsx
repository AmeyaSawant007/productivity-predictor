'use client';

import { InsightsResponse } from '@/lib/types';
import { Card } from '@/components/ui/card';
import { Lightbulb, TrendingDown, AlertCircle } from 'lucide-react';

interface InsightPanelProps {
  insights: InsightsResponse;
}

const insightIcons = {
  focus_score: Lightbulb,
  productivity_score: TrendingDown,
  sleep_quality_score: AlertCircle,
  device_dependency_score: AlertCircle,
  notification_load: AlertCircle,
};

export function InsightPanel({ insights }: InsightPanelProps) {
  if (!insights.insights || insights.insights.length === 0) {
    return (
      <Card className="bg-slate-800/50 border-slate-700/50 p-6">
        <p className="text-slate-400">No insights generated yet. More data is needed.</p>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      {/* Summary */}
      <Card className="bg-gradient-to-r from-slate-800/50 to-slate-700/50 border-slate-700/50 p-4">
        <p className="text-sm text-slate-300">{insights.summary}</p>
      </Card>

      {/* Insights Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {insights.insights.map((insight, index) => {
          const Icon =
            insightIcons[insight.metric_support as keyof typeof insightIcons] || Lightbulb;
          const confidenceColor =
            insight.confidence >= 80
              ? 'text-emerald-400'
              : insight.confidence >= 60
                ? 'text-amber-400'
                : 'text-slate-400';

          return (
            <Card
              key={index}
              className="bg-slate-800/50 border-slate-700/50 p-6 hover:border-slate-600/50 transition-colors"
            >
              <div className="flex gap-4">
                <Icon className="w-6 h-6 text-slate-400 flex-shrink-0 mt-1" />
                <div className="flex-1">
                  <h4 className="font-semibold text-slate-50 mb-2">{insight.title}</h4>
                  <p className="text-sm text-slate-400 mb-3">{insight.description}</p>

                  <div className="flex items-center justify-between pt-3 border-t border-slate-700/50">
                    <span className="text-xs text-slate-500">
                      Based on: <span className="text-slate-300">{insight.metric_support}</span>
                    </span>
                    <span className={`text-xs font-semibold ${confidenceColor}`}>
                      {insight.confidence.toFixed(0)}% confidence
                    </span>
                  </div>
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Additional Context */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-4">
        <Card className="bg-blue-900/20 border-blue-700/50 p-4">
          <p className="text-xs text-blue-200 font-semibold mb-2">💡 Recommendation</p>
          <p className="text-sm text-blue-100/80">
            Use these insights to adjust your digital habits. Small changes can lead to significant improvements in wellbeing.
          </p>
        </Card>
        <Card className="bg-purple-900/20 border-purple-700/50 p-4">
          <p className="text-xs text-purple-200 font-semibold mb-2">📊 Data Quality</p>
          <p className="text-sm text-purple-100/80">
            Insights are based on your actual usage patterns. More data = more accurate recommendations.
          </p>
        </Card>
      </div>
    </div>
  );
}
