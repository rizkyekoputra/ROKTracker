// Utility functions for formatting data

export const formatNumber = (num: number | undefined | null): string => {
  if (num === undefined || num === null) return 'N/A';
  return num.toLocaleString();
};

export const formatLargeNumber = (num: number | undefined | null): string => {
  if (num === undefined || num === null) return 'N/A';

  if (num >= 1000000000) {
    return `${(num / 1000000000).toFixed(2)}B`;
  } else if (num >= 1000000) {
    return `${(num / 1000000).toFixed(2)}M`;
  } else if (num >= 1000) {
    return `${(num / 1000).toFixed(2)}K`;
  }
  return num.toString();
};

export const formatDate = (dateString: string | undefined): string => {
  if (!dateString) return 'N/A';

  try {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return dateString;
  }
};

export const formatRelativeTime = (dateString: string | undefined): string => {
  if (!dateString) return 'N/A';

  try {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHour = Math.floor(diffMin / 60);
    const diffDay = Math.floor(diffHour / 24);

    if (diffDay > 0) return `${diffDay}d ago`;
    if (diffHour > 0) return `${diffHour}h ago`;
    if (diffMin > 0) return `${diffMin}m ago`;
    return 'Just now';
  } catch {
    return dateString;
  }
};

export const formatPercentage = (value: number | undefined | null): string => {
  if (value === undefined || value === null) return 'N/A';
  return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`;
};

export const getChangeColor = (change: number | undefined | null): string => {
  if (change === undefined || change === null) return 'text-gray-500';
  if (change > 0) return 'text-success';
  if (change < 0) return 'text-error';
  return 'text-gray-500';
};

export const formatPower = (power: number | undefined | null): string => {
  return formatLargeNumber(power);
};

export const formatKillpoints = (kp: number | undefined | null): string => {
  return formatLargeNumber(kp);
};
