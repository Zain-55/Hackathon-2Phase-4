import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add JWT token to requests
apiClient.interceptors.request.use(
  (config) => {
    // Get the JWT token from localStorage at request time
    const token = localStorage.getItem("better_auth_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle common errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access - remove invalid token
      localStorage.removeItem('better_auth_token');
      localStorage.removeItem('better_auth_user');
      // Let the calling code handle the redirect using our ProtectedRoute
    }
    return Promise.reject(error);
  }
);

export default apiClient;

// API functions for tasks
export const taskApi = {
  // Get all tasks for the authenticated user
  getUserTasks: async () => {
    console.log('Button Click -> Handler Entry');
    console.log('Before API call - fetching tasks');

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const response = await apiClient.get('/api/tasks');
      console.log('API call succeeded:', response.data);
      return response.data;
    } catch (error) {
      console.error('API call error:', error);
      throw error;
    }
  },

  // Get a specific task
  getTask: async (taskId: number) => {
    console.log('Getting specific task - id:', taskId);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const response = await apiClient.get(`/api/tasks/${taskId}`);
      console.log('API call succeeded:', response.data);
      return response.data;
    } catch (error) {
      console.error('API call error:', error);
      throw error;
    }
  },

  // Create a new task
  createTask: async (taskData: { title: string; description?: string; completed?: boolean }) => {
    console.log('Button Click -> Handler Entry');
    console.log('Before API call - task data:', taskData);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const response = await apiClient.post('/api/tasks', taskData);
      console.log('API call succeeded:', response.data);
      return response.data;
    } catch (error) {
      console.error('API call error:', error);
      throw error;
    }
  },

  // Update a task
  updateTask: async (taskId: number, taskData: Partial<{ title: string; description?: string; completed?: boolean }>) => {
    console.log('Updating task - id:', taskId, 'data:', taskData);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const response = await apiClient.put(`/api/tasks/${taskId}`, taskData);
      console.log('API call succeeded:', response.data);
      return response.data;
    } catch (error) {
      console.error('API call error:', error);
      throw error;
    }
  },

  // Toggle task completion
  toggleTaskCompletion: async (taskId: number, completed: boolean) => {
    console.log('Toggling task completion - id:', taskId, 'completed:', completed);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const response = await apiClient.patch(`/api/tasks/${taskId}`, { completed });
      console.log('API call succeeded:', response.data);
      return response.data;
    } catch (error) {
      console.error('API call error:', error);
      throw error;
    }
  },

  // Delete a task
  deleteTask: async (taskId: number) => {
    console.log('Deleting task - id:', taskId);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const response = await apiClient.delete(`/api/tasks/${taskId}`);
      console.log('API call succeeded:', response.data);
      return response.data;
    } catch (error) {
      console.error('API call error:', error);
      throw error;
    }
  },
};

// API functions for authentication (these are now handled by the auth client)
// Keeping these functions for compatibility with existing code that might call them
// These functions should not be used anymore as auth is handled by Better Auth
export const authApi = {
  login: async (email: string, password: string) => {
    throw new Error("Authentication should be handled by Better Auth, not the backend API");
  },

  register: async (email: string, password: string) => {
    throw new Error("Authentication should be handled by Better Auth, not the backend API");
  },
};