import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { formatLargeNumber } from '../utils/format';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';

export default function Trends() {
  const [days, setDays] = useState(30);

  const { data, isLoading, error } = useQuery({
    queryKey: ['trends', days],
    queryFn: () => apiService.getKingdomTrends(days),
    refetchInterval: 60000,
  });

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="loading loading-spinner loading-lg"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="alert alert-error">
        <span>Error loading trends data</span>
      </div>
    );
  }

  const trendsData = data?.data?.map((item: any) => ({
    date: new Date(item.scan_date).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
    }),
    avgPower: item.avg_power,
    avgKillpoints: item.avg_killpoints,
    activeGovernors: item.active_governors,
    totalT4T5: item.total_t4t5_kills,
  })) || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Kingdom Trends</h1>
          <p className="text-base-content/60 mt-1">
            Historical analysis of kingdom statistics
          </p>
        </div>

        {/* Time Range Selector */}
        <div className="form-control">
          <select
            className="select select-bordered"
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
          >
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
            <option value={60}>Last 60 days</option>
            <option value={90}>Last 90 days</option>
          </select>
        </div>
      </div>

      {trendsData.length === 0 ? (
        <div className="alert alert-info">
          <span>No trend data available for the selected time period.</span>
        </div>
      ) : (
        <>
          {/* Average Power Trend */}
          <div className="card bg-base-100 shadow-xl">
            <div className="card-body">
              <h2 className="card-title">Average Power Trend</h2>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trendsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={(value) => formatLargeNumber(value)} />
                  <Tooltip
                    formatter={(value: number) => formatLargeNumber(value)}
                    labelStyle={{ color: '#000' }}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="avgPower"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={{ r: 3 }}
                    name="Average Power"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Average Kill Points Trend */}
          <div className="card bg-base-100 shadow-xl">
            <div className="card-body">
              <h2 className="card-title">Average Kill Points Trend</h2>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trendsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={(value) => formatLargeNumber(value)} />
                  <Tooltip
                    formatter={(value: number) => formatLargeNumber(value)}
                    labelStyle={{ color: '#000' }}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="avgKillpoints"
                    stroke="#8b5cf6"
                    strokeWidth={2}
                    dot={{ r: 3 }}
                    name="Average Kill Points"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Active Governors Trend */}
          <div className="card bg-base-100 shadow-xl">
            <div className="card-body">
              <h2 className="card-title">Active Governors Trend</h2>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trendsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis />
                  <Tooltip labelStyle={{ color: '#000' }} />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="activeGovernors"
                    stroke="#34d399"
                    strokeWidth={2}
                    dot={{ r: 3 }}
                    name="Active Governors"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Total T4/T5 Kills Trend */}
          <div className="card bg-base-100 shadow-xl">
            <div className="card-body">
              <h2 className="card-title">Total T4/T5 Kills Trend</h2>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={trendsData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={(value) => formatLargeNumber(value)} />
                  <Tooltip
                    formatter={(value: number) => formatLargeNumber(value)}
                    labelStyle={{ color: '#000' }}
                  />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="totalT4T5"
                    stroke="#ef4444"
                    strokeWidth={2}
                    dot={{ r: 3 }}
                    name="Total T4/T5 Kills"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
