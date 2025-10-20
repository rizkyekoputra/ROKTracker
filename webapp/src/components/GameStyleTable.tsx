import { Link } from 'react-router-dom';
import { TrendingUp, Skull, Swords, Zap, Trophy, ArrowUpDown, ArrowUp, ArrowDown } from 'lucide-react';
import { formatNumber } from '../utils/format';
import { WarMetadata } from '../services/api';

interface Governor {
  governor_id: string;
  name: string;
  power: number;
  killpoints: number;
  alliance?: string;
  t4_kills?: number;
  t5_kills?: number;
  t4t5_kills?: number;
  deads?: number;
  helps?: number;
  rss_gathered?: number;
  rss_assistance?: number;
  kvk_points?: number;  // KvK Points
  death_goal?: number;  // Individual death goal
  killpoints_goal?: number;  // Individual killpoints goal
}

type SortField = 'power' | 'killpoints' | 't4t5_kills' | 'kvk_points' | 'name';
type SortOrder = 'asc' | 'desc';

interface GameStyleTableProps {
  governors: Governor[];
  startRank: number;
  sortBy: SortField;
  order: SortOrder;
  onSort: (field: SortField) => void;
  warMetadata?: WarMetadata;
}

export default function GameStyleTable({ governors, startRank, sortBy, order, onSort, warMetadata }: GameStyleTableProps) {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: '2-digit', day: '2-digit', year: '2-digit' });
  };
  const formatCompact = (num: number): string => {
    if (num >= 1000000) {
      return `${(num / 1000000).toFixed(2)}M`;
    } else if (num >= 1000) {
      return `${(num / 1000).toFixed(2)}K`;
    }
    return num.toLocaleString();
  };

  const getProgressColor = (percentage: number): string => {
    if (percentage >= 75) return 'bg-error';
    if (percentage >= 50) return 'bg-warning';
    if (percentage >= 25) return 'bg-info';
    return 'bg-success';
  };

  const getRankBadgeColor = (rank: number): string => {
    if (rank === 1) return 'bg-yellow-500 text-yellow-900';
    if (rank === 2) return 'bg-gray-300 text-gray-800';
    if (rank === 3) return 'bg-orange-600 text-orange-100';
    return 'bg-base-300 text-base-content';
  };

  const getSortIcon = (field: SortField) => {
    if (sortBy !== field) {
      return <ArrowUpDown className="w-4 h-4 opacity-50" />;
    }
    return order === 'asc' ?
      <ArrowUp className="w-4 h-4 text-primary" /> :
      <ArrowDown className="w-4 h-4 text-primary" />;
  };

  const SortableHeader = ({ field, children, className = '' }: { field: SortField; children: React.ReactNode; className?: string }) => (
    <th className={`bg-base-300/50 cursor-pointer hover:bg-base-300 transition-colors ${className}`} onClick={() => onSort(field)}>
      <div className={`flex items-center gap-2 ${className.includes('text-right') ? 'justify-end' : ''}`}>
        {children}
        {getSortIcon(field)}
      </div>
    </th>
  );

  return (
    <div className="overflow-x-auto">
      <table className="table table-sm w-full">
        <thead>
          <tr className="border-b border-base-300">
            <th className="bg-base-300/50">
              <div className="flex items-center gap-2">
                <TrendingUp className="w-4 h-4" />
                Rank
              </div>
            </th>
            <SortableHeader field="name">
              Governor
            </SortableHeader>
            <SortableHeader field="power" className="text-right">
              <Zap className="w-4 h-4" />
              Power
            </SortableHeader>
            <SortableHeader field="t4t5_kills" className="text-right">
              <Swords className="w-4 h-4 text-success" />
              T5 Kills Gained
            </SortableHeader>
            <SortableHeader field="t4t5_kills" className="text-right">
              <Swords className="w-4 h-4 text-warning" />
              T4 Kills Gained
            </SortableHeader>
            <th className="bg-base-300/50">
              <div className="flex items-center gap-2">
                <Skull className="w-4 h-4 text-info" />
                Deaths Gained
              </div>
            </th>
            <SortableHeader field="killpoints">
              <Swords className="w-4 h-4 text-error" />
              Kill Points Gained
            </SortableHeader>
            <SortableHeader field="kvk_points" className="text-right">
              <div className="flex flex-col items-end gap-1">
                <div className="flex items-center gap-2">
                  <Trophy className="w-4 h-4 text-warning" />
                  <span>KvK Points</span>
                </div>
                {warMetadata && (
                  <div className="text-xs font-normal text-base-content/70">
                    {warMetadata.war_title && (
                      <div className="font-semibold text-primary">{warMetadata.war_title}</div>
                    )}
                    <div>
                      {formatDate(warMetadata.scan_2.scan_date)} - {formatDate(warMetadata.scan_1.scan_date)}
                    </div>
                  </div>
                )}
              </div>
            </SortableHeader>
            <th className="bg-base-300/50">Stats</th>
          </tr>
        </thead>
        <tbody>
          {governors.map((gov, index) => {
            const rank = startRank + index;
            const deathsGoal = gov.death_goal || 600000; // Fallback to default
            const killpointsGoal = gov.killpoints_goal || 50000000; // Fallback to default
            const deathsPercentage = ((gov.deads || 0) / deathsGoal) * 100;
            const killpointsPercentage = ((gov.killpoints || 0) / killpointsGoal) * 100;

            return (
              <tr
                key={gov.governor_id}
                className="border-b border-base-200/50 hover:bg-base-200/30 transition-colors"
              >
                {/* Rank */}
                <td>
                  <div className={`badge ${getRankBadgeColor(rank)} badge-lg font-bold`}>
                    {rank}
                  </div>
                </td>

                {/* Governor Name & Alliance */}
                <td>
                  <Link
                    to={`/governors/${gov.governor_id}`}
                    className="flex flex-col gap-1 hover:text-primary transition-colors"
                  >
                    <div className="font-bold text-sm">{gov.name}</div>
                    <div className="text-xs opacity-60">{gov.governor_id}</div>
                    {gov.alliance && (
                      <div className="badge badge-outline badge-xs">{gov.alliance}</div>
                    )}
                  </Link>
                </td>

                {/* Power */}
                <td className="text-right">
                  <div className="font-bold text-primary">
                    {formatNumber(gov.power)}
                  </div>
                </td>

                {/* T5 Kills */}
                <td className="text-right">
                  <div className="flex items-center justify-end gap-1">
                    <TrendingUp className="w-3 h-3 text-success" />
                    <span className="text-success font-semibold">
                      {formatCompact(gov.t5_kills || 0)}
                    </span>
                  </div>
                </td>

                {/* T4 Kills */}
                <td className="text-right">
                  <div className="flex items-center justify-end gap-1">
                    <TrendingUp className="w-3 h-3 text-success" />
                    <span className="text-success font-semibold">
                      {formatCompact(gov.t4_kills || 0)}
                    </span>
                  </div>
                </td>

                {/* Deaths Progress */}
                <td>
                  <div className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span>{formatNumber(gov.deads || 0)}</span>
                      <span className="opacity-60">/ {formatCompact(deathsGoal)}</span>
                    </div>
                    <div className="w-full bg-base-300 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full transition-all ${getProgressColor(deathsPercentage)}`}
                        style={{ width: `${Math.min(deathsPercentage, 100)}%` }}
                      ></div>
                    </div>
                    <div className="text-xs text-center font-semibold">
                      {deathsPercentage.toFixed(2)}%
                    </div>
                  </div>
                </td>

                {/* Kill Points Progress */}
                <td>
                  <div className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span>{formatNumber(gov.killpoints || 0)}</span>
                      <span className="opacity-60">/ {formatCompact(killpointsGoal)}</span>
                    </div>
                    <div className="w-full bg-base-300 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full transition-all bg-error`}
                        style={{ width: `${Math.min(killpointsPercentage, 100)}%` }}
                      ></div>
                    </div>
                    <div className="text-xs text-center font-semibold text-error">
                      {killpointsPercentage.toFixed(2)}%
                    </div>
                  </div>
                </td>

                {/* KvK Points */}
                <td className="text-right">
                  <div className="font-bold text-lg text-warning flex items-center justify-end gap-1">
                    <Trophy className="w-5 h-5" />
                    {formatNumber(gov.kvk_points || 0)}
                  </div>
                </td>

                {/* Compact Stats */}
                <td>
                  <div className="flex flex-wrap gap-1">
                    {gov.t4_kills !== undefined && gov.t4_kills > 0 && (
                      <div className="badge badge-warning badge-xs gap-1" title="T4 Kills">
                        <Swords className="w-3 h-3" />
                        {formatCompact(gov.t4_kills)}
                      </div>
                    )}
                    {gov.t5_kills !== undefined && gov.t5_kills > 0 && (
                      <div className="badge badge-success badge-xs gap-1" title="T5 Kills">
                        <Swords className="w-3 h-3" />
                        {formatCompact(gov.t5_kills)}
                      </div>
                    )}
                    {gov.power && (
                      <div className="badge badge-primary badge-xs gap-1" title="Power">
                        <Zap className="w-3 h-3" />
                        {formatCompact(gov.power)}
                      </div>
                    )}
                    {gov.deads !== undefined && gov.deads > 0 && (
                      <div className="badge badge-error badge-xs gap-1" title="Deaths">
                        <Skull className="w-3 h-3" />
                        {formatCompact(gov.deads)}
                      </div>
                    )}
                  </div>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
