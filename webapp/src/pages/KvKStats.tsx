import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { Download, FileDown, ArrowUp, Trophy, Zap } from 'lucide-react';
import { downloadCSV, downloadJSON } from '../utils/export';
import { formatLargeNumber, formatNumber } from '../utils/format';
import { calculateKvKPoints } from '../utils/kvkPoints';
import DualScanSelector from '../components/DualScanSelector';

// Hardcoded goals
const DEATH_GOAL = 600_000;
const KILLPOINTS_GOAL = 62_500_000;

type SortField = 'name' | 'power' | 't5_kills' | 't4_kills' | 'deads' | 'killpoints' | 'kvk_points';
type SortOrder = 'asc' | 'desc';

export default function KvKStats() {
  const [page, setPage] = useState(1);
  const [limit] = useState(50);
  const [sortBy, setSortBy] = useState<SortField>('kvk_points');
  const [order, setOrder] = useState<SortOrder>('desc');
  const [baseScanId, setBaseScanId] = useState<string | null>('auto');
  const [currentScanId, setCurrentScanId] = useState<string | null>('latest');

  const { data, isLoading, error } = useQuery({
    queryKey: ['kvk-stats', page, limit, sortBy, order, baseScanId, currentScanId],
    queryFn: () =>
      apiService.getGovernors({
        page,
        limit,
        sort_by: sortBy,
        order,
        base_scan_id: baseScanId || undefined,
        current_scan_id: currentScanId || undefined,
      }),
    refetchInterval: 30000,
  });

  const handleExportCSV = () => {
    if (!governors || governors.length === 0) return;
    const exportData = governors.map((gov, idx) => ({
      Rank: (page - 1) * limit + idx + 1,
      Governor: gov.name,
      ID: gov.governor_id,
      Alliance: gov.alliance || '-',
      Power: gov.power,
      'T5 Kills': gov.t5_kills || 0,
      'T4 Kills': gov.t4_kills || 0,
      Deaths: gov.deads || 0,
      'Killpoints': gov.killpoints || 0,
      'Death Progress': gov.deads ? ((gov.deads / DEATH_GOAL) * 100).toFixed(2) : '0',
      'KP Progress': gov.killpoints ? ((gov.killpoints / KILLPOINTS_GOAL) * 100).toFixed(2) : '0',
      'Total Points': gov.kvk_points || 0,
    }));
    const timestamp = new Date().toISOString().split('T')[0];
    downloadCSV(exportData, `kvk-stats-${timestamp}`);
  };

  const handleExportJSON = () => {
    if (!governors || governors.length === 0) return;
    const timestamp = new Date().toISOString().split('T')[0];
    downloadJSON(governors, `kvk-stats-${timestamp}`);
  };

  const handleSort = (field: SortField) => {
    if (sortBy === field) {
      setOrder(order === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setOrder('desc');
    }
    setPage(1);
  };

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
        <span>Error loading KvK Stats data</span>
      </div>
    );
  }

  const governors = (data?.data || []).map((gov) => ({
    ...gov,
    kvk_points: calculateKvKPoints(gov),
  }));

  const pagination = data?.pagination;

  // Render rank badge
  const getRankBadge = (rank: number) => {
    switch (rank) {
      case 1:
        return <span className="text-lg">🥇</span>;
      case 2:
        return <span className="text-lg">🥈</span>;
      case 3:
        return <span className="text-lg">🥉</span>;
      default:
        return <span className="font-semibold text-sm">{rank}</span>;
    }
  };

  // Progress bar component
  const ProgressBar = ({
    value,
    goal,
    color,
  }: {
    value: number;
    goal: number;
    color: 'blue' | 'red';
  }) => {
    const percentage = Math.min((value / goal) * 100, 100);
    const displayPercentage = ((value / goal) * 100).toFixed(1);
    const bgColor = color === 'blue' ? 'bg-blue-500' : 'bg-red-500';

    return (
      <div className="flex flex-col gap-1">
        <div className="w-full bg-base-300 rounded-full h-6 overflow-hidden relative">
          <div className={`${bgColor} h-full transition-all duration-300`} style={{ width: `${percentage}%` }}></div>
          <span className="absolute inset-0 flex items-center justify-center text-xs font-semibold text-base-content pointer-events-none">
            {displayPercentage}%
          </span>
        </div>
      </div>
    );
  };

  // Sort indicator icon
  const SortIndicator = ({ field }: { field: SortField }) => {
    if (sortBy !== field) return null;
    return <span className="ml-1">{order === 'desc' ? '↓' : '↑'}</span>;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">KvK Stats</h1>
          <p className="text-base-content/60 mt-1">War Comparison Dashboard</p>
        </div>

        {/* Export Buttons */}
        <div className="dropdown dropdown-end">
          <label tabIndex={0} className="btn btn-primary gap-2">
            <Download className="w-5 h-5" />
            Export
          </label>
          <ul tabIndex={0} className="dropdown-content z-[1] menu p-2 shadow bg-base-100 rounded-box w-52 mt-2">
            <li>
              <button onClick={handleExportCSV} className="flex items-center gap-2">
                <FileDown className="w-4 h-4" />
                Export as CSV
              </button>
            </li>
            <li>
              <button onClick={handleExportJSON} className="flex items-center gap-2">
                <FileDown className="w-4 h-4" />
                Export as JSON
              </button>
            </li>
          </ul>
        </div>
      </div>

      {/* Scan Selector */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <DualScanSelector
            baseScanId={baseScanId}
            comparisonScanId={currentScanId}
            onBaseScanChange={(scanId) => {
              setBaseScanId(scanId);
              setPage(1);
            }}
            onComparisonScanChange={(scanId) => {
              setCurrentScanId(scanId);
              setPage(1);
            }}
          />
        </div>
      </div>

      {/* Goals Info */}
      <div className="alert alert-info">
        <div className="flex items-start gap-3">
          <Zap className="w-5 h-5 flex-shrink-0" />
          <div>
            <h3 className="font-semibold mb-1">War Goals</h3>
            <p className="text-sm">
              Death Goal: <span className="font-bold">{formatNumber(DEATH_GOAL)}</span> •
              Kill Points Goal: <span className="font-bold">{formatLargeNumber(KILLPOINTS_GOAL)}</span>
            </p>
          </div>
        </div>
      </div>

      {/* Leaderboard Table */}
      <div className="card bg-base-100 shadow-xl overflow-x-auto">
        <table className="table table-zebra w-full">
          <thead className="bg-base-200">
            <tr>
              <th className="w-16 text-center">
                <button onClick={() => handleSort('name')} className="btn btn-ghost btn-sm">
                  Rank <SortIndicator field="name" />
                </button>
              </th>
              <th>
                <button onClick={() => handleSort('name')} className="btn btn-ghost btn-sm">
                  Governor <SortIndicator field="name" />
                </button>
              </th>
              <th className="text-right">
                <button onClick={() => handleSort('power')} className="btn btn-ghost btn-sm">
                  Power <SortIndicator field="power" />
                </button>
              </th>
              <th className="text-center">
                <button onClick={() => handleSort('t5_kills')} className="btn btn-ghost btn-sm">
                  T5 Kills <SortIndicator field="t5_kills" />
                </button>
              </th>
              <th className="text-center">
                <button onClick={() => handleSort('t4_kills')} className="btn btn-ghost btn-sm">
                  T4 Kills <SortIndicator field="t4_kills" />
                </button>
              </th>
              <th className="text-center">
                <button onClick={() => handleSort('deads')} className="btn btn-ghost btn-sm">
                  Deaths <SortIndicator field="deads" />
                </button>
              </th>
              <th className="text-center">
                <button onClick={() => handleSort('killpoints')} className="btn btn-ghost btn-sm">
                  KP Progress <SortIndicator field="killpoints" />
                </button>
              </th>
              <th className="text-center">
                <button onClick={() => handleSort('kvk_points')} className="btn btn-ghost btn-sm">
                  Total Points <SortIndicator field="kvk_points" />
                </button>
              </th>
            </tr>
          </thead>
          <tbody>
            {governors.map((gov, idx) => {
              const rank = (page - 1) * limit + idx + 1;

              return (
                <tr key={gov.governor_id} className="hover">
                  <td className="text-center font-bold">{getRankBadge(rank)}</td>
                  <td>
                    <div className="flex items-center gap-2">
                      <div>
                        <div className="font-semibold text-green-500">{gov.name}</div>
                        <div className="text-xs text-base-content/60">{gov.governor_id}</div>
                      </div>
                    </div>
                  </td>
                  <td className="text-right font-semibold">{formatLargeNumber(gov.power)}</td>
                  <td className="text-center">
                    <span className="font-semibold text-green-500 flex items-center justify-center gap-1">
                      <ArrowUp className="w-4 h-4" />
                      {formatLargeNumber(gov.t5_kills || 0)}
                    </span>
                  </td>
                  <td className="text-center">
                    <span className="font-semibold text-green-500 flex items-center justify-center gap-1">
                      <ArrowUp className="w-4 h-4" />
                      {formatLargeNumber(gov.t4_kills || 0)}
                    </span>
                  </td>
                  <td className="text-center">
                    <span className="font-semibold">
                      {formatLargeNumber(gov.deads || 0)}
                    </span>
                  </td>
                  <td className="text-center min-w-[200px]">
                    <ProgressBar value={gov.killpoints || 0} goal={KILLPOINTS_GOAL} color="red" />
                  </td>
                  <td className="text-center font-bold text-lg">
                    <div className="flex items-center justify-center gap-1">
                      <Trophy className="w-5 h-5 text-yellow-500" />
                      {formatNumber(gov.kvk_points || 0)}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>

        {/* Pagination */}
        {pagination && pagination.pages > 1 && (
          <div className="flex justify-center items-center gap-2 p-4 bg-base-200">
            <button
              className="btn btn-sm"
              disabled={page === 1}
              onClick={() => setPage(page - 1)}
            >
              Previous
            </button>
            <div className="flex gap-1">
              {Array.from({ length: Math.min(pagination.pages, 5) }, (_, i) => {
                let pageNum;
                if (pagination.pages <= 5) {
                  pageNum = i + 1;
                } else if (page <= 3) {
                  pageNum = i + 1;
                } else if (page >= pagination.pages - 2) {
                  pageNum = pagination.pages - 4 + i;
                } else {
                  pageNum = page - 2 + i;
                }

                return (
                  <button
                    key={i}
                    className={`btn btn-sm ${page === pageNum ? 'btn-primary' : 'btn-ghost'}`}
                    onClick={() => setPage(pageNum)}
                  >
                    {pageNum}
                  </button>
                );
              })}
            </div>
            <button
              className="btn btn-sm"
              disabled={page === pagination.pages}
              onClick={() => setPage(page + 1)}
            >
              Next
            </button>
            <div className="text-sm text-base-content/60 ml-4">
              Page {page} of {pagination.pages} ({pagination.total.toLocaleString()} total)
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
