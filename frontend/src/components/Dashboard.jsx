import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getAuthToken, getCurrentUser } from '../lib/auth';
import Tasks from './Tasks';

const Dashboard = () => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchUserData = async () => {
      try {
        const token = await getAuthToken();

        if (!token) {
          console.log('No token found, redirecting to login');
          navigate('/login');
          return;
        }

        const userData = await getCurrentUser();
        if (!userData) {
          console.log('No user data found, redirecting to login');
          navigate('/login');
          return;
        }

        setUser(userData);
      } catch (error) {
        console.error('Error fetching user data:', error);

        // Token is invalid/expired, redirect to login
        localStorage.removeItem('better_auth_token');
        localStorage.removeItem('better_auth_user');
        navigate('/login');
      } finally {
        setLoading(false);
      }
    };

    fetchUserData();
  }, [navigate]);

  const handleLogout = async () => {
    try {
      // Use the auth function to properly logout
      await import('../lib/auth').then(({ logout }) => logout());
      navigate('/login');
    } catch (error) {
      console.error('Logout error:', error);
      // Fallback cleanup
      localStorage.removeItem('better_auth_token');
      localStorage.removeItem('better_auth_user');
      navigate('/login');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <div className="dashboard p-6">
          <div className="max-w-4xl mx-auto">
            <div className="animate-pulse">
              <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-6"></div>
              <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2 mb-2"></div>
              <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-6"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <div className="dashboard p-6">
          <div className="max-w-4xl mx-auto">
            <div className="p-4 bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-md">
              {error}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="dashboard p-6">
        <div className="max-w-4xl mx-auto">
          <header className="flex justify-between items-center mb-8">
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-md transition-colors"
            >
              Logout
            </button>
          </header>

          {user && (
            <div className="mb-8 p-6 bg-white dark:bg-gray-800 rounded-lg shadow-sm">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                Welcome, {user.email || user.name}!
              </h2>
              <p className="text-gray-600 dark:text-gray-300 mt-1">
                User ID: {user.id}
              </p>
            </div>
          )}

          <div className="dashboard-content">
            <Tasks />
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;