'use client';

import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { Card } from '@/components/ui/card';
import { DailyData } from '@/lib/types';

interface TrendChartProps {
  data: DailyData[];
}

export function TrendChart({ data }: TrendChartProps) {
  // Take the last 30 days for the chart
  const chartData = data.slice(-30).map((d) => ({
    date: new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    focus: d.focus_minutes,
    productivity: d.productivity,
    notifications: d.notifications,
    sleep: d.sleep_hours * 10, // Scale for visibility
  }));

  return (
    <Card className="bg-slate-800/50 border-slate-700/50 p-6">
      <h3 className="text-lg font-semibold text-slate-50 mb-6">Last 30 Days Trends</h3>

      <div className="space-y-8">
        {/* Focus Trend */}
        <div>
          <p className="text-sm text-slate-400 mb-3">Daily Focus Time (minutes)</p>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#94a3b8" style={{ fontSize: '12px' }} />
              <YAxis stroke="#94a3b8" style={{ fontSize: '12px' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #475569',
                  borderRadius: '8px',
                }}
                labelStyle={{ color: '#cbd5e1' }}
              />
              <Line
                type="monotone"
                dataKey="focus"
                stroke="#3b82f6"
                dot={false}
                strokeWidth={2}
                isAnimationActive={true}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Productivity Trend */}
        <div>
          <p className="text-sm text-slate-400 mb-3">Productivity Score</p>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#94a3b8" style={{ fontSize: '12px' }} />
              <YAxis stroke="#94a3b8" style={{ fontSize: '12px' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #475569',
                  borderRadius: '8px',
                }}
                labelStyle={{ color: '#cbd5e1' }}
              />
              <Bar
                dataKey="productivity"
                fill="#f59e0b"
                isAnimationActive={true}
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Notifications vs Sleep */}
        <div>
          <p className="text-sm text-slate-400 mb-3">Notifications & Sleep Quality</p>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#94a3b8" style={{ fontSize: '12px' }} />
              <YAxis stroke="#94a3b8" style={{ fontSize: '12px' }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #475569',
                  borderRadius: '8px',
                }}
                labelStyle={{ color: '#cbd5e1' }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="notifications"
                stroke="#ef4444"
                dot={false}
                strokeWidth={2}
                isAnimationActive={true}
                name="Notifications"
              />
              <Line
                type="monotone"
                dataKey="sleep"
                stroke="#a855f7"
                dot={false}
                strokeWidth={2}
                isAnimationActive={true}
                name="Sleep Hours (×10)"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </Card>
  );
}
