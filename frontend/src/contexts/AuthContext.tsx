'use client';

import React, { createContext, useContext, useReducer, ReactNode, useEffect, useState } from 'react';
import { authClient } from '../lib/auth';

interface User {
  id: string;
  email: string;
  name?: string;
}

interface AuthState {
  user: User | null;
  token: string | null;
  loading: boolean;
  error: string | null;
}

interface AuthAction {
  type: string;
  payload?: any;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  loading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  register: (email: string, password: string, name: string) => Promise<void>;
}

const initialState: AuthState = {
  user: null,
  token: null,
  loading: typeof window !== 'undefined', // Only load on client side
  error: null,
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const authReducer = (state: AuthState, action: AuthAction): AuthState => {
  switch (action.type) {
    case 'LOGIN_START':
      return { ...state, loading: true, error: null };
    case 'LOGIN_SUCCESS':
      return { ...state, loading: false, user: action.payload.user, token: action.payload.token };
    case 'LOGIN_FAILURE':
      return { ...state, loading: false, error: action.payload };
    case 'LOGOUT':
      return { ...state, user: null, token: null };
    case 'SET_USER':
      return { ...state, user: action.payload, loading: false };
    case 'SET_ERROR':
      return { ...state, error: action.payload, loading: false };
    default:
      return state;
  }
};

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [state, dispatch] = useReducer(authReducer, initialState);
  const [mounted, setMounted] = useState(false);

  // Mark as mounted on client side
  useEffect(() => {
    setMounted(true);
    if (typeof window !== 'undefined') {
      const checkAuthStatus = async () => {
        try {
          const session = await authClient.getSession();
          if (session?.user) {
            const token = session.accessToken;
            dispatch({ type: 'LOGIN_SUCCESS', payload: { user: session.user, token } });
          } else {
            dispatch({ type: 'SET_USER', payload: null });
          }
        } catch (error) {
          dispatch({ type: 'SET_ERROR', payload: 'Failed to check authentication status' });
        }
      };

      checkAuthStatus();
    } else {
      // On server, set loading to false immediately
      dispatch({ type: 'SET_USER', payload: null });
    }
  }, []);

  const login = async (email: string, password: string) => {
    dispatch({ type: 'LOGIN_START' });
    try {
      const result: any = await authClient.signIn.email({
        email,
        password,
        callbackURL: '/dashboard',
      });

      if (result && result.error) {
        dispatch({ type: 'LOGIN_FAILURE', payload: result.error.message });
        throw new Error(result.error.message);
      }

      const session = await authClient.getSession();
      const token = session?.accessToken;

      dispatch({ type: 'LOGIN_SUCCESS', payload: { user: session?.user, token } });
    } catch (error: any) {
      // Provide more specific error messages
      let errorMessage = error.message || 'Login failed';

      if (error.message?.includes('Network error') || error.message?.includes('could not connect')) {
        errorMessage = 'Cannot connect to the server. Please make sure the backend is running on http://localhost:8000';
      } else if (error.message?.includes('401')) {
        errorMessage = 'Invalid email or password';
      } else if (error.message?.includes('Failed to fetch')) {
        errorMessage = 'Server is unreachable. Please check your connection and make sure the backend is running.';
      }

      dispatch({ type: 'LOGIN_FAILURE', payload: errorMessage });
      throw new Error(errorMessage);
    }
  };

  const register = async (email: string, password: string, name: string) => {
    dispatch({ type: 'LOGIN_START' });
    try {
      const result: any = await authClient.signUp.email({
        email,
        password,
        name,
        callbackURL: '/dashboard',
      });

      if (result && result.error) {
        dispatch({ type: 'LOGIN_FAILURE', payload: result.error.message });
        throw new Error(result.error.message);
      }

      const session = await authClient.getSession();
      const token = session?.accessToken;

      dispatch({ type: 'LOGIN_SUCCESS', payload: { user: session?.user, token } });
    } catch (error: any) {
      // Provide more specific error messages
      let errorMessage = error.message || 'Registration failed';

      if (error.message?.includes('400')) {
        if (error.message.includes('User already exists')) {
          errorMessage = 'A user with this email already exists. Please use a different email.';
        } else if (error.message.includes('Invalid email')) {
          errorMessage = 'Please enter a valid email address.';
        } else if (error.message.includes('Password')) {
          errorMessage = 'Password requirements not met. Please check your password.';
        }
      }

      dispatch({ type: 'LOGIN_FAILURE', payload: errorMessage });
      throw new Error(errorMessage);
    }
  };

  const logout = async () => {
    try {
      await authClient.signOut();
      dispatch({ type: 'LOGOUT' });
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  // If not mounted (server side), return null or a minimal state
  if (!mounted) {
    return (
      <AuthContext.Provider value={{
        user: null,
        token: null,
        loading: true,
        error: null,
        login: async () => {},
        logout: async () => {},
        register: async () => {}
      }}>
        {children}
      </AuthContext.Provider>
    );
  }

  return (
    <AuthContext.Provider value={{
      user: state.user,
      token: state.token,
      loading: state.loading,
      error: state.error,
      login,
      logout,
      register
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};