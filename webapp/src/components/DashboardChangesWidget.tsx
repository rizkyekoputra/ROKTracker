import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { apiService } from '../services/api';
import { formatNumber, formatRelativeTime } from '../utils/format';
import { TrendingUp, TrendingDown, UserPlus, UserMinus, ArrowRight } from 'lucide-react';

export default function DashboardChangesWidget() {
  const { data: diffSummary, isLoading, error } = useQuery({
    queryKey: ['scan-diff-summary'],
    queryFn: () => apiService.getScanDiffSummary(),
    refetchInterval: 60000, // Refresh every minute
    retry: false, // Don't retry if there aren't enough scans
  });

  if (isLoading) {
    return (
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <h2 className="card-title">Recent Changes</h2>
          <div className="flex items-center justify-center py-8">
            <div className="loading loading-spinner loading-md"></div>
          </div>
        </div>
      </div>
    );
  }

  // If there's an error or no data, it means not enough scans
  if (error || !diffSummary) {
    return (
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <h2 className="card-title">Recent Changes</h2>
          <div className="alert alert-info">
            <div>
              <div className="font-semibold">Not enough scans</div>
              <div className="text-sm">Run at least 2 scans to see comparison data</div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const ChangeIndicator = ({ value, percent, label }: { value: number; percent?: number; label: string }) => {
    const isPositive = value > 0;

    if (value === 0) {
      return (
        <div className="flex items-center justify-between p-3 rounded-lg bg-base-200">
          <span className="text-sm">{label}</span>
          <span className="text-sm text-base-content/60">No change</span>
        </div>
      );
    }

    return (
      <div className={`flex items-center justify-between p-3 rounded-lg ${isPositive ? 'bg-success/10' : 'bg-error/10'}`}>
        <span className="text-sm">{label}</span>
        <div className={`flex items-center gap-1 ${isPositive ? 'text-success' : 'text-error'}`}>
          {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
          <span className="font-semibold">
            {isPositive ? '+' : ''}{formatNumber(value)}
          </span>
          {percent !== undefined && (
            <span className="text-xs">
              ({isPositive ? '+' : ''}{percent.toFixed(1)}%)
            </span>
          )}
        </div>
      </div>
    );
  };

  return (
    <div className="card bg-base-100 shadow-xl">
      <div className="card-body">
        <div className="flex items-center justify-between">
          <h2 className="card-title">Recent Changes</h2>
          <Link to="/compare" className="btn btn-sm btn-ghost gap-2">
            View Details
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="text-sm text-base-content/60 mb-2">
          Comparing latest scan with previous
          <span className="ml-1">
            ({formatRelativeTime(diffSummary.scan_1.scan_date)})
          </span>
        </div>

        <div className="space-y-2">
          <ChangeIndicator
            label="Total Power"
            value={diffSummary.total_power_change}
            percent={diffSummary.total_power_change_pct}
          />

          <ChangeIndicator
            label="Average Power"
            value={diffSummary.avg_power_change}
          />

          <ChangeIndicator
            label="Governor Count"
            value={diffSummary.governor_count_change}
          />

          <ChangeIndicator
            label="Total Killpoints"
            value={diffSummary.total_killpoints_change}
          />
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-2 gap-2 mt-4 pt-4 border-t border-base-300">
          <div className="flex items-center gap-2 text-sm">
            <UserPlus className="w-4 h-4 text-success" />
            <span className="text-base-content/60">New</span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <UserMinus className="w-4 h-4 text-error" />
            <span className="text-base-content/60">Departed</span>
          </div>
        </div>

        <div className="text-xs text-base-content/60 text-center mt-2">
          <Link to="/compare" className="link link-hover">
            View full comparison with top gainers, losers, and more
          </Link>
        </div>
      </div>
    </div>
  );
}
