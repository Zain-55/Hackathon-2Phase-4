'use client';

import React, { useState, useEffect } from 'react';
import { Menu, Plus, Search, Calendar, Clock, CheckCircle2, Circle, MoreHorizontal, LogOut } from 'lucide-react';
import TaskSkeleton from '../../src/components/TaskSkeleton';
import { useAuth } from '../../src/contexts/AuthContext';
import { taskApi } from '../../src/services/api';
import TaskItem from '../../src/components/TaskItem';
import TaskForm from '../../src/components/TaskForm';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/components/ui/button';
import Sidebar from '../../src/components/Sidebar';
import { motion, AnimatePresence } from 'framer-motion';
import { useToast } from '@/components/hooks/use-toast';
import { Toaster } from '@/components/components/ui/toaster';
import Chatbot from '../../src/components/Chatbot';

export default function DashboardClient() {
  const { user, token, loading, error, logout } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [filter, setFilter] = useState('all'); // all, active, completed
  const router = useRouter();
  const { toast } = useToast();

  // State for loading tasks
  const [isTasksLoading, setIsTasksLoading] = useState(false);

  // Fetch tasks when component mounts or when user is authenticated
  useEffect(() => {
    const fetchTasks = async () => {
      setIsTasksLoading(true);
      try {
        if (user) {
          const userTasks = await taskApi.getUserTasks();
          setTasks(userTasks);
        }
      } catch (error) {
        console.error('Error fetching tasks:', error);
        toast({
          title: "Error",
          description: "Failed to load tasks. Please try again.",
          variant: "destructive",
        });
      } finally {
        setIsTasksLoading(false);
      }
    };

    if (user) {
      fetchTasks();
    }
  }, [user, toast]);



  const handleAddTask = () => {
    setEditingTask(null);
    setShowForm(true);
  };

  const handleEditTask = (task) => {
    setEditingTask(task);
    setShowForm(true);
  };

  const handleSubmitTask = async (taskData) => {
    try {
      if (taskData.id) {
        // Update existing task
        const updatedTask = await taskApi.updateTask(
          taskData.id,
          taskData
        );
        setTasks(tasks.map(t => t.id === taskData.id ? updatedTask : t));
        toast({
          title: "Success",
          description: "Task updated successfully!",
        });
      } else {
        // Create new task
        // Ensure we don't send an ID for new tasks
        const { id, ...createData } = taskData;
        const newTask = await taskApi.createTask(createData);

        // Use functional state update to ensure we have the latest state
        setTasks(prevTasks => {
          const newTasks = [...prevTasks, newTask];
          return newTasks;
        });

        toast({
          title: "Success",
          description: "Task created successfully!",
        });
      }

      // Close form only after success
      setShowForm(false);
      setEditingTask(null);
    } catch (error) {
      console.error('Error saving task:', error);
      toast({
        title: "Error",
        description: "Failed to save task. Please try again.",
        variant: "destructive",
      });
      // Do NOT close dialog on error so user can retry
    }
  };

  const handleCancelForm = () => {
    setShowForm(false);
    setEditingTask(null);
  };

  const handleToggleComplete = (taskId, completed) => {
    setTasks(tasks.map(task =>
      task.id === taskId ? { ...task, completed } : task
    ));

    toast({
      title: "Success",
      description: completed ? "Task marked as completed!" : "Task marked as incomplete!",
    });
  };

  const handleDeleteTask = (taskId) => {
    setTasks(tasks.filter(task => task.id !== taskId));
    toast({
      title: "Success",
      description: "Task deleted successfully!",
    });
  };

  // Handler for task actions from the chatbot
  const handleTaskAction = async (action) => {
    switch(action.type) {
      case 'add':
        try {
          // Create new task using the API
          const newTask = await taskApi.createTask({
            title: action.description,
            description: '',
            completed: false
          });
          
          // Update local state
          setTasks(prevTasks => [...prevTasks, newTask]);
          
          toast({
            title: "Success",
            description: `Task added: ${action.description}`,
          });
        } catch (error) {
          console.error('Error adding task:', error);
          toast({
            title: "Error",
            description: "Failed to add task. Please try again.",
            variant: "destructive",
          });
        }
        break;
        
      case 'delete':
        try {
          // Delete task using the API
          await taskApi.deleteTask(action.taskId);
          
          // Update local state
          setTasks(prevTasks => prevTasks.filter(task => task.id !== action.taskId));
          
          toast({
            title: "Success",
            description: `Task ${action.taskId} deleted`,
          });
        } catch (error) {
          console.error('Error deleting task:', error);
          toast({
            title: "Error",
            description: "Failed to delete task. Please try again.",
            variant: "destructive",
          });
        }
        break;
        
      case 'edit':
        try {
          // Update task using the API
          const updatedTask = await taskApi.updateTask(action.taskId, {
            ...tasks.find(t => t.id === action.taskId),
            title: action.description
          });
          
          // Update local state
          setTasks(prevTasks => 
            prevTasks.map(task => 
              task.id === action.taskId ? updatedTask : task
            )
          );
          
          toast({
            title: "Success",
            description: `Task ${action.taskId} updated`,
          });
        } catch (error) {
          console.error('Error editing task:', error);
          toast({
            title: "Error",
            description: "Failed to edit task. Please try again.",
            variant: "destructive",
          });
        }
        break;
        
      case 'clear':
        try {
          // Delete all tasks
          const tasksToDelete = [...tasks];
          for (const task of tasksToDelete) {
            await taskApi.deleteTask(task.id);
          }
          
          // Update local state
          setTasks([]);
          
          toast({
            title: "Success",
            description: "All tasks cleared",
          });
        } catch (error) {
          console.error('Error clearing tasks:', error);
          toast({
            title: "Error",
            description: "Failed to clear tasks. Please try again.",
            variant: "destructive",
          });
        }
        break;
        
      case 'show':
        // Show tasks in toast
        if (tasks.length === 0) {
          toast({
            title: "Info",
            description: "No tasks to show",
          });
        } else {
          const taskTitles = tasks.map(task => task.title).join(', ');
          toast({
            title: "Your Tasks",
            description: taskTitles.length > 100 ? taskTitles.substring(0, 100) + '...' : taskTitles,
          });
        }
        break;
        
      default:
        console.warn('Unknown task action:', action);
    }
  };


  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    );
  }

  // Filter tasks based on search query and filter state
  const filteredTasks = tasks.filter(task => {
    const matchesSearch = task.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (task.description && task.description.toLowerCase().includes(searchQuery.toLowerCase()));
    const matchesFilter = filter === 'all' ||
      (filter === 'active' && !task.completed) ||
      (filter === 'completed' && task.completed);
    return matchesSearch && matchesFilter;
  });

  const activeTasks = filteredTasks.filter(task => !task.completed);
  const completedTasks = filteredTasks.filter(task => task.completed);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex">
      {/* Sidebar for desktop */}
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden lg:ml-0">
        {/* Mobile header */}
        <header className="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700 lg:hidden">
          <div className="px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between h-16">
              <button
                onClick={() => setSidebarOpen(true)}
                className="p-2 rounded-md text-gray-400 hover:text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-700 focus:outline-none"
              >
                <Menu className="h-6 w-6" />
              </button>
              <div className="flex-1 flex justify-center">
                <h1 className="text-xl font-semibold text-gray-900 dark:text-white">TodoPro</h1>
              </div>
              <div className="flex items-center">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={logout}
                  className="text-red-600 hover:text-red-700 dark:text-red-400 dark:hover:text-red-300"
                >
                  <LogOut className="h-4 w-4" />
                </Button>
              </div>
            </div>
          </div>
        </header>

        {/* Desktop header */}
        <header className="hidden lg:block bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <span className="text-xl font-bold text-gray-900 dark:text-white">TodoPro</span>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-3">
                  {/* User avatar */}
                  <div className="w-10 h-10 bg-indigo-600 rounded-full flex items-center justify-center text-white font-medium">
                    {(user?.name || user?.email)?.charAt(0)?.toUpperCase() || 'U'}
                  </div>

                  {/* User info */}
                  <div className="flex flex-col">
                    <span className="text-sm font-medium text-gray-900 dark:text-white">
                      {user?.name || user?.email?.split('@')[0]}
                    </span>
                    <span className="text-xs text-gray-500 dark:text-gray-400">
                      {user?.email}
                    </span>
                  </div>
                </div>

                <div className="flex items-center space-x-2">
                  <Button
                    onClick={logout}
                    variant="outline"
                    size="sm"
                    className="text-red-600 border-red-600 hover:bg-red-50 dark:hover:bg-red-900/20 dark:text-red-400 dark:border-red-400"
                  >
                    <LogOut className="h-4 w-4 mr-1" />
                    Logout
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          <div className="max-w-6xl mx-auto">
            <div className="space-y-8">
              {/* Header section */}
              <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                <div>
                  <h1 className="text-3xl font-bold text-gray-900 dark:text-white">My Tasks</h1>
                  <p className="text-gray-600 dark:text-gray-400 mt-1">Manage your daily tasks efficiently</p>
                </div>

                <div className="flex flex-col sm:flex-row gap-3 w-full sm:w-auto">
                  <div className="relative flex-grow sm:flex-grow-0">
                    <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                    <input
                      type="text"
                      placeholder="Search tasks..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 w-full sm:w-64 h-10"
                    />
                  </div>

                  <select
                    value={filter}
                    onChange={(e) => setFilter(e.target.value)}
                    className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 min-w-[120px] h-10"
                  >
                    <option value="all">All Tasks</option>
                    <option value="active">Active</option>
                    <option value="completed">Completed</option>
                  </select>

                  <Button
                    onClick={handleAddTask}
                    className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 transition-colors min-w-[120px] justify-center h-10"
                  >
                    <Plus className="h-4 w-4" />
                    Add Task
                  </Button>
                </div>
              </div>

              {/* Stats */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 flex items-center">
                  <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-lg flex-shrink-0">
                    <Circle className="h-6 w-6 text-blue-600 dark:text-blue-400" />
                  </div>
                  <div className="ml-4 flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-400">Active</p>
                    <p className="text-2xl font-semibold text-gray-900 dark:text-white truncate">{tasks.filter(t => !t.completed).length}</p>
                  </div>
                </div>

                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 flex items-center">
                  <div className="p-3 bg-green-100 dark:bg-green-900/30 rounded-lg flex-shrink-0">
                    <CheckCircle2 className="h-6 w-6 text-green-600 dark:text-green-400" />
                  </div>
                  <div className="ml-4 flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-400">Completed</p>
                    <p className="text-2xl font-semibold text-gray-900 dark:text-white truncate">{tasks.filter(t => t.completed).length}</p>
                  </div>
                </div>

                <div className="bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 flex items-center">
                  <div className="p-3 bg-purple-100 dark:bg-purple-900/30 rounded-lg flex-shrink-0">
                    <Calendar className="h-6 w-6 text-purple-600 dark:text-purple-400" />
                  </div>
                  <div className="ml-4 flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-600 dark:text-gray-400">Total</p>
                    <p className="text-2xl font-semibold text-gray-900 dark:text-white truncate">{tasks.length}</p>
                  </div>
                </div>
              </div>

              {/* Task sections */}
              <div className="space-y-8">
                {filteredTasks.length === 0 ? (
                  <div className="text-center py-16">
                    <div className="mx-auto w-24 h-24 bg-gray-200 dark:bg-gray-700 rounded-full flex items-center justify-center mb-6">
                      <CheckCircle2 className="w-12 h-12 text-gray-400 dark:text-gray-500" />
                    </div>
                    <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">No tasks found</h3>
                    <p className="text-gray-600 dark:text-gray-400 mb-6">
                      {searchQuery || filter !== 'all'
                        ? 'Try adjusting your search or filter to find what you\'re looking for.'
                        : 'Get started by creating your first task'
                      }
                    </p>
                    {!searchQuery && filter === 'all' && (
                      <Button
                        onClick={handleAddTask}
                        className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg flex items-center gap-2 mx-auto transition-colors min-w-[180px] justify-center"
                      >
                        <Plus className="h-4 w-4" />
                        Create Your First Task
                      </Button>
                    )}
                  </div>
                ) : (
                  <>
                    {activeTasks.length > 0 && (
                      <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6"
                      >
                        <div className="flex items-center justify-between mb-6">
                          <h2 className="text-xl font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                            <Circle className="h-5 w-5 text-blue-500" />
                            Active Tasks
                          </h2>
                          <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400">
                            {activeTasks.length} tasks
                          </span>
                        </div>
                        <div className="space-y-4">
                          {isTasksLoading ? (
                            Array.from({ length: 3 }).map((_, index) => (
                              <TaskSkeleton key={`active-skeleton-${index}`} />
                            ))
                          ) : (
                            <AnimatePresence>
                              {activeTasks.map(task => (
                                <motion.div
                                  key={task.id}
                                  initial={{ opacity: 0, height: 0 }}
                                  animate={{ opacity: 1, height: 'auto' }}
                                  exit={{ opacity: 0, height: 0 }}
                                  transition={{ duration: 0.3 }}
                                >
                                  <TaskItem
                                    task={task}
                                    token={token}
                                    onToggleComplete={handleToggleComplete}
                                    onDelete={handleDeleteTask}
                                    onEdit={handleEditTask}
                                  />
                                </motion.div>
                              ))}
                            </AnimatePresence>
                          )}
                        </div>
                      </motion.div>
                    )}

                    {completedTasks.length > 0 && (
                      <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6"
                      >
                        <div className="flex items-center justify-between mb-6">
                          <h2 className="text-xl font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                            <CheckCircle2 className="h-5 w-5 text-green-500" />
                            Completed Tasks
                          </h2>
                          <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">
                            {completedTasks.length} tasks
                          </span>
                        </div>
                        <div className="space-y-4">
                          {isTasksLoading ? (
                            Array.from({ length: 3 }).map((_, index) => (
                              <TaskSkeleton key={`completed-skeleton-${index}`} />
                            ))
                          ) : (
                            <AnimatePresence>
                              {completedTasks.map(task => (
                                <motion.div
                                  key={task.id}
                                  initial={{ opacity: 0, height: 0 }}
                                  animate={{ opacity: 1, height: 'auto' }}
                                  exit={{ opacity: 0, height: 0 }}
                                  transition={{ duration: 0.3 }}
                                >
                                  <TaskItem
                                    task={task}
                                    token={token}
                                    onToggleComplete={handleToggleComplete}
                                    onDelete={handleDeleteTask}
                                    onEdit={handleEditTask}
                                  />
                                </motion.div>
                              ))}
                            </AnimatePresence>
                          )}
                        </div>
                      </motion.div>
                    )}
                  </>
                )}
              </div>
            </div>
          </div>
        </main>
      </div>

      {/* Simple Task Form Modal */}
      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                  {editingTask ? 'Edit Task' : 'Create New Task'}
                </h2>
                <button
                  onClick={handleCancelForm}
                  className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 text-2xl"
                >
                  &times;
                </button>
              </div>

              <TaskForm
                onSubmit={handleSubmitTask}
                onCancel={handleCancelForm}
                task={editingTask}
              />
            </div>
          </div>
        </div>
      )}

      {/* Toast notifications */}
      <Toaster />
      
      {/* AI Chatbot */}
      <Chatbot onTaskAction={handleTaskAction} />
    </div>
  );
}