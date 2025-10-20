import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import { Shield, Users, TrendingUp, Search, Download, FileDown } from 'lucide-react';
import { formatLargeNumber } from '../utils/format';
import { downloadCSV, downloadJSON, prepareAlliancesForExport } from '../utils/export';

export default function Alliances() {
  const [searchTerm, setSearchTerm] = useState('');

  const { data: alliances, isLoading, error } = useQuery({
    queryKey: ['alliances'],
    queryFn: apiService.getAlliances,
    refetchInterval: 30000,
  });

  const handleExportCSV = () => {
    if (!alliances || alliances.length === 0) return;
    const exportData = prepareAlliancesForExport(alliances);
    const timestamp = new Date().toISOString().split('T')[0];
    downloadCSV(exportData, `alliances-${timestamp}`);
  };

  const handleExportJSON = () => {
    if (!alliances || alliances.length === 0) return;
    const timestamp = new Date().toISOString().split('T')[0];
    downloadJSON(alliances, `alliances-${timestamp}`);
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
        <span>Error loading alliances data</span>
      </div>
    );
  }

  const filteredAlliances = alliances?.filter((alliance) =>
    alliance.alliance.toLowerCase().includes(searchTerm.toLowerCase())
  ) || [];

  const totalMembers = alliances?.reduce((sum, a) => sum + a.members, 0) || 0;
  const totalPower = alliances?.reduce((sum, a) => sum + a.total_power, 0) || 0;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Alliances</h1>
          <p className="text-base-content/60 mt-1">
            Alliance rankings and statistics from the latest scan
          </p>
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

      {/* Summary Stats */}
      <div className="stats stats-vertical lg:stats-horizontal shadow w-full">
        <div className="stat">
          <div className="stat-figure text-primary">
            <Shield className="w-8 h-8" />
          </div>
          <div className="stat-title">Total Alliances</div>
          <div className="stat-value text-primary">{alliances?.length || 0}</div>
        </div>

        <div className="stat">
          <div className="stat-figure text-secondary">
            <Users className="w-8 h-8" />
          </div>
          <div className="stat-title">Total Members</div>
          <div className="stat-value text-secondary">{totalMembers.toLocaleString()}</div>
        </div>

        <div className="stat">
          <div className="stat-figure text-accent">
            <TrendingUp className="w-8 h-8" />
          </div>
          <div className="stat-title">Combined Power</div>
          <div className="stat-value text-accent number-display">
            {formatLargeNumber(totalPower)}
          </div>
        </div>
      </div>

      {/* Search */}
      <div className="form-control">
        <div className="input-group">
          <span className="bg-base-100">
            <Search className="w-5 h-5" />
          </span>
          <input
            type="text"
            placeholder="Search alliances..."
            className="input input-bordered flex-1"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </div>

      {/* Alliances Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {filteredAlliances.map((alliance, index) => (
          <div key={alliance.alliance} className="card bg-base-100 shadow-xl hover:shadow-2xl transition-shadow">
            <div className="card-body">
              <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                  <div className="badge badge-primary badge-lg">#{index + 1}</div>
                  <h2 className="card-title text-2xl">{alliance.alliance}</h2>
                </div>
                <Shield className="w-8 h-8 text-primary" />
              </div>

              <div className="grid grid-cols-2 gap-4 mt-4">
                <div>
                  <div className="text-sm text-base-content/60">Members</div>
                  <div className="text-xl font-bold flex items-center gap-2">
                    <Users className="w-4 h-4" />
                    {alliance.members}
                  </div>
                </div>

                <div>
                  <div className="text-sm text-base-content/60">Avg Power</div>
                  <div className="text-xl font-bold number-display">
                    {formatLargeNumber(alliance.avg_power)}
                  </div>
                </div>

                <div>
                  <div className="text-sm text-base-content/60">Total Power</div>
                  <div className="text-xl font-bold text-primary number-display">
                    {formatLargeNumber(alliance.total_power)}
                  </div>
                </div>

                <div>
                  <div className="text-sm text-base-content/60">Avg Kill Points</div>
                  <div className="text-xl font-bold number-display">
                    {formatLargeNumber(alliance.avg_killpoints)}
                  </div>
                </div>

                <div className="col-span-2">
                  <div className="text-sm text-base-content/60">Total T4/T5 Kills</div>
                  <div className="text-2xl font-bold text-secondary number-display">
                    {formatLargeNumber(alliance.total_t4t5_kills)}
                  </div>
                </div>
              </div>

              {/* Power per member indicator */}
              <div className="mt-4">
                <div className="text-xs text-base-content/60 mb-1">Power per Member</div>
                <progress
                  className="progress progress-primary"
                  value={alliance.avg_power}
                  max={Math.max(...(alliances?.map(a => a.avg_power) || [1]))}
                ></progress>
              </div>
            </div>
          </div>
        ))}
      </div>

      {filteredAlliances.length === 0 && (
        <div className="alert">
          <span>No alliances found matching your search.</span>
        </div>
      )}
    </div>
  );
}
