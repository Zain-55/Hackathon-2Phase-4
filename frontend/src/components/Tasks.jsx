import React, { useState, useEffect } from 'react';
import { taskApi } from '../services/api';
import TaskForm from './TaskForm';
import TaskItem from './TaskItem';
import { Button } from '@/components/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/components/ui/card';
import { Skeleton } from './TaskSkeleton';

const Tasks = () => {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState(null);

  // Load tasks on component mount
  useEffect(() => {
    fetchTasks();
  }, []);

  const fetchTasks = async () => {
    setLoading(true);
    setError('');

    try {
      console.log('Button Click -> Handler Entry');
      console.log('Before API call - fetching tasks');

      // Read token directly at request time
      const token = localStorage.getItem("better_auth_token");
      console.log('Token at request time:', token);

      console.log('Axios/Fetch execution started');

      const data = await taskApi.getUserTasks();
      console.log('API call succeeded:', data);

      // Handle the response format - check if it has a tasks property or is an array
      if (Array.isArray(data)) {
        setTasks(data);
      } else if (data && Array.isArray(data.tasks)) {
        setTasks(data.tasks);
      } else {
        setTasks([]);
      }
    } catch (err) {
      console.error('Error fetching tasks:', err);
      setError(`Failed to load tasks: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleAddTask = async (taskData) => {
    console.log('Button Click -> Handler Entry');
    console.log('Before API call - task data:', taskData);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at request time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const newTask = await taskApi.createTask(taskData);
      console.log('API call succeeded:', newTask);
      setTasks(prev => [...prev, newTask]);
      setShowForm(false);
    } catch (err) {
      console.error('API call error:', err);
      // Show error but still attempt the request
      setError(`Failed to create task: ${err.message}`);
    }
  };

  const handleUpdateTask = async (taskData) => {
    console.log('Updating task - task data:', taskData);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at update time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const updatedTask = await taskApi.updateTask(taskData.id, {
        title: taskData.title,
        description: taskData.description,
        completed: taskData.completed
      });

      console.log('API call succeeded:', updatedTask);
      setTasks(prev => prev.map(task =>
        task.id === updatedTask.id ? updatedTask : task
      ));
      setEditingTask(null);
      setShowForm(false);
    } catch (err) {
      console.error('Error updating task:', err);
      setError(`Failed to update task: ${err.message}`);
    }
  };

  const handleToggleComplete = async (taskId, completed) => {
    console.log('Toggling task completion - id:', taskId, 'completed:', completed);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at toggle time:', token);

    console.log('Axios/Fetch execution started');

    try {
      const updatedTask = await taskApi.toggleTaskCompletion(taskId, completed);

      console.log('API call succeeded:', updatedTask);
      setTasks(prev => prev.map(task =>
        task.id === taskId ? { ...task, completed: updatedTask.completed } : task
      ));
    } catch (err) {
      console.error('Error toggling task completion:', err);
      setError(`Failed to toggle task: ${err.message}`);
    }
  };

  const handleDeleteTask = async (taskId) => {
    console.log('Deleting task - id:', taskId);

    // Read token directly at request time
    const token = localStorage.getItem("better_auth_token");
    console.log('Token at delete time:', token);

    console.log('Axios/Fetch execution started');

    try {
      await taskApi.deleteTask(taskId);

      console.log('API call succeeded: task deleted');
      setTasks(prev => prev.filter(task => task.id !== taskId));
    } catch (err) {
      console.error('Error deleting task:', err);
      setError(`Failed to delete task: ${err.message}`);
    }
  };

  const handleEditTask = (task) => {
    setEditingTask(task);
    setShowForm(true);
  };

  const handleFormSubmit = (taskData) => {
    if (editingTask) {
      handleUpdateTask({ ...taskData, id: editingTask.id });
    } else {
      handleAddTask(taskData);
    }
  };

  const handleCancelForm = () => {
    setShowForm(false);
    setEditingTask(null);
  };

  if (loading && tasks.length === 0) {
    return (
      <div className="space-y-4">
        <Skeleton />
        <Skeleton />
        <Skeleton />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Tasks</CardTitle>
          <Button
            onClick={() => {
              console.log('Add Task button clicked');
              setEditingTask(null);
              setShowForm(true);
            }}
            className="bg-indigo-600 hover:bg-indigo-700 text-white"
          >
            + Add Task
          </Button>
        </CardHeader>
        <CardContent>
          {error && (
            <div className="mb-4 p-3 rounded-md bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 text-sm">
              {error}
            </div>
          )}

          {showForm && (
            <div className="mb-6 pb-6 border-b border-gray-200 dark:border-gray-700">
              <h3 className="text-lg font-medium mb-4">
                {editingTask ? 'Edit Task' : 'Create New Task'}
              </h3>
              <TaskForm
                onSubmit={handleFormSubmit}
                onCancel={handleCancelForm}
                task={editingTask}
              />
            </div>
          )}

          {tasks.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-500 dark:text-gray-400">
                {loading ? 'Loading tasks...' : 'No tasks yet. Add your first task!'}
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {tasks.map(task => (
                <TaskItem
                  key={task.id}
                  task={task}
                  onToggleComplete={(id, completed) => handleToggleComplete(id, completed)}
                  onDelete={handleDeleteTask}
                  onEdit={handleEditTask}
                />
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default Tasks;