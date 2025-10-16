import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { formatDate, formatRelativeTime } from '../utils/format';
import { Calendar, Users, CheckCircle } from 'lucide-react';

export default function Scans() {
  const { data: scans, isLoading, error } = useQuery({
    queryKey: ['scans-list'],
    queryFn: () => apiService.getScansList(100),
    refetchInterval: 30000,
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
        <span>Error loading scans data</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold">Scan History</h1>
        <p className="text-base-content/60 mt-1">
          View all completed scans and their details
        </p>
      </div>

      {/* Stats */}
      <div className="stats shadow w-full">
        <div className="stat">
          <div className="stat-figure text-primary">
            <CheckCircle className="w-8 h-8" />
          </div>
          <div className="stat-title">Total Scans</div>
          <div className="stat-value text-primary">{scans?.length || 0}</div>
        </div>
      </div>

      {/* Scans List */}
      <div className="space-y-4">
        {scans?.map((scan, index) => (
          <div key={scan.scan_id} className="card bg-base-100 shadow-xl hover:shadow-2xl transition-shadow">
            <div className="card-body">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <div className="badge badge-primary badge-lg">#{scans.length - index}</div>
                    <h3 className="card-title">{scan.scan_name || 'Kingdom Scan'}</h3>
                    {index === 0 && (
                      <div className="badge badge-success">Latest</div>
                    )}
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
                    <div className="flex items-center gap-2">
                      <Calendar className="w-5 h-5 text-primary" />
                      <div>
                        <div className="text-xs text-base-content/60">Scan Date</div>
                        <div className="font-semibold">{formatDate(scan.scan_date)}</div>
                        <div className="text-sm text-base-content/60">
                          {formatRelativeTime(scan.scan_date)}
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <Users className="w-5 h-5 text-secondary" />
                      <div>
                        <div className="text-xs text-base-content/60">Governors Scanned</div>
                        <div className="font-semibold text-lg">
                          {scan.total_governors.toLocaleString()}
                        </div>
                      </div>
                    </div>

                    <div>
                      <div className="text-xs text-base-content/60">Scan ID</div>
                      <div className="font-mono text-sm">{scan.scan_id}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {(!scans || scans.length === 0) && (
        <div className="alert alert-info">
          <span>No scans found. Run a scan using the desktop application to see data here.</span>
        </div>
      )}
    </div>
  );
}
