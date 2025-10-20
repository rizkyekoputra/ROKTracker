import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { CalendarDays, ArrowRight } from 'lucide-react';

interface DualScanSelectorProps {
  baseScanId: string | null;
  comparisonScanId: string | null;
  onBaseScanChange: (scanId: string | null) => void;
  onComparisonScanChange: (scanId: string | null) => void;
}

export default function DualScanSelector({
  baseScanId,
  comparisonScanId,
  onBaseScanChange,
  onComparisonScanChange,
}: DualScanSelectorProps) {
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
        <span className="label-text flex items-center gap-2 font-semibold">
          <CalendarDays className="w-4 h-4" />
          War Period Comparison
        </span>
      </label>

      <div className="grid grid-cols-1 md:grid-cols-[1fr,auto,1fr] gap-2 items-center">
        {/* Base Scan (Older) */}
        <div className="form-control">
          <label className="label">
            <span className="label-text-alt">Base Scan (Older)</span>
          </label>
          <select
            className="select select-bordered select-sm w-full"
            value={baseScanId || 'auto'}
            onChange={(e) => onBaseScanChange(e.target.value)}
          >
            <option value="auto">Auto (2nd Latest)</option>
            <option value="none">None (Show Total)</option>
            {scans && scans.length > 0 && (
              <>
                <option disabled>──────────</option>
                {scans.map((scan: any) => (
                  <option key={scan.scan_id} value={scan.scan_id}>
                    {formatScanDate(scan.scan_date)} - {scan.scan_name}
                    {scan.war_title ? ` [${scan.war_title}]` : ''}
                  </option>
                ))}
              </>
            )}
          </select>
        </div>

        {/* Arrow Indicator */}
        <div className="hidden md:flex items-center justify-center pt-6">
          <ArrowRight className="w-6 h-6 text-primary" />
        </div>

        {/* Comparison Scan (Newer) */}
        <div className="form-control">
          <label className="label">
            <span className="label-text-alt">Current Scan (Newer)</span>
          </label>
          <select
            className="select select-bordered select-sm w-full"
            value={comparisonScanId || 'latest'}
            onChange={(e) => onComparisonScanChange(e.target.value)}
          >
            <option value="latest">Latest Scan</option>
            {scans && scans.length > 0 && (
              <>
                <option disabled>──────────</option>
                {scans.map((scan: any) => (
                  <option key={scan.scan_id} value={scan.scan_id}>
                    {formatScanDate(scan.scan_date)} - {scan.scan_name}
                    {scan.war_title ? ` [${scan.war_title}]` : ''}
                  </option>
                ))}
              </>
            )}
          </select>
        </div>
      </div>

      <label className="label">
        <span className="label-text-alt text-base-content/70">
          {baseScanId === 'none'
            ? 'Showing total accumulated stats from the current scan'
            : 'Showing gains between the selected scans (newer - older)'}
        </span>
      </label>
    </div>
  );
}
