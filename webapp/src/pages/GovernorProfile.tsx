import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { ArrowLeft, User, Shield, TrendingUp, Award } from 'lucide-react';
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

export default function GovernorProfile() {
  const { id } = useParams<{ id: string }>();

  const { data: governor, isLoading: governorLoading } = useQuery({
    queryKey: ['governor', id],
    queryFn: () => apiService.getGovernor(id!),
    enabled: !!id,
  });

  const { data: history, isLoading: historyLoading } = useQuery({
    queryKey: ['governor-history', id],
    queryFn: () => apiService.getGovernorHistory(id!, 90),
    enabled: !!id,
  });

  if (governorLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="loading loading-spinner loading-lg"></div>
      </div>
    );
  }

  if (!governor) {
    return (
      <div className="alert alert-error">
        <span>Governor not found</span>
      </div>
    );
  }

  const historyData = history?.data?.map((item: any) => ({
    date: new Date(item.scan_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
    power: item.power,
    killpoints: item.killpoints,
  })) || [];

  return (
    <div className="space-y-6">
      {/* Back Button */}
      <Link to="/governors" className="btn btn-ghost gap-2">
        <ArrowLeft className="w-4 h-4" />
        Back to Governors
      </Link>

      {/* Governor Header */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-3xl font-bold flex items-center gap-3">
                <div className="avatar placeholder">
                  <div className="bg-primary text-primary-content rounded-full w-16">
                    <span className="text-2xl">{governor.name.charAt(0)}</span>
                  </div>
                </div>
                {governor.name}
              </h1>
              <div className="flex items-center gap-4 mt-2 text-base-content/60">
                <span className="flex items-center gap-1">
                  <User className="w-4 h-4" />
                  ID: {governor.governor_id}
                </span>
                {governor.alliance && (
                  <span className="flex items-center gap-1">
                    <Shield className="w-4 h-4" />
                    {governor.alliance}
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="stat bg-base-100 rounded-lg shadow">
          <div className="stat-figure text-primary">
            <TrendingUp className="w-8 h-8" />
          </div>
          <div className="stat-title">Power</div>
          <div className="stat-value text-primary number-display">
            {formatLargeNumber(governor.power)}
          </div>
        </div>

        <div className="stat bg-base-100 rounded-lg shadow">
          <div className="stat-figure text-secondary">
            <Award className="w-8 h-8" />
          </div>
          <div className="stat-title">Kill Points</div>
          <div className="stat-value text-secondary number-display">
            {formatLargeNumber(governor.killpoints)}
          </div>
        </div>

        <div className="stat bg-base-100 rounded-lg shadow">
          <div className="stat-title">T4 Kills</div>
          <div className="stat-value text-accent number-display">
            {formatLargeNumber(governor.t4_kills || 0)}
          </div>
        </div>

        <div className="stat bg-base-100 rounded-lg shadow">
          <div className="stat-title">T5 Kills</div>
          <div className="stat-value text-error number-display">
            {formatLargeNumber(governor.t5_kills || 0)}
          </div>
        </div>
      </div>

      {/* Additional Stats */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <h2 className="card-title">Additional Statistics</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <div className="text-sm text-base-content/60">Deaths</div>
              <div className="text-2xl font-bold number-display">
                {formatLargeNumber(governor.deads || 0)}
              </div>
            </div>
            <div>
              <div className="text-sm text-base-content/60">Alliance Helps</div>
              <div className="text-2xl font-bold number-display">
                {formatLargeNumber(governor.helps || 0)}
              </div>
            </div>
            <div>
              <div className="text-sm text-base-content/60">Resources Gathered</div>
              <div className="text-2xl font-bold number-display">
                {formatLargeNumber(governor.rss_gathered || 0)}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Historical Charts */}
      {historyData.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title">Historical Trends (Last 90 Days)</h2>
            {historyLoading ? (
              <div className="flex justify-center py-8">
                <div className="loading loading-spinner loading-lg"></div>
              </div>
            ) : (
              <div className="space-y-8">
                {/* Power Chart */}
                <div>
                  <h3 className="text-lg font-semibold mb-4">Power Growth</h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={historyData}>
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
                        dataKey="power"
                        stroke="#3b82f6"
                        strokeWidth={2}
                        dot={false}
                        name="Power"
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                {/* Kill Points Chart */}
                <div>
                  <h3 className="text-lg font-semibold mb-4">Kill Points Growth</h3>
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={historyData}>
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
                        dataKey="killpoints"
                        stroke="#8b5cf6"
                        strokeWidth={2}
                        dot={false}
                        name="Kill Points"
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
