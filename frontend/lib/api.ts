import axios, { type AxiosError, type AxiosInstance, type InternalAxiosRequestConfig } from "axios"
import Cookies from "@/node_modules/@types/js-cookie"
import type {
  AuthResponse,
  LoginCredentials,
  SignupCredentials,
  PasswordResetRequest,
  PasswordReset,
  TwoFactorSetup,
  User,
} from "@/types/auth"
import type { UserProfile, UpdateProfileData, ChangePasswordData, ChangeEmailData } from "@/types/user"

// API URL - can be switched between Node.js (port 3000) and Python (port 8000) backends
const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

// Token management
const TOKEN_KEY = "access_token"
const REFRESH_TOKEN_KEY = "refresh_token"

export const getAccessToken = (): string | undefined => {
  return Cookies.get(TOKEN_KEY)
}

export const getRefreshToken = (): string | undefined => {
  return Cookies.get(REFRESH_TOKEN_KEY)
}

export const setTokens = (accessToken: string, refreshToken: string): void => {
  Cookies.set(TOKEN_KEY, accessToken, { expires: 7, secure: true, sameSite: "strict" })
  Cookies.set(REFRESH_TOKEN_KEY, refreshToken, { expires: 30, secure: true, sameSite: "strict" })
}

export const clearTokens = (): void => {
  Cookies.remove(TOKEN_KEY)
  Cookies.remove(REFRESH_TOKEN_KEY)
}

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000,
})

// Request interceptor - add auth token
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = getAccessToken()
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  },
)

// Response interceptor - handle token refresh
let isRefreshing = false
let failedQueue: Array<{
  resolve: (value?: unknown) => void
  reject: (reason?: unknown) => void
}> = []

const processQueue = (error: Error | null, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token)
    }
  })
  failedQueue = []
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject })
        })
          .then((token) => {
            if (originalRequest.headers) {
              originalRequest.headers.Authorization = `Bearer ${token}`
            }
            return apiClient(originalRequest)
          })
          .catch((err) => {
            return Promise.reject(err)
          })
      }

      originalRequest._retry = true
      isRefreshing = true

      const refreshToken = getRefreshToken()

      if (!refreshToken) {
        clearTokens()
        window.location.href = "/login"
        return Promise.reject(error)
      }

      try {
        const response = await axios.post(`${API_URL}/api/auth/refresh`, {
          refreshToken,
        })

        const { accessToken, refreshToken: newRefreshToken } = response.data
        setTokens(accessToken, newRefreshToken)

        processQueue(null, accessToken)

        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${accessToken}`
        }

        return apiClient(originalRequest)
      } catch (refreshError) {
        processQueue(refreshError as Error, null)
        clearTokens()
        window.location.href = "/login"
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  },
)

// Auth API endpoints
export const authApi = {
  // Email/Password Authentication
  signup: async (credentials: SignupCredentials): Promise<AuthResponse> => {
    const response = await apiClient.post("/api/auth/signup", {
      email: credentials.email,
      password: credentials.password,
      firstName: credentials.name?.split(' ')[0] || '',
      lastName: credentials.name?.split(' ').slice(1).join(' ') || '',
    })
    const { user, accessToken, refreshToken } = response.data
    setTokens(accessToken, refreshToken)
    return {
      user: {
        id: user.id,
        email: user.email,
        name: user.name,
        avatar: user.avatar,
        emailVerified: user.emailVerified || false,
        twoFactorEnabled: user.twoFactorEnabled || false,
        createdAt: user.createdAt,
        updatedAt: user.updatedAt,
      },
      tokens: { accessToken, refreshToken }
    }
  },

  login: async (credentials: LoginCredentials): Promise<AuthResponse> => {
    const response = await apiClient.post("/api/auth/login", {
      email: credentials.email,
      password: credentials.password,
    })
    const data = response.data

    // Check if 2FA is required
    if (data.requiresTwoFactor || data.requires_2fa) {
      return {
        user: null as any,
        tokens: { accessToken: "", refreshToken: "" },
        requiresTwoFactor: true
      }
    }

    const { user, access_token, refresh_token, accessToken, refreshToken } = data
    const finalAccessToken = access_token || accessToken
    const finalRefreshToken = refresh_token || refreshToken
    setTokens(finalAccessToken, finalRefreshToken)
    return {
      user: {
        id: user.id,
        email: user.email,
        name: user.name || user.full_name,
        avatar: user.avatar || user.avatar_url,
        emailVerified: user.emailVerified || user.email_verified || false,
        twoFactorEnabled: user.twoFactorEnabled || user.two_factor_enabled || false,
        createdAt: user.createdAt || user.created_at,
        updatedAt: user.updatedAt || user.updated_at,
      },
      tokens: { accessToken: finalAccessToken, refreshToken: finalRefreshToken }
    }
  },

  logout: async (): Promise<void> => {
    try {
      const refreshToken = getRefreshToken()
      if (refreshToken) {
        await apiClient.post("/api/auth/logout", { refreshToken })
      }
    } finally {
      clearTokens()
    }
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await apiClient.get("/api/auth/me")
    const data = response.data

    // Handle Python backend response structure
    const user = data.user || data
    return {
      id: user.id,
      email: user.email,
      name: user.name || user.full_name || '',
      avatar: user.avatar || user.avatar_url,
      emailVerified: user.emailVerified || user.email_verified || false,
      twoFactorEnabled: user.twoFactorEnabled || user.two_factor_enabled || false,
      createdAt: user.createdAt || user.created_at,
      updatedAt: user.updatedAt || user.updated_at,
    }
  },

  // Email Verification
  verifyEmail: async (token: string): Promise<void> => {
    await apiClient.post("/api/auth/verify-email", { token })
  },

  resendVerification: async (): Promise<void> => {
    await apiClient.post("/api/auth/resend-verification")
  },

  // Password Reset
  forgotPassword: async (request: PasswordResetRequest): Promise<void> => {
    await apiClient.post("/api/auth/forgot-password", { email: request.email })
  },

  resetPassword: async (reset: PasswordReset): Promise<void> => {
    await apiClient.post("/api/auth/reset-password", {
      token: reset.token,
      password: reset.password,
    })
  },

  // Two-Factor Authentication
  setup2FA: async (): Promise<TwoFactorSetup> => {
    const response = await apiClient.post("/api/auth/2fa/setup")
    return response.data
  },

  verify2FA: async (code: string, trustDevice?: boolean): Promise<AuthResponse> => {
    const response = await apiClient.post("/api/auth/2fa/verify", { code, trustDevice })
    const { user, accessToken, refreshToken } = response.data
    setTokens(accessToken, refreshToken)
    return {
      user: {
        id: user.id,
        email: user.email,
        name: user.name,
        avatar: user.avatar,
        emailVerified: user.emailVerified || false,
        twoFactorEnabled: user.twoFactorEnabled || false,
        createdAt: user.createdAt,
        updatedAt: user.updatedAt,
      },
      tokens: { accessToken, refreshToken }
    }
  },

  disable2FA: async (password: string): Promise<void> => {
    await apiClient.post("/api/auth/2fa/disable", { password })
  },

  // OAuth
  getOAuthUrl: (provider: string): string => {
    return `${API_URL}/api/auth/${provider}`
  },
}

// User API endpoints
export const userApi = {
  getProfile: async (): Promise<UserProfile> => {
    const response = await apiClient.get("/api/users/profile")
    const data = response.data

    // Handle both snake_case and camelCase from backend
    return {
      id: data.id,
      email: data.email,
      name: data.name || data.full_name || '',
      avatar: data.avatar || data.avatar_url,
      bio: data.bio || "",
      phone: data.phone || "",
      emailVerified: data.emailVerified || data.email_verified || false,
      twoFactorEnabled: data.twoFactorEnabled || data.two_factor_enabled || false,
      createdAt: data.createdAt || data.created_at,
      updatedAt: data.updatedAt || data.updated_at,
    }
  },

  updateProfile: async (profileData: UpdateProfileData): Promise<UserProfile> => {
    const response = await apiClient.put("/api/users/profile", {
      name: profileData.name,
      full_name: profileData.name,
      bio: profileData.bio,
      phone: profileData.phone,
    })
    const data = response.data

    return {
      id: data.id,
      email: data.email,
      name: data.name || data.full_name || '',
      avatar: data.avatar || data.avatar_url,
      bio: data.bio || "",
      phone: data.phone || "",
      emailVerified: data.emailVerified || data.email_verified || false,
      twoFactorEnabled: data.twoFactorEnabled || data.two_factor_enabled || false,
      createdAt: data.createdAt || data.created_at,
      updatedAt: data.updatedAt || data.updated_at,
    }
  },

  changePassword: async (passwordData: ChangePasswordData): Promise<void> => {
    await apiClient.post("/api/users/change-password", {
      current_password: passwordData.currentPassword,
      new_password: passwordData.newPassword,
    })
  },

  changeEmail: async (emailData: ChangeEmailData): Promise<void> => {
    await apiClient.post("/api/users/change-email", {
      new_email: emailData.newEmail,
      password: emailData.password,
    })
  },

  deleteAccount: async (password: string): Promise<void> => {
    await apiClient.delete("/api/users/account", { data: { password } })
    clearTokens()
  },

  getDashboardStats: async (): Promise<any> => {
    const response = await apiClient.get("/api/users/dashboard/stats")
    return response.data
  },

  getSettings: async (): Promise<any> => {
    const response = await apiClient.get("/api/users/settings")
    return response.data
  },
}

export default apiClient
