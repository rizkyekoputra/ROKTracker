import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { apiService } from '../services/api';
import {
  Search,
  Download,
  FileDown,
  Filter,
  X,
} from 'lucide-react';
import { downloadCSV, downloadJSON, prepareGovernorsForExport } from '../utils/export';
import GameStyleTable from '../components/GameStyleTable';
import KvKFormulaInfo from '../components/KvKFormulaInfo';
import DualScanSelector from '../components/DualScanSelector';
import WarTitleEditor from '../components/WarTitleEditor';
import WarFilter from '../components/WarFilter';

type SortField = 'power' | 'killpoints' | 't4t5_kills' | 'kvk_points' | 'name';
type SortOrder = 'asc' | 'desc';

export default function Governors() {
  const [page, setPage] = useState(1);
  const [limit] = useState(50);
  const [sortBy, setSortBy] = useState<SortField>('kvk_points');
  const [order, setOrder] = useState<SortOrder>('desc');
  const [search, setSearch] = useState('');
  const [searchInput, setSearchInput] = useState('');
  const [allianceFilter, setAllianceFilter] = useState('');
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  const [baseScanId, setBaseScanId] = useState<string | null>('auto'); // Older scan
  const [currentScanId, setCurrentScanId] = useState<string | null>('latest'); // Newer scan
  const [selectedWar, setSelectedWar] = useState<string | null>(null);

  // Range filters
  const [powerMin, setPowerMin] = useState<string>('');
  const [powerMax, setPowerMax] = useState<string>('');
  const [killpointsMin, setKillpointsMin] = useState<string>('');
  const [killpointsMax, setKillpointsMax] = useState<string>('');
  const [t4t5KillsMin, setT4t5KillsMin] = useState<string>('');
  const [t4t5KillsMax, setT4t5KillsMax] = useState<string>('');

  const { data, isLoading, error} = useQuery({
    queryKey: ['governors', page, limit, sortBy, order, search, allianceFilter, powerMin, powerMax, killpointsMin, killpointsMax, t4t5KillsMin, t4t5KillsMax, baseScanId, currentScanId, selectedWar],
    queryFn: () =>
      apiService.getGovernors({
        page,
        limit,
        sort_by: sortBy,
        order,
        search: search || undefined,
        alliance: allianceFilter || undefined,
        power_min: powerMin ? parseInt(powerMin) : undefined,
        power_max: powerMax ? parseInt(powerMax) : undefined,
        killpoints_min: killpointsMin ? parseInt(killpointsMin) : undefined,
        killpoints_max: killpointsMax ? parseInt(killpointsMax) : undefined,
        t4t5_kills_min: t4t5KillsMin ? parseInt(t4t5KillsMin) : undefined,
        t4t5_kills_max: t4t5KillsMax ? parseInt(t4t5KillsMax) : undefined,
        base_scan_id: baseScanId || undefined,
        current_scan_id: currentScanId || undefined,
        war_title: selectedWar || undefined,
      }),
    refetchInterval: 30000,
  });

  const { data: alliances } = useQuery({
    queryKey: ['alliances'],
    queryFn: apiService.getAlliances,
  });

  const handleSearch = () => {
    setSearch(searchInput);
    setPage(1);
  };

  const handleSearchKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  const handleExportCSV = () => {
    if (!governors || governors.length === 0) return;
    const exportData = prepareGovernorsForExport(governors);
    const timestamp = new Date().toISOString().split('T')[0];
    downloadCSV(exportData, `governors-${timestamp}`);
  };

  const handleExportJSON = () => {
    if (!governors || governors.length === 0) return;
    const timestamp = new Date().toISOString().split('T')[0];
    downloadJSON(governors, `governors-${timestamp}`);
  };

  const handleClearFilters = () => {
    setSearch('');
    setSearchInput('');
    setAllianceFilter('');
    setPowerMin('');
    setPowerMax('');
    setKillpointsMin('');
    setKillpointsMax('');
    setT4t5KillsMin('');
    setT4t5KillsMax('');
    setPage(1);
  };

  const handleSort = (field: SortField) => {
    if (sortBy === field) {
      // Toggle order if clicking the same field
      setOrder(order === 'asc' ? 'desc' : 'asc');
    } else {
      // Set new field with default desc order
      setSortBy(field);
      setOrder('desc');
    }
    setPage(1);
  };

  const hasActiveFilters = search || allianceFilter || powerMin || powerMax || killpointsMin || killpointsMax || t4t5KillsMin || t4t5KillsMax;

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
        <span>Error loading governors data</span>
      </div>
    );
  }

  const governors = data?.data || [];
  const pagination = data?.pagination;
  const warMetadata = data?.war_metadata;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">KvK Stats</h1>
          <p className="text-base-content/60 mt-1">
            Browse and search all governors from the latest scan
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

      {/* Filters */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body">
          <div className="flex flex-col lg:flex-row gap-4">
            {/* Search */}
            <div className="form-control flex-1">
              <div className="input-group">
                <input
                  type="text"
                  placeholder="Search by name or ID..."
                  className="input input-bordered flex-1"
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                  onKeyPress={handleSearchKeyPress}
                />
                <button className="btn btn-square btn-primary" onClick={handleSearch}>
                  <Search className="w-5 h-5" />
                </button>
              </div>
            </div>

            {/* Alliance Filter */}
            <div className="form-control w-full lg:w-64">
              <select
                className="select select-bordered"
                value={allianceFilter}
                onChange={(e) => {
                  setAllianceFilter(e.target.value);
                  setPage(1);
                }}
              >
                <option value="">All Alliances</option>
                {alliances?.map((alliance) => (
                  <option key={alliance.alliance} value={alliance.alliance}>
                    {alliance.alliance} ({alliance.members})
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Dual Scan Selector - Second Row */}
          <div className="mt-4">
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

          {/* War Filter - Third Row */}
          <div className="mt-4">
            <WarFilter
              selectedWar={selectedWar}
              onWarChange={(war) => {
                setSelectedWar(war);
                setPage(1);
              }}
            />
          </div>

          {/* War Title Editor - Fourth Row */}
          {warMetadata && baseScanId && baseScanId !== 'none' && (
            <div className="mt-4 p-4 bg-base-200 rounded-lg">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-sm mb-1">War Title</h3>
                  <p className="text-xs text-base-content/60">
                    Set a name for this war period to track it separately
                  </p>
                </div>
                <WarTitleEditor
                  scanId={warMetadata.scan_1.scan_id}
                  currentWarTitle={warMetadata.war_title}
                  onUpdate={() => {
                    // Refresh data after update
                    window.location.reload();
                  }}
                />
              </div>
            </div>
          )}

          <div className="flex gap-4 mt-4">
            {/* Advanced Filters Toggle */}
            <button
              className="btn btn-outline gap-2"
              onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
            >
              <Filter className="w-5 h-5" />
              Advanced
            </button>

            {/* Clear Filters */}
            {hasActiveFilters && (
              <button
                className="btn btn-ghost gap-2"
                onClick={handleClearFilters}
              >
                <X className="w-5 h-5" />
                Clear All
              </button>
            )}
          </div>

          {/* Advanced Filters Panel */}
          {showAdvancedFilters && (
            <div className="mt-4 p-4 bg-base-200 rounded-lg space-y-4">
              <h3 className="font-semibold mb-2">Range Filters</h3>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Power Range */}
                <div className="form-control">
                  <label className="label">
                    <span className="label-text font-medium">Power</span>
                  </label>
                  <div className="flex gap-2">
                    <input
                      type="number"
                      placeholder="Min"
                      className="input input-bordered input-sm flex-1"
                      value={powerMin}
                      onChange={(e) => {
                        setPowerMin(e.target.value);
                        setPage(1);
                      }}
                    />
                    <span className="self-center">-</span>
                    <input
                      type="number"
                      placeholder="Max"
                      className="input input-bordered input-sm flex-1"
                      value={powerMax}
                      onChange={(e) => {
                        setPowerMax(e.target.value);
                        setPage(1);
                      }}
                    />
                  </div>
                </div>

                {/* Killpoints Range */}
                <div className="form-control">
                  <label className="label">
                    <span className="label-text font-medium">Killpoints</span>
                  </label>
                  <div className="flex gap-2">
                    <input
                      type="number"
                      placeholder="Min"
                      className="input input-bordered input-sm flex-1"
                      value={killpointsMin}
                      onChange={(e) => {
                        setKillpointsMin(e.target.value);
                        setPage(1);
                      }}
                    />
                    <span className="self-center">-</span>
                    <input
                      type="number"
                      placeholder="Max"
                      className="input input-bordered input-sm flex-1"
                      value={killpointsMax}
                      onChange={(e) => {
                        setKillpointsMax(e.target.value);
                        setPage(1);
                      }}
                    />
                  </div>
                </div>

                {/* T4/T5 Kills Range */}
                <div className="form-control">
                  <label className="label">
                    <span className="label-text font-medium">T4/T5 Kills</span>
                  </label>
                  <div className="flex gap-2">
                    <input
                      type="number"
                      placeholder="Min"
                      className="input input-bordered input-sm flex-1"
                      value={t4t5KillsMin}
                      onChange={(e) => {
                        setT4t5KillsMin(e.target.value);
                        setPage(1);
                      }}
                    />
                    <span className="self-center">-</span>
                    <input
                      type="number"
                      placeholder="Max"
                      className="input input-bordered input-sm flex-1"
                      value={t4t5KillsMax}
                      onChange={(e) => {
                        setT4t5KillsMax(e.target.value);
                        setPage(1);
                      }}
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Active Filters */}
          {hasActiveFilters && (
            <div className="flex flex-wrap gap-2 mt-2">
              {search && (
                <div className="badge badge-primary gap-2">
                  Search: {search}
                  <button
                    onClick={() => {
                      setSearch('');
                      setSearchInput('');
                    }}
                    className="btn btn-xs btn-circle btn-ghost"
                  >
                    ✕
                  </button>
                </div>
              )}
              {allianceFilter && (
                <div className="badge badge-secondary gap-2">
                  Alliance: {allianceFilter}
                  <button
                    onClick={() => setAllianceFilter('')}
                    className="btn btn-xs btn-circle btn-ghost"
                  >
                    ✕
                  </button>
                </div>
              )}
              {(powerMin || powerMax) && (
                <div className="badge badge-accent gap-2">
                  Power: {powerMin || '0'} - {powerMax || '∞'}
                  <button
                    onClick={() => {
                      setPowerMin('');
                      setPowerMax('');
                    }}
                    className="btn btn-xs btn-circle btn-ghost"
                  >
                    ✕
                  </button>
                </div>
              )}
              {(killpointsMin || killpointsMax) && (
                <div className="badge badge-accent gap-2">
                  Killpoints: {killpointsMin || '0'} - {killpointsMax || '∞'}
                  <button
                    onClick={() => {
                      setKillpointsMin('');
                      setKillpointsMax('');
                    }}
                    className="btn btn-xs btn-circle btn-ghost"
                  >
                    ✕
                  </button>
                </div>
              )}
              {(t4t5KillsMin || t4t5KillsMax) && (
                <div className="badge badge-accent gap-2">
                  T4/T5: {t4t5KillsMin || '0'} - {t4t5KillsMax || '∞'}
                  <button
                    onClick={() => {
                      setT4t5KillsMin('');
                      setT4t5KillsMax('');
                    }}
                    className="btn btn-xs btn-circle btn-ghost"
                  >
                    ✕
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {/* KvK Points Formula Info */}
      <KvKFormulaInfo />

      {/* Game-Style Table */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body p-0">
          <GameStyleTable
            governors={governors}
            startRank={(page - 1) * limit + 1}
            sortBy={sortBy}
            order={order}
            onSort={handleSort}
            warMetadata={warMetadata}
          />

          {/* Pagination */}
          {pagination && pagination.pages > 1 && (
            <div className="flex justify-center items-center gap-2 p-4">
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
    </div>
  );
}
