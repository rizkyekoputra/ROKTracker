/**
 * Utility functions for exporting data in various formats
 */

/**
 * Convert data array to CSV format
 */
export function convertToCSV(data: any[], headers?: string[]): string {
  if (!data || data.length === 0) return '';

  // Get headers from first object if not provided
  const csvHeaders = headers || Object.keys(data[0]);

  // Create CSV header row
  const headerRow = csvHeaders.join(',');

  // Create CSV data rows
  const dataRows = data.map(row => {
    return csvHeaders.map(header => {
      const value = row[header];

      // Handle null/undefined
      if (value === null || value === undefined) return '';

      // Handle numbers
      if (typeof value === 'number') return value;

      // Handle strings - escape quotes and wrap in quotes if contains comma
      const stringValue = String(value);
      if (stringValue.includes(',') || stringValue.includes('"') || stringValue.includes('\n')) {
        return `"${stringValue.replace(/"/g, '""')}"`;
      }

      return stringValue;
    }).join(',');
  });

  return [headerRow, ...dataRows].join('\n');
}

/**
 * Download data as CSV file
 */
export function downloadCSV(data: any[], filename: string, headers?: string[]): void {
  const csv = convertToCSV(data, headers);
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');

  if (link.download !== undefined) {
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `${filename}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }
}

/**
 * Download data as JSON file
 */
export function downloadJSON(data: any, filename: string): void {
  const json = JSON.stringify(data, null, 2);
  const blob = new Blob([json], { type: 'application/json;charset=utf-8;' });
  const link = document.createElement('a');

  if (link.download !== undefined) {
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `${filename}.json`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }
}

/**
 * Format number for export (remove commas, keep decimals)
 */
export function formatNumberForExport(value: number | undefined | null): number | string {
  if (value === null || value === undefined) return '';
  return value;
}

/**
 * Prepare governor data for export
 */
export function prepareGovernorsForExport(governors: any[]) {
  return governors.map(gov => ({
    'Governor ID': gov.governor_id,
    'Name': gov.name,
    'Power': formatNumberForExport(gov.power),
    'KvK Points': formatNumberForExport(gov.kvk_points),
    'Killpoints': formatNumberForExport(gov.killpoints),
    'Alliance': gov.alliance || 'None',
    'T4 Kills': formatNumberForExport(gov.t4_kills),
    'T5 Kills': formatNumberForExport(gov.t5_kills),
    'T4+T5 Kills': formatNumberForExport(gov.t4t5_kills),
    'Deads': formatNumberForExport(gov.deads),
    'Helps': formatNumberForExport(gov.helps),
    'RSS Gathered': formatNumberForExport(gov.rss_gathered),
    'RSS Assistance': formatNumberForExport(gov.rss_assistance),
  }));
}

/**
 * Prepare alliance data for export
 */
export function prepareAlliancesForExport(alliances: any[]) {
  return alliances.map(alliance => ({
    'Alliance': alliance.alliance,
    'Members': alliance.members,
    'Total Power': formatNumberForExport(alliance.total_power),
    'Average Power': formatNumberForExport(alliance.avg_power),
    'Total Killpoints': formatNumberForExport(alliance.avg_killpoints),
    'Total T4+T5 Kills': formatNumberForExport(alliance.total_t4t5_kills),
  }));
}

/**
 * Prepare comparison data for export
 */
export function prepareComparisonForExport(comparison: any) {
  const exportData: any = {
    summary: {
      'Scan 1': `${comparison.scan_1.scan_name} (${comparison.scan_1.scan_date})`,
      'Scan 2': `${comparison.scan_2.scan_name} (${comparison.scan_2.scan_date})`,
      'Total Power Change': formatNumberForExport(comparison.summary.total_power_change),
      'Total Power Change %': `${comparison.summary.total_power_change_pct}%`,
      'Governor Count Change': comparison.summary.governor_count_change,
      'New Governors': comparison.summary.new_governors_count,
      'Departed Governors': comparison.summary.departed_governors_count,
      'Alliance Changes': comparison.summary.alliance_changes_count,
    },
    top_power_gainers: comparison.top_gainers.power.map((gov: any) => ({
      'Name': gov.name,
      'Alliance': gov.alliance || 'None',
      'Current Power': formatNumberForExport(gov.power),
      'Power Change': formatNumberForExport(gov.power_change),
      'Change %': `${gov.power_change_pct}%`,
    })),
    top_power_losers: comparison.top_losers.power.map((gov: any) => ({
      'Name': gov.name,
      'Alliance': gov.alliance || 'None',
      'Current Power': formatNumberForExport(gov.power),
      'Power Change': formatNumberForExport(gov.power_change),
      'Change %': `${gov.power_change_pct}%`,
    })),
    new_governors: comparison.new_governors.map((gov: any) => ({
      'Name': gov.name,
      'Alliance': gov.alliance || 'None',
      'Power': formatNumberForExport(gov.power),
      'Killpoints': formatNumberForExport(gov.killpoints),
    })),
    departed_governors: comparison.departed_governors.map((gov: any) => ({
      'Name': gov.name,
      'Alliance': gov.alliance || 'None',
      'Power': formatNumberForExport(gov.power),
      'Killpoints': formatNumberForExport(gov.killpoints),
    })),
  };

  if (comparison.alliance_changes.length > 0) {
    exportData.alliance_changes = comparison.alliance_changes.map((gov: any) => ({
      'Name': gov.name,
      'Power': formatNumberForExport(gov.power),
      'Old Alliance': gov.old_alliance || 'None',
      'New Alliance': gov.alliance || 'None',
    }));
  }

  return exportData;
}
