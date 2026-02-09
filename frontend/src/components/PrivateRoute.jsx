import React from 'react';
import { Navigate } from 'react-router-dom';

const PrivateRoute = ({ children }) => {
  const token = localStorage.getItem('better_auth_token');

  // Check if token exists and is valid
  if (!token) {
    console.log('No token found, redirecting to login');
    return <Navigate to="/login" replace />;
  }

  // Verify token is not expired (basic check)
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    const currentTime = Date.now() / 1000;

    if (payload.exp < currentTime) {
      console.log('Token expired, redirecting to login');
      localStorage.removeItem('better_auth_token');
      localStorage.removeItem('better_auth_user');
      return <Navigate to="/login" replace />;
    }
  } catch (error) {
    console.error('Error parsing token:', error);
    localStorage.removeItem('better_auth_token');
    localStorage.removeItem('better_auth_user');
    return <Navigate to="/login" replace />;
  }

  return children;
};

export default PrivateRoute;