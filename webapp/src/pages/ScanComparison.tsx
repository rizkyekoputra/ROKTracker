import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { formatNumber, formatDate } from '../utils/format';
import { ArrowUp, ArrowDown, Users, TrendingUp, TrendingDown, UserPlus, UserMinus, Shuffle, Download } from 'lucide-react';
import { downloadCSV, prepareComparisonForExport } from '../utils/export';

export default function ScanComparison() {
  const [selectedScan1, setSelectedScan1] = useState<string>('');
  const [selectedScan2, setSelectedScan2] = useState<string>('');

  // Fetch available scans
  const { data: scans } = useQuery({
    queryKey: ['scans-list'],
    queryFn: () => apiService.getScansList(50),
  });

  // Fetch comparison data (defaults to latest vs previous if no selections)
  const { data: comparison, isLoading, error } = useQuery({
    queryKey: ['scan-comparison', selectedScan1, selectedScan2],
    queryFn: () => apiService.compareScans(
      selectedScan1 || undefined,
      selectedScan2 || undefined
    ),
    enabled: true,
    retry: false, // Don't retry if there aren't enough scans
  });

  const handleExportComparison = () => {
    if (!comparison) return;
    const exportData = prepareComparisonForExport(comparison);
    const timestamp = new Date().toISOString().split('T')[0];

    // Export summary
    downloadCSV([exportData.summary], `scan-comparison-summary-${timestamp}`);

    // Export top gainers
    if (exportData.top_power_gainers.length > 0) {
      downloadCSV(exportData.top_power_gainers, `scan-comparison-top-power-gainers-${timestamp}`);
    }

    // Export top losers
    if (exportData.top_power_losers.length > 0) {
      downloadCSV(exportData.top_power_losers, `scan-comparison-top-power-losers-${timestamp}`);
    }

    // Export new governors
    if (exportData.new_governors.length > 0) {
      downloadCSV(exportData.new_governors, `scan-comparison-new-governors-${timestamp}`);
    }

    // Export departed governors
    if (exportData.departed_governors.length > 0) {
      downloadCSV(exportData.departed_governors, `scan-comparison-departed-governors-${timestamp}`);
    }

    // Export alliance changes if any
    if (exportData.alliance_changes && exportData.alliance_changes.length > 0) {
      downloadCSV(exportData.alliance_changes, `scan-comparison-alliance-changes-${timestamp}`);
    }
  };

  const ChangeIndicator = ({ value, percent }: { value: number; percent?: number }) => {
    const isPositive = value > 0;

    if (value === 0) {
      return <span className="text-base-content/60">No change</span>;
    }

    return (
      <div className={`flex items-center gap-1 ${isPositive ? 'text-success' : 'text-error'}`}>
        {isPositive ? <ArrowUp className="w-4 h-4" /> : <ArrowDown className="w-4 h-4" />}
        <span className="font-semibold">
          {isPositive ? '+' : ''}{formatNumber(value)}
        </span>
        {percent !== undefined && (
          <span className="text-sm">
            ({isPositive ? '+' : ''}{percent.toFixed(2)}%)
          </span>
        )}
      </div>
    );
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="loading loading-spinner loading-lg"></div>
      </div>
    );
  }

  if (error || !comparison) {
    return (
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold">Scan Comparison</h1>
          <p className="text-base-content/60 mt-1">
            Compare kingdom scans to track changes over time
          </p>
        </div>

        <div className="alert alert-warning">
          <div>
            <div className="font-semibold">Not enough scans available</div>
            <div className="text-sm mt-1">
              You need at least 2 scans to use the comparison feature.
              Please run another scan using the desktop application.
            </div>
            {error && (
              <div className="text-xs mt-2 opacity-70">
                Error: {error.message}
              </div>
            )}
          </div>
        </div>

        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title">How to get started</h2>
            <ol className="list-decimal list-inside space-y-2">
              <li>Run a scan using the RokTracker desktop application</li>
              <li>Wait for some time (hours/days) for changes to occur</li>
              <li>Run another scan</li>
              <li>Return here to see the comparison!</li>
            </ol>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Scan Comparison</h1>
          <p className="text-base-content/60 mt-1">
            Compare kingdom scans to track changes over time
          </p>
        </div>

        {/* Export Button */}
        <button
          onClick={handleExportComparison}
          className="btn btn-primary gap-2"
          disabled={!comparison}
        >
          <Download className="w-5 h-5" />
          Export All Results
        </button>
      </div>

      {/* Scan Selectors */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <h2 className="card-title">Select Scans to Compare</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="form-control">
              <label className="label">
                <span className="label-text">Newer Scan (Scan 1)</span>
              </label>
              <select
                className="select select-bordered w-full"
                value={selectedScan1}
                onChange={(e) => setSelectedScan1(e.target.value)}
              >
                <option value="">Latest Scan (Default)</option>
                {scans?.map((scan) => (
                  <option key={scan.scan_id} value={scan.scan_id}>
                    {scan.scan_name} - {formatDate(scan.scan_date)}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-control">
              <label className="label">
                <span className="label-text">Older Scan (Scan 2)</span>
              </label>
              <select
                className="select select-bordered w-full"
                value={selectedScan2}
                onChange={(e) => setSelectedScan2(e.target.value)}
              >
                <option value="">Previous Scan (Default)</option>
                {scans?.map((scan) => (
                  <option key={scan.scan_id} value={scan.scan_id}>
                    {scan.scan_name} - {formatDate(scan.scan_date)}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="mt-4 p-4 bg-base-200 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-base-content/60">Comparing</div>
                <div className="font-semibold">{comparison.scan_1.scan_name}</div>
                <div className="text-xs text-base-content/60">{formatDate(comparison.scan_1.scan_date)}</div>
              </div>
              <div className="text-2xl">vs</div>
              <div>
                <div className="text-sm text-base-content/60">With</div>
                <div className="font-semibold">{comparison.scan_2.scan_name}</div>
                <div className="text-xs text-base-content/60">{formatDate(comparison.scan_2.scan_date)}</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Summary Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="stats shadow">
          <div className="stat">
            <div className="stat-figure text-primary">
              <TrendingUp className="w-8 h-8" />
            </div>
            <div className="stat-title">Total Power Change</div>
            <div className="stat-value text-xl">
              <ChangeIndicator
                value={comparison.summary.total_power_change}
                percent={comparison.summary.total_power_change_pct}
              />
            </div>
          </div>
        </div>

        <div className="stats shadow">
          <div className="stat">
            <div className="stat-figure text-secondary">
              <Users className="w-8 h-8" />
            </div>
            <div className="stat-title">Governor Count</div>
            <div className="stat-value text-xl">
              <ChangeIndicator value={comparison.summary.governor_count_change} />
            </div>
          </div>
        </div>

        <div className="stats shadow">
          <div className="stat">
            <div className="stat-figure text-success">
              <UserPlus className="w-8 h-8" />
            </div>
            <div className="stat-title">New Governors</div>
            <div className="stat-value text-success">
              {comparison.summary.new_governors_count}
            </div>
          </div>
        </div>

        <div className="stats shadow">
          <div className="stat">
            <div className="stat-figure text-error">
              <UserMinus className="w-8 h-8" />
            </div>
            <div className="stat-title">Departed Governors</div>
            <div className="stat-value text-error">
              {comparison.summary.departed_governors_count}
            </div>
          </div>
        </div>
      </div>

      {/* Top Power Gainers */}
      {comparison.top_gainers.power.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title flex items-center gap-2">
              <TrendingUp className="w-6 h-6 text-success" />
              Top Power Gainers
            </h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Governor</th>
                    <th>Alliance</th>
                    <th>Current Power</th>
                    <th>Change</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.top_gainers.power.map((gov, index) => (
                    <tr key={gov.governor_id}>
                      <td>{index + 1}</td>
                      <td className="font-semibold">{gov.name}</td>
                      <td>
                        <div className="badge badge-outline">{gov.alliance || 'None'}</div>
                      </td>
                      <td>{formatNumber(gov.power || 0)}</td>
                      <td>
                        <ChangeIndicator
                          value={gov.power_change || 0}
                          percent={gov.power_change_pct}
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Top Power Losers */}
      {comparison.top_losers.power.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title flex items-center gap-2">
              <TrendingDown className="w-6 h-6 text-error" />
              Top Power Losers
            </h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Governor</th>
                    <th>Alliance</th>
                    <th>Current Power</th>
                    <th>Change</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.top_losers.power.map((gov, index) => (
                    <tr key={gov.governor_id}>
                      <td>{index + 1}</td>
                      <td className="font-semibold">{gov.name}</td>
                      <td>
                        <div className="badge badge-outline">{gov.alliance || 'None'}</div>
                      </td>
                      <td>{formatNumber(gov.power || 0)}</td>
                      <td>
                        <ChangeIndicator
                          value={gov.power_change || 0}
                          percent={gov.power_change_pct}
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Top Killpoint Gainers */}
      {comparison.top_gainers.killpoints.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title flex items-center gap-2">
              <TrendingUp className="w-6 h-6 text-warning" />
              Top Killpoint Gainers
            </h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Rank</th>
                    <th>Governor</th>
                    <th>Alliance</th>
                    <th>Current Killpoints</th>
                    <th>Change</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.top_gainers.killpoints.map((gov, index) => (
                    <tr key={gov.governor_id}>
                      <td>{index + 1}</td>
                      <td className="font-semibold">{gov.name}</td>
                      <td>
                        <div className="badge badge-outline">{gov.alliance || 'None'}</div>
                      </td>
                      <td>{formatNumber(gov.killpoints || 0)}</td>
                      <td>
                        <ChangeIndicator
                          value={gov.killpoints_change || 0}
                          percent={gov.killpoints_change_pct}
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* New Governors */}
      {comparison.new_governors.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title flex items-center gap-2">
              <UserPlus className="w-6 h-6 text-success" />
              New Governors ({comparison.new_governors.length})
            </h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Governor</th>
                    <th>Alliance</th>
                    <th>Power</th>
                    <th>Killpoints</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.new_governors.slice(0, 20).map((gov) => (
                    <tr key={gov.governor_id}>
                      <td className="font-semibold">{gov.name}</td>
                      <td>
                        <div className="badge badge-success badge-outline">{gov.alliance || 'None'}</div>
                      </td>
                      <td>{formatNumber(gov.power)}</td>
                      <td>{formatNumber(gov.killpoints)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {comparison.new_governors.length > 20 && (
              <div className="text-sm text-base-content/60 text-center">
                Showing 20 of {comparison.new_governors.length} new governors
              </div>
            )}
          </div>
        </div>
      )}

      {/* Departed Governors */}
      {comparison.departed_governors.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title flex items-center gap-2">
              <UserMinus className="w-6 h-6 text-error" />
              Departed Governors ({comparison.departed_governors.length})
            </h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Governor</th>
                    <th>Alliance</th>
                    <th>Power</th>
                    <th>Killpoints</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.departed_governors.slice(0, 20).map((gov) => (
                    <tr key={gov.governor_id}>
                      <td className="font-semibold">{gov.name}</td>
                      <td>
                        <div className="badge badge-error badge-outline">{gov.alliance || 'None'}</div>
                      </td>
                      <td>{formatNumber(gov.power)}</td>
                      <td>{formatNumber(gov.killpoints)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {comparison.departed_governors.length > 20 && (
              <div className="text-sm text-base-content/60 text-center">
                Showing 20 of {comparison.departed_governors.length} departed governors
              </div>
            )}
          </div>
        </div>
      )}

      {/* Alliance Changes */}
      {comparison.alliance_changes.length > 0 && (
        <div className="card bg-base-100 shadow-xl">
          <div className="card-body">
            <h2 className="card-title flex items-center gap-2">
              <Shuffle className="w-6 h-6 text-info" />
              Alliance Changes ({comparison.alliance_changes.length})
            </h2>
            <div className="overflow-x-auto">
              <table className="table table-zebra">
                <thead>
                  <tr>
                    <th>Governor</th>
                    <th>Power</th>
                    <th>Old Alliance</th>
                    <th></th>
                    <th>New Alliance</th>
                  </tr>
                </thead>
                <tbody>
                  {comparison.alliance_changes.map((gov) => (
                    <tr key={gov.governor_id}>
                      <td className="font-semibold">{gov.name}</td>
                      <td>{formatNumber(gov.power)}</td>
                      <td>
                        <div className="badge badge-outline">{gov.old_alliance || 'None'}</div>
                      </td>
                      <td className="text-center">→</td>
                      <td>
                        <div className="badge badge-info badge-outline">{gov.alliance || 'None'}</div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
