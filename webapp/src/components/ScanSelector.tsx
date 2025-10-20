import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { CalendarDays } from 'lucide-react';

interface ScanSelectorProps {
  selectedScanId: string | null;
  onScanChange: (scanId: string | null) => void;
}

export default function ScanSelector({ selectedScanId, onScanChange }: ScanSelectorProps) {
  const { data: scans, isLoading } = useQuery({
    queryKey: ['scans-list'],
    queryFn: () => apiService.getScansList(50),
  });

  if (isLoading) {
    return (
      <div className="flex items-center gap-2">
        <span className="loading loading-spinner loading-sm"></span>
        <span className="text-sm">Loading scans...</span>
      </div>
    );
  }

  const formatScanDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="form-control">
      <label className="label">
        <span className="label-text flex items-center gap-2">
          <CalendarDays className="w-4 h-4" />
          Compare Against (War Base Scan)
        </span>
      </label>
      <select
        className="select select-bordered select-sm w-full max-w-xs"
        value={selectedScanId || 'auto'}
        onChange={(e) => onScanChange(e.target.value === 'auto' ? null : e.target.value)}
      >
        <option value="auto">Previous Scan (Auto)</option>
        <option value="none">None (Show Total Stats)</option>
        {scans && scans.length > 0 && (
          <>
            <option disabled>──────────</option>
            {scans.map((scan: any) => (
              <option key={scan.scan_id} value={scan.scan_id}>
                {formatScanDate(scan.scan_date)} - {scan.scan_name}
              </option>
            ))}
          </>
        )}
      </select>
      <label className="label">
        <span className="label-text-alt">
          {selectedScanId === null || selectedScanId === 'auto'
            ? 'Showing gains since previous scan'
            : selectedScanId === 'none'
            ? 'Showing total accumulated stats'
            : 'Showing gains since selected scan'}
        </span>
      </label>
    </div>
  );
}
