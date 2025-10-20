import axios from 'axios';

// Use environment variable if set, otherwise use the current origin (works with ngrok and local)
const API_BASE_URL = import.meta.env.VITE_API_URL || window.location.origin;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface Governor {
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
  kvk_points?: number;  // KvK Points: (T4*10 + T5*20 + Deaths*1)
  death_goal?: number;  // Individual death goal based on power
  killpoints_goal?: number;  // Individual killpoints goal based on power
}

export interface DashboardSummary {
  latest_scan_date?: string;
  total_governors: number;
  avg_power: number;
  total_power: number;
  avg_killpoints: number;
  total_killpoints: number;
  power_change?: number;
  total_t4t5: number;
}

export interface Alliance {
  alliance: string;
  members: number;
  avg_power: number;
  total_power: number;
  avg_killpoints: number;
  total_t4t5_kills: number;
}

export interface TrendData {
  scan_date: string;
  avg_power: number;
  avg_killpoints: number;
  active_governors: number;
  total_t4t5_kills: number;
}

export interface Scan {
  scan_id: string;
  scan_date: string;
  scan_name: string;
  total_governors: number;
  war_title?: string;
}

export interface ScanComparisonSummary {
  total_power_change: number;
  total_power_change_pct: number;
  avg_power_change: number;
  governor_count_change: number;
  new_governors_count: number;
  departed_governors_count: number;
  alliance_changes_count: number;
}

export interface GovernorChange {
  governor_id: string;
  name: string;
  power: number;
  power_change: number;
  power_change_pct: number;
  killpoints: number;
  killpoints_change: number;
  killpoints_change_pct: number;
  alliance?: string;
  alliance_changed: boolean;
  old_alliance?: string;
  t4t5_kills?: number;
  t4t5_kills_change?: number;
}

export interface NewDepartedGovernor {
  governor_id: string;
  name: string;
  power: number;
  killpoints: number;
  alliance?: string;
}

export interface TopGainer {
  governor_id: string;
  name: string;
  power?: number;
  power_change?: number;
  power_change_pct?: number;
  killpoints?: number;
  killpoints_change?: number;
  killpoints_change_pct?: number;
  alliance?: string;
}

export interface AllianceChange {
  governor_id: string;
  name: string;
  alliance: string;
  old_alliance: string;
  power: number;
}

export interface ScanComparison {
  scan_1: Scan;
  scan_2: Scan;
  summary: ScanComparisonSummary;
  governor_changes: GovernorChange[];
  new_governors: NewDepartedGovernor[];
  departed_governors: NewDepartedGovernor[];
  top_gainers: {
    power: TopGainer[];
    killpoints: TopGainer[];
  };
  top_losers: {
    power: TopGainer[];
  };
  alliance_changes: AllianceChange[];
}

export interface ScanDiffSummary {
  scan_1: Scan;
  scan_2: Scan;
  total_power_change: number;
  total_power_change_pct: number;
  avg_power_change: number;
  governor_count_change: number;
  total_killpoints_change: number;
}

export interface WarMetadata {
  scan_1: Scan;
  scan_2: Scan;
  war_title?: string;
}

export interface War {
  war_title: string;
  start_date: string;
  end_date: string;
  scan_count: number;
}

export interface GovernorsResponse {
  data: Governor[];
  pagination: {
    page: number;
    limit: number;
    total: number;
    pages: number;
  };
  war_metadata?: WarMetadata;
}

// API Functions
export const apiService = {
  // Health check
  async checkHealth() {
    const response = await api.get('/api/health');
    return response.data;
  },

  // Dashboard
  async getDashboardSummary(): Promise<DashboardSummary> {
    const response = await api.get<DashboardSummary>('/api/dashboard/summary');
    return response.data;
  },

  // Scans
  async getLatestScan() {
    const response = await api.get('/api/scans/latest');
    return response.data;
  },

  async getScansList(limit = 50): Promise<Scan[]> {
    const response = await api.get<Scan[]>('/api/scans/list', {
      params: { limit },
    });
    return response.data;
  },

  // Governors
  async getGovernors(params: {
    page?: number;
    limit?: number;
    sort_by?: string;
    order?: string;
    alliance?: string;
    search?: string;
    power_min?: number;
    power_max?: number;
    killpoints_min?: number;
    killpoints_max?: number;
    t4t5_kills_min?: number;
    t4t5_kills_max?: number;
    compare_scan_id?: string;  // Scan ID to compare against for war gains
    war_title?: string;  // Filter by war title
    base_scan_id?: string;  // Base scan ID (older) for manual comparison
    current_scan_id?: string;  // Current scan ID (newer) for manual comparison
  }): Promise<GovernorsResponse> {
    const response = await api.get<GovernorsResponse>('/api/governors', {
      params,
    });
    return response.data;
  },

  async getGovernor(governorId: string): Promise<Governor> {
    const response = await api.get<Governor>(`/api/governors/${governorId}`);
    return response.data;
  },

  async getGovernorHistory(governorId: string, days = 30) {
    const response = await api.get(`/api/governors/${governorId}/history`, {
      params: { days },
    });
    return response.data;
  },

  // Alliances
  async getAlliances(): Promise<Alliance[]> {
    const response = await api.get<Alliance[]>('/api/alliances');
    return response.data;
  },

  // Trends
  async getKingdomTrends(days = 30): Promise<{ data: TrendData[]; period_days: number }> {
    const response = await api.get('/api/trends', {
      params: { days },
    });
    return response.data;
  },

  // Top governors by metric
  async getTopGovernors(metric: string, limit = 100) {
    const response = await api.get(`/api/top/${metric}`, {
      params: { limit },
    });
    return response.data;
  },

  // Scan comparison
  async compareScans(scanId1?: string, scanId2?: string): Promise<ScanComparison> {
    const response = await api.get<ScanComparison>('/api/scans/compare', {
      params: {
        scan_id_1: scanId1,
        scan_id_2: scanId2,
      },
    });
    return response.data;
  },

  async getScanDiffSummary(scanId1?: string, scanId2?: string): Promise<ScanDiffSummary> {
    const response = await api.get<ScanDiffSummary>('/api/scans/diff-summary', {
      params: {
        scan_id_1: scanId1,
        scan_id_2: scanId2,
      },
    });
    return response.data;
  },

  // War management
  async updateWarTitle(scanId: string, warTitle: string): Promise<{ success: boolean; scan_id: string; war_title: string }> {
    const response = await api.put(`/api/scans/${scanId}/war-title`, null, {
      params: { war_title: warTitle },
    });
    return response.data;
  },

  async getWarsList(): Promise<War[]> {
    const response = await api.get<War[]>('/api/wars/list');
    return response.data;
  },
};

// WebSocket connection
export class WebSocketService {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 3000;
  private listeners: Map<string, Set<(data: any) => void>> = new Map();

  connect() {
    const wsUrl = API_BASE_URL.replace('http', 'ws') + '/ws/updates';

    try {
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.reconnectAttempts = 0;
      };

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          this.notifyListeners(data.type, data);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      this.ws.onclose = () => {
        console.log('WebSocket disconnected');
        this.attemptReconnect();
      };
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      this.attemptReconnect();
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
      setTimeout(() => this.connect(), this.reconnectDelay);
    }
  }

  on(event: string, callback: (data: any) => void) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set());
    }
    this.listeners.get(event)!.add(callback);
  }

  off(event: string, callback: (data: any) => void) {
    const eventListeners = this.listeners.get(event);
    if (eventListeners) {
      eventListeners.delete(callback);
    }
  }

  private notifyListeners(event: string, data: any) {
    const eventListeners = this.listeners.get(event);
    if (eventListeners) {
      eventListeners.forEach((callback) => callback(data));
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  send(data: any) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }
}

export const wsService = new WebSocketService();
