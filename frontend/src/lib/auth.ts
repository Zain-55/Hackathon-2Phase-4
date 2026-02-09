// Better Auth client - calls backend API for authentication
// This integrates with the backend's JWT-based authentication system
export const authClient = {
  signIn: {
    email: async (params: { email: string; password: string; callbackURL: string }) => {
      // Call the backend login API
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
          email: params.email,
          password: params.password,
        }),
      });

      if (!response.ok) {
        // Handle network errors
        if (response.status === 0) {
          throw new Error('Network error - Could not connect to the server. Please make sure the backend is running.');
        }

        const errorData = await response.json().catch(() => ({}));
        throw new Error(`Login failed: ${response.status} - ${errorData.detail || ''}`);
      }

      const data = await response.json();

      // Store the JWT token received from backend for use with API calls
      localStorage.setItem('better_auth_token', data.access_token);
      localStorage.setItem('better_auth_user', JSON.stringify({
        id: data.user_id,
        email: data.email,
        name: data.email.split('@')[0],
      }));

      return {
        user: {
          id: data.user_id,
          email: data.email,
          name: data.email.split('@')[0],
        },
        access_token: data.access_token,
        token_type: data.token_type,
      };
    }
  },

  signUp: {
    email: async (params: { email: string; password: string; name: string; callbackURL: string }) => {
      // Call the backend register API
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
          email: params.email,
          password: params.password,
          name: params.name || '',
        }),
      });

      if (!response.ok) {
        // Handle network errors
        if (response.status === 0) {
          throw new Error('Network error - Could not connect to the server. Please make sure the backend is running.');
        }

        const errorData = await response.json().catch(() => ({}));
        throw new Error(`Registration failed: ${response.status} - ${errorData.detail || ''}`);
      }

      const data = await response.json();

      // Store the JWT token received from backend for use with API calls
      localStorage.setItem('better_auth_token', data.access_token);
      localStorage.setItem('better_auth_user', JSON.stringify({
        id: data.user_id,
        email: data.email,
        name: data.name || params.name || data.email.split('@')[0],
      }));

      return {
        user: {
          id: data.user_id,
          email: data.email,
          name: data.name || params.name || data.email.split('@')[0],
        },
        access_token: data.access_token,
        token_type: data.token_type,
      };
    }
  },

  signOut: async () => {
    // Clear the stored token
    localStorage.removeItem('better_auth_token');
    localStorage.removeItem('better_auth_user');
    return { success: true };
  },

  getSession: async () => {
    // Get session from Better Auth
    const token = localStorage.getItem('better_auth_token');
    const userStr = localStorage.getItem('better_auth_user');

    if (token && userStr) {
      try {
        const user = JSON.parse(userStr);
        return {
          user: user,
          accessToken: token,
        };
      } catch (error) {
        console.error('Session validation error:', error);
        return null;
      }
    }
    return null;
  }
};

// Helper functions for authentication
export const login = async (email: string, password: string) => {
  try {
    const response: any = await authClient.signIn.email({
      email,
      password,
      callbackURL: '/dashboard',
    });
    return response;
  } catch (error) {
    console.error('Login error:', error);
    throw error;
  }
};

export const register = async (email: string, password: string, name: string) => {
  try {
    const response: any = await authClient.signUp.email({
      email,
      password,
      name,
      callbackURL: '/dashboard',
    });
    return response;
  } catch (error) {
    console.error('Registration error:', error);
    throw error;
  }
};

export const logout = async () => {
  try {
    await authClient.signOut();
    // Clear any local storage or cookies if needed
    localStorage.removeItem('authToken');
  } catch (error) {
    console.error('Logout error:', error);
    throw error;
  }
};

export const getCurrentUser = async () => {
  try {
    const session: any = await authClient.getSession();
    return session?.user || null;
  } catch (error) {
    console.error('Get current user error:', error);
    return null;
  }
};

// Function to get JWT token for API calls
export const getAuthToken = async (): Promise<string | null> => {
  try {
    const session: any = await authClient.getSession();
    if (session?.accessToken) {
      return session.accessToken;
    }
    // Fallback to checking the stored token directly
    const token = localStorage.getItem('better_auth_token');
    return token;
  } catch (error) {
    console.error('Get auth token error:', error);
    return null;
  }
};