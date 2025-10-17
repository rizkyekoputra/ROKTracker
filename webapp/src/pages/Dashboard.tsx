import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import {
  Users,
  TrendingUp,
  Zap,
  Award,
  ArrowUp,
  ArrowDown,
  RefreshCw,
  Shield,
} from 'lucide-react';
import {
  formatLargeNumber,
  formatDate,
  formatRelativeTime,
  getChangeColor,
} from '../utils/format';
import DashboardChangesWidget from '../components/DashboardChangesWidget';

interface StatCardProps {
  title: string;
  value: string;
  change?: string;
  changeValue?: number;
  icon: React.ElementType;
  iconColor: string;
}

function StatCard({ title, value, change, changeValue, icon: Icon, iconColor }: StatCardProps) {
  return (
    <div className="stat bg-base-100 rounded-lg shadow-lg">
      <div className="stat-figure text-primary">
        <div className={`avatar ${iconColor}`}>
          <div className="w-12 h-12 rounded-full flex items-center justify-center">
            <Icon className="w-6 h-6" />
          </div>
        </div>
      </div>
      <div className="stat-title">{title}</div>
      <div className="stat-value text-2xl number-display">{value}</div>
      {change && (
        <div className={`stat-desc flex items-center gap-1 ${getChangeColor(changeValue)}`}>
          {changeValue !== undefined && changeValue > 0 && <ArrowUp className="w-4 h-4" />}
          {changeValue !== undefined && changeValue < 0 && <ArrowDown className="w-4 h-4" />}
          <span>{change}</span>
        </div>
      )}
    </div>
  );
}

export default function Dashboard() {
  const {
    data: summary,
    isLoading,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: apiService.getDashboardSummary,
    refetchInterval: 30000, // Refetch every 30 seconds
  });


  const { data: alliances } = useQuery({
    queryKey: ['alliances'],
    queryFn: apiService.getAlliances,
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
        <span>Error loading dashboard data. Please check if the API server is running.</span>
      </div>
    );
  }

  const topAlliances = alliances?.slice(0, 5) || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-base-content/60 mt-1">
            Real-time kingdom statistics and analytics
          </p>
        </div>
        <button
          onClick={() => refetch()}
          className={`btn btn-circle btn-ghost ${isFetching ? 'loading' : ''}`}
          disabled={isFetching}
        >
          {!isFetching && <RefreshCw className="w-5 h-5" />}
        </button>
      </div>

      {/* Latest Scan Info */}
      {summary?.latest_scan_date && (
        <div className="alert alert-info">
          <div>
            <div className="font-semibold">Latest Scan</div>
            <div className="text-sm">
              {formatDate(summary.latest_scan_date)} ({formatRelativeTime(summary.latest_scan_date)})
            </div>
          </div>
        </div>
      )}

      {/* Stats Grid */}
      <div className="stats stats-vertical lg:stats-horizontal shadow w-full">
        <StatCard
          title="Total Governors"
          value={summary?.total_governors?.toLocaleString() || '0'}
          icon={Users}
          iconColor="text-primary"
        />
        <StatCard
          title="Average Power"
          value={formatLargeNumber(summary?.avg_power)}
          change={
            summary?.power_change
              ? `${summary.power_change > 0 ? '+' : ''}${formatLargeNumber(summary.power_change)}`
              : undefined
          }
          changeValue={summary?.power_change}
          icon={TrendingUp}
          iconColor="text-secondary"
        />
        <StatCard
          title="Total Power"
          value={formatLargeNumber(summary?.total_power)}
          icon={Zap}
          iconColor="text-accent"
        />
        <StatCard
          title="Total T4/T5 Kills"
          value={formatLargeNumber(summary?.total_t4t5)}
          icon={Award}
          iconColor="text-error"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Top Alliances */}
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title">Top Alliances by Power</h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Alliance</th>
                    <th>Members</th>
                    <th>Total Power</th>
                  </tr>
                </thead>
                <tbody>
                  {topAlliances.map((alliance, index) => (
                    <tr key={alliance.alliance}>
                      <td>
                        <div className="badge badge-primary">{index + 1}</div>
                      </td>
                      <td className="font-semibold">{alliance.alliance}</td>
                      <td>{alliance.members}</td>
                      <td className="number-display">{formatLargeNumber(alliance.total_power)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title">Kingdom Overview</h2>
            <div className="space-y-4">
              <div className="stat bg-base-200 rounded-lg">
                <div className="stat-title">Total Alliances</div>
                <div className="stat-value text-primary">{alliances?.length || 0}</div>
              </div>
              <div className="stat bg-base-200 rounded-lg">
                <div className="stat-title">Average Kill Points</div>
                <div className="stat-value text-secondary number-display">
                  {formatLargeNumber(summary?.avg_killpoints)}
                </div>
              </div>
              <div className="stat bg-base-200 rounded-lg">
                <div className="stat-title">Total Kill Points</div>
                <div className="stat-value text-accent number-display">
                  {formatLargeNumber(summary?.total_killpoints)}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Changes Widget */}
      <DashboardChangesWidget />

      {/* Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <a href="/governors" className="card bg-base-100 shadow-xl hover:shadow-2xl transition-shadow">
          <div className="card-body">
            <h3 className="card-title">
              <Users className="w-5 h-5" />
              View All Governors
            </h3>
            <p>Browse, search, and filter all scanned governors</p>
          </div>
        </a>
        <a href="/alliances" className="card bg-base-100 shadow-xl hover:shadow-2xl transition-shadow">
          <div className="card-body">
            <h3 className="card-title">
              <Shield className="w-5 h-5" />
              Alliance Statistics
            </h3>
            <p>Detailed stats and rankings for all alliances</p>
          </div>
        </a>
        <a href="/trends" className="card bg-base-100 shadow-xl hover:shadow-2xl transition-shadow">
          <div className="card-body">
            <h3 className="card-title">
              <TrendingUp className="w-5 h-5" />
              Kingdom Trends
            </h3>
            <p>Historical data and trend analysis</p>
          </div>
        </a>
      </div>
    </div>
  );
}
