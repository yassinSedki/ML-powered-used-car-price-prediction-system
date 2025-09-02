import axios, { AxiosResponse, AxiosError, InternalAxiosRequestConfig } from 'axios';
import { toast } from 'react-toastify';

// Extend Axios config to include metadata
interface CustomAxiosRequestConfig extends InternalAxiosRequestConfig {
  metadata?: {
    startTime: Date;
  };
}

// Types
export interface CarPredictionRequest {
  brand: string;
  model: string;
  model_year: number;
  mileage: number;
  fuel_type: string;
  engine: string;
  transmission: string;
  ext_col: string;
  int_col: string;
  accident: string;
  clean_title: string;
}

export interface PredictionResult {
  predicted_price: number;
  confidence_score?: number;
  price_range?: {
    min: number;
    max: number;
  };
  model_version: string;
  prediction_timestamp: string;
}

export interface CarPredictionResponse {
  success: boolean;
  result?: PredictionResult;
  error?: string;
  message?: string;
}

export interface BatchPredictionRequest {
  cars: CarPredictionRequest[];
}

export interface BatchPredictionResponse {
  success: boolean;
  results?: PredictionResult[];
  errors?: string[];
  message?: string;
  total_predictions: number;
  successful_predictions: number;
}

export interface HealthCheckResponse {
  status: string;
  version: string;
  uptime_seconds: number;
  timestamp: string;
  components: {
    model_service: {
      status: string;
      message: string;
    };
    api: {
      status: string;
      message: string;
    };
  };
}

export interface ModelInfo {
  status: string;
  model_type: string;
  model_version: string;
  features_count: number;
  training_date: string;
  performance_metrics: {
    rmse: number;
    mae: number;
    r2_score: number;
    mape: number;
  };
  feature_importance?: Array<{
    feature: string;
    importance: number;
  }>;
}

export interface ApiError {
  error: string;
  message: string;
  details?: any;
  timestamp: string;
}

// API Configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const API_VERSION = '/api/v1';

// Create axios instance
const apiClient = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  timeout: 30000, // 30 seconds
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config: CustomAxiosRequestConfig) => {
    // Add timestamp to requests for debugging
    config.metadata = { startTime: new Date() };
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // Calculate request duration
    const config = response.config as CustomAxiosRequestConfig;
    const duration = new Date().getTime() - (config.metadata?.startTime?.getTime() || 0);
    console.log(`API Request completed in ${duration}ms:`, {
      method: response.config.method?.toUpperCase(),
      url: response.config.url,
      status: response.status,
      duration: `${duration}ms`,
    });
    return response;
  },
  (error: AxiosError) => {
    // Handle common errors
    if (error.response) {
      // Server responded with error status
      const apiError = error.response.data as ApiError;
      console.error('API Error:', {
        status: error.response.status,
        error: apiError.error || 'Unknown error',
        message: apiError.message || error.message,
        url: error.config?.url,
      });
      
      // Show user-friendly error messages
      if (error.response.status >= 500) {
        toast.error('Server error. Please try again later.');
      } else if (error.response.status === 404) {
        toast.error('Service not found. Please check if the API is running.');
      } else if (error.response.status === 422) {
        toast.error('Invalid input data. Please check your form.');
      }
    } else if (error.request) {
      // Network error
      console.error('Network Error:', error.message);
      toast.error('Network error. Please check your connection and try again.');
    } else {
      // Other error
      console.error('Request Error:', error.message);
      toast.error('An unexpected error occurred.');
    }
    
    return Promise.reject(error);
  }
);

// API Service Class
class ApiService {
  // Health Check
  async healthCheck(): Promise<HealthCheckResponse> {
    const response = await apiClient.get<HealthCheckResponse>('/health/');
    return response.data;
  }

  // Get model information
  async getModelInfo(): Promise<ModelInfo> {
    const response = await apiClient.get<ModelInfo>('/predictions/model/info');
    return response.data;
  }

  // Single car prediction
  async predictCarPrice(carData: CarPredictionRequest): Promise<CarPredictionResponse> {
    const response = await apiClient.post<CarPredictionResponse>('/predictions/predict', carData);
    return response.data;
  }

  // Batch predictions
  async predictBatchCarPrices(batchData: BatchPredictionRequest): Promise<BatchPredictionResponse> {
    const response = await apiClient.post<BatchPredictionResponse>('/predictions/predict/batch', batchData);
    return response.data;
  }

  // Get prediction examples
  async getPredictionExamples(): Promise<Record<string, CarPredictionRequest[]>> {
    const response = await apiClient.get<Record<string, CarPredictionRequest[]>>('/predictions/examples');
    return response.data;
  }

  // Reload model
  async reloadModel(): Promise<{ success: boolean; message: string }> {
    const response = await apiClient.post<{ success: boolean; message: string }>('/predictions/model/reload');
    return response.data;
  }

  // System metrics
  async getSystemMetrics(): Promise<any> {
    const response = await apiClient.get('/health/metrics');
    return response.data;
  }

  // Readiness check
  async checkReadiness(): Promise<{ ready: boolean; message: string }> {
    const response = await apiClient.get<{ ready: boolean; message: string }>('/health/ready');
    return response.data;
  }

  // Liveness check
  async checkLiveness(): Promise<{ alive: boolean; timestamp: string }> {
    const response = await apiClient.get<{ alive: boolean; timestamp: string }>('/health/live');
    return response.data;
  }
}

// Create and export API service instance
export const apiService = new ApiService();

// Export axios instance for custom requests
export { apiClient };

// Utility functions
export const formatPrice = (price: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(price);
};

export const formatPercentage = (value: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'percent',
    minimumFractionDigits: 1,
    maximumFractionDigits: 1,
  }).format(value / 100);
};

export const formatNumber = (value: number): string => {
  return new Intl.NumberFormat('en-US').format(value);
};

// Error handling utilities
export const handleApiError = (error: any): string => {
  if (error.response?.data?.message) {
    return error.response.data.message;
  }
  if (error.response?.data?.error) {
    return error.response.data.error;
  }
  if (error.message) {
    return error.message;
  }
  return 'An unexpected error occurred';
};

export const isApiError = (error: any): error is AxiosError => {
  return error.isAxiosError === true;
};