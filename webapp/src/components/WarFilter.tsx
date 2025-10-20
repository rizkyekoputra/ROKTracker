import { useQuery } from '@tanstack/react-query';
import { Trophy, Calendar } from 'lucide-react';
import { apiService, War } from '../services/api';

interface WarFilterProps {
  selectedWar: string | null;
  onWarChange: (warTitle: string | null) => void;
}

export default function WarFilter({ selectedWar, onWarChange }: WarFilterProps) {
  const { data: wars, isLoading } = useQuery({
    queryKey: ['wars'],
    queryFn: apiService.getWarsList,
    refetchInterval: 30000, // Refresh every 30 seconds
  });

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: '2-digit'
    });
  };

  if (isLoading) {
    return (
      <div className="flex items-center gap-2">
        <Trophy className="w-5 h-5 text-primary" />
        <span className="loading loading-spinner loading-sm"></span>
      </div>
    );
  }

  const hasWars = wars && wars.length > 0;

  return (
    <div className="form-control w-full">
      <label className="label">
        <span className="label-text font-semibold flex items-center gap-2">
          <Trophy className="w-4 h-4 text-primary" />
          War Filter
        </span>
      </label>
      <select
        className="select select-bordered w-full"
        value={selectedWar || ''}
        onChange={(e) => onWarChange(e.target.value || null)}
        disabled={!hasWars}
      >
        <option value="">All Wars (Latest Comparison)</option>
        {hasWars && wars.map((war: War) => (
          <option key={war.war_title} value={war.war_title}>
            {war.war_title} ({formatDate(war.start_date)} - {formatDate(war.end_date)})
          </option>
        ))}
      </select>
      {!hasWars && (
        <label className="label">
          <span className="label-text-alt text-base-content/60">
            No wars configured yet. Set war titles to enable filtering.
          </span>
        </label>
      )}
      {selectedWar && (
        <label className="label">
          <span className="label-text-alt text-primary flex items-center gap-1">
            <Calendar className="w-3 h-3" />
            Viewing: {selectedWar}
          </span>
        </label>
      )}
    </div>
  );
}
