import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { apiService } from '../services/api';
import {
  Search,
  ChevronUp,
  ChevronDown,
  ChevronsUpDown,
  ExternalLink,
} from 'lucide-react';
import { formatLargeNumber } from '../utils/format';

type SortField = 'power' | 'killpoints' | 't4t5_kills' | 'name';
type SortOrder = 'asc' | 'desc';

export default function Governors() {
  const [page, setPage] = useState(1);
  const [limit] = useState(50);
  const [sortBy, setSortBy] = useState<SortField>('power');
  const [order, setOrder] = useState<SortOrder>('desc');
  const [search, setSearch] = useState('');
  const [searchInput, setSearchInput] = useState('');
  const [allianceFilter, setAllianceFilter] = useState('');

  const { data, isLoading, error } = useQuery({
    queryKey: ['governors', page, limit, sortBy, order, search, allianceFilter],
    queryFn: () =>
      apiService.getGovernors({
        page,
        limit,
        sort_by: sortBy,
        order,
        search: search || undefined,
        alliance: allianceFilter || undefined,
      }),
    refetchInterval: 30000,
  });

  const { data: alliances } = useQuery({
    queryKey: ['alliances'],
    queryFn: apiService.getAlliances,
  });

  const handleSort = (field: SortField) => {
    if (sortBy === field) {
      setOrder(order === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(field);
      setOrder('desc');
    }
    setPage(1);
  };

  const handleSearch = () => {
    setSearch(searchInput);
    setPage(1);
  };

  const handleSearchKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  const SortIcon = ({ field }: { field: SortField }) => {
    if (sortBy !== field) return <ChevronsUpDown className="w-4 h-4 opacity-50" />;
    return order === 'asc' ? (
      <ChevronUp className="w-4 h-4" />
    ) : (
      <ChevronDown className="w-4 h-4" />
    );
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
        <span>Error loading governors data</span>
      </div>
    );
  }

  const governors = data?.data || [];
  const pagination = data?.pagination;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold">Governors</h1>
        <p className="text-base-content/60 mt-1">
          Browse and search all governors from the latest scan
        </p>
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

          {/* Active Filters */}
          {(search || allianceFilter) && (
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
            </div>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="card bg-base-100 shadow-xl">
        <div className="card-body p-0">
          <div className="overflow-x-auto">
            <table className="table table-zebra">
              <thead>
                <tr>
                  <th>Rank</th>
                  <th>Name</th>
                  <th>Alliance</th>
                  <th>
                    <button
                      className="flex items-center gap-1 hover:text-primary"
                      onClick={() => handleSort('power')}
                    >
                      Power
                      <SortIcon field="power" />
                    </button>
                  </th>
                  <th>
                    <button
                      className="flex items-center gap-1 hover:text-primary"
                      onClick={() => handleSort('killpoints')}
                    >
                      Kill Points
                      <SortIcon field="killpoints" />
                    </button>
                  </th>
                  <th>
                    <button
                      className="flex items-center gap-1 hover:text-primary"
                      onClick={() => handleSort('t4t5_kills')}
                    >
                      T4/T5 Kills
                      <SortIcon field="t4t5_kills" />
                    </button>
                  </th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {governors.map((governor, index) => (
                  <tr key={governor.governor_id} className="hover">
                    <td>
                      <div className="badge badge-ghost">
                        {(page - 1) * limit + index + 1}
                      </div>
                    </td>
                    <td>
                      <div className="font-semibold">{governor.name}</div>
                      <div className="text-sm opacity-50">ID: {governor.governor_id}</div>
                    </td>
                    <td>
                      <span className="badge badge-outline">{governor.alliance || 'None'}</span>
                    </td>
                    <td className="number-display font-medium">
                      {formatLargeNumber(governor.power)}
                    </td>
                    <td className="number-display font-medium">
                      {formatLargeNumber(governor.killpoints)}
                    </td>
                    <td className="number-display font-medium">
                      {formatLargeNumber(governor.t4t5_kills || 0)}
                    </td>
                    <td>
                      <Link
                        to={`/governors/${governor.governor_id}`}
                        className="btn btn-ghost btn-sm"
                      >
                        <ExternalLink className="w-4 h-4" />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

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
