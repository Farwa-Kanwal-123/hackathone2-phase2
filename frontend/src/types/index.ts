// Task model matching backend API
export interface Task {
  id: string; // UUID
  user_id: string; // UUID
  title: string;
  description?: string;
  completed: boolean;
  created_at: string; // ISO datetime
  updated_at: string; // ISO datetime
}

// User model
export interface User {
  id: string;
  email: string;
}

// Auth response types
export interface AuthSignUpResponse {
  user: User;
  message: string;
}

export interface AuthSignInResponse {
  token: string;
  user: User;
  expires_at: string;
  message: string;
}

// JWT Token payload
export interface TokenPayload {
  userId: string;
  email: string;
  iat: number;
  exp: number;
}

// API Error response
export interface ApiError {
  detail: string;
  message?: string;
}

// Task creation/update payloads
export interface CreateTaskPayload {
  title: string;
  description?: string;
}

export interface UpdateTaskPayload {
  title?: string;
  description?: string;
  completed?: boolean;
}
