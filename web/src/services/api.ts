import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import {
  AuthResponse,
  User,
  Report,
  AnalysisResponse,
  Campaign,
  CampaignDetail,
  Alert,
  Notification,
  AdminOverview,
  AdminAnalytics,
  PaginatedResponse,
} from '../types';

const API_BASE_URL = ((import.meta as any).env?.VITE_API_BASE_URL) || 'http://127.0.0.1:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

// Request interceptor to attach access token
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('scamalert_access_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for token refresh
let isRefreshing = false;
let failedQueue: Array<{
  resolve: (value?: unknown) => void;
  reject: (reason?: any) => void;
}> = [];

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (originalRequest.url?.includes('/auth/login') || originalRequest.url?.includes('/auth/refresh')) {
        return Promise.reject(error);
      }

      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            if (originalRequest.headers) {
              originalRequest.headers.Authorization = `Bearer ${token}`;
            }
            return apiClient(originalRequest);
          })
          .catch((err) => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = localStorage.getItem('scamalert_refresh_token');
      if (!refreshToken) {
        isRefreshing = false;
        return Promise.reject(error);
      }

      try {
        const { data } = await axios.post<AuthResponse>(`${API_BASE_URL}/auth/refresh`, {
          refresh_token: refreshToken,
        });

        localStorage.setItem('scamalert_access_token', data.access_token);
        localStorage.setItem('scamalert_refresh_token', data.refresh_token);

        apiClient.defaults.headers.common.Authorization = `Bearer ${data.access_token}`;
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
        }
        processQueue(null, data.access_token);
        return apiClient(originalRequest);
      } catch (refreshErr) {
        processQueue(refreshErr, null);
        localStorage.removeItem('scamalert_access_token');
        localStorage.removeItem('scamalert_refresh_token');
        localStorage.removeItem('scamalert_user');
        return Promise.reject(refreshErr);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

// Exported API Services
export const authService = {
  login: async (credentials: { email: string; password: string }): Promise<AuthResponse> => {
    const response = await apiClient.post<AuthResponse>('/auth/login', credentials);
    return response.data;
  },
  register: async (payload: { email: string; password: string; full_name: string; phone_number?: string }): Promise<AuthResponse> => {
    const response = await apiClient.post<AuthResponse>('/auth/register', payload);
    return response.data;
  },
  getCurrentUser: async (): Promise<User> => {
    const response = await apiClient.get<User>('/auth/me');
    return response.data;
  },
  logout: () => {
    localStorage.removeItem('scamalert_access_token');
    localStorage.removeItem('scamalert_refresh_token');
    localStorage.removeItem('scamalert_user');
  },
};

export const analysisService = {
  analyzeMessage: async (payload: { message_text: string; sender_info?: string; channel?: string }): Promise<AnalysisResponse> => {
    const response = await apiClient.post<AnalysisResponse>('/analysis/message', payload);
    return response.data;
  },
  analyzeUrl: async (payload: { target_url: string; context_notes?: string }): Promise<AnalysisResponse> => {
    const response = await apiClient.post<AnalysisResponse>('/analysis/url', payload);
    return response.data;
  },
  analyzePhone: async (payload: { phone_number: string; claimed_identity?: string; notes?: string }): Promise<AnalysisResponse> => {
    const response = await apiClient.post<AnalysisResponse>('/analysis/phone', payload);
    return response.data;
  },
  analyzeScreenshot: async (formData: FormData): Promise<AnalysisResponse> => {
    const response = await apiClient.post<AnalysisResponse>('/analysis/screenshot', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },
  getAnalysisById: async (id: string): Promise<AnalysisResponse> => {
    const response = await apiClient.get<AnalysisResponse>(`/analysis/${id}`);
    return response.data;
  },
};

export const reportService = {
  submitReport: async (payload: {
    title: string;
    description: string;
    scam_type: string;
    urgency_level: string;
    financial_loss?: number;
    incident_date?: string;
    is_anonymous?: boolean;
    extracted_indicators?: Array<{ indicator_type: string; raw_value: string }>;
  }): Promise<Report> => {
    const response = await apiClient.post<Report>('/reports', payload);
    return response.data;
  },
  getReports: async (params?: { page?: number; size?: number; scam_type?: string; status?: string }): Promise<PaginatedResponse<Report>> => {
    const response = await apiClient.get<PaginatedResponse<Report>>('/reports', { params });
    return response.data;
  },
  getReportById: async (id: string): Promise<Report> => {
    const response = await apiClient.get<Report>(`/reports/${id}`);
    return response.data;
  },
  submitFeedback: async (id: string, feedback: { was_helpful: boolean; feedback_notes?: string }): Promise<{ message: string }> => {
    const response = await apiClient.post<{ message: string }>(`/reports/${id}/feedback`, feedback);
    return response.data;
  },
};

export const campaignService = {
  getCampaigns: async (params?: { status?: string; category?: string }): Promise<PaginatedResponse<Campaign>> => {
    const response = await apiClient.get<PaginatedResponse<Campaign>>('/campaigns', { params });
    return response.data;
  },
  getCampaignById: async (id: string): Promise<CampaignDetail> => {
    const response = await apiClient.get<CampaignDetail>(`/campaigns/${id}`);
    return response.data;
  },
  getCampaignGraph: async (campaignId: string): Promise<any> => {
    const response = await apiClient.get(`/campaigns/${campaignId}/graph`);
    return response.data;
  },
  getProposedAssociations: async (): Promise<Array<{
    id: string;
    campaign_id: string;
    campaign_title: string;
    report_id: string;
    report_title: string;
    scam_type: string;
    financial_loss: number;
    association_type: string;
    confidence_score: number;
    linked_at?: string;
  }>> => {
    const response = await apiClient.get('/campaigns/associations/proposed');
    return response.data;
  },
  approveAssociation: async (campaignId: string, reportId: string, notes?: string): Promise<{ status: string; message: string }> => {
    const response = await apiClient.post(`/campaigns/${campaignId}/reports/${reportId}/approve`, { notes });
    return response.data;
  },
  rejectAssociation: async (campaignId: string, reportId: string, notes?: string): Promise<{ status: string; message: string }> => {
    const response = await apiClient.post(`/campaigns/${campaignId}/reports/${reportId}/reject`, { notes });
    return response.data;
  },
};

export const alertService = {
  getAlerts: async (params?: { target_region?: string; active_only?: boolean }): Promise<PaginatedResponse<Alert>> => {
    const response = await apiClient.get<PaginatedResponse<Alert>>('/alerts', { params });
    return response.data;
  },
  createAlert: async (payload: { title: string; alert_level: string; category: string; target_region: string; message: string }): Promise<any> => {
    const response = await apiClient.post('/alerts', payload);
    return response.data;
  },
  getNotifications: async (): Promise<PaginatedResponse<Notification>> => {
    const response = await apiClient.get<PaginatedResponse<Notification>>('/alerts/notifications');
    return response.data;
  },
  markNotificationRead: async (id: string): Promise<{ message: string }> => {
    const response = await apiClient.patch<{ message: string }>(`/notifications/${id}/read`);
    return response.data;
  },
};

export const adminService = {
  getOverview: async (): Promise<AdminOverview> => {
    const response = await apiClient.get<AdminOverview>('/admin/overview');
    return response.data;
  },
  getAdminReports: async (params?: { status?: string; page?: number; size?: number }): Promise<PaginatedResponse<Report>> => {
    const response = await apiClient.get<PaginatedResponse<Report>>('/admin/reports', { params });
    return response.data;
  },
  moderateReport: async (id: string, payload: { status: string; notes?: string }): Promise<Report> => {
    const response = await apiClient.patch<Report>(`/admin/reports/${id}/moderate`, payload);
    return response.data;
  },
  getAnalytics: async (): Promise<AdminAnalytics> => {
    const response = await apiClient.get<AdminAnalytics>('/admin/analytics');
    return response.data;
  },
};
