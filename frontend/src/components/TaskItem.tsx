'use client';

import React, { useState } from 'react';
import { taskApi } from '../services/api';
import { Button } from '@/components/components/ui/button';
import { Badge } from '@/components/components/ui/badge';
import { Checkbox } from '@/components/components/ui/checkbox';
import { Card, CardContent } from '@/components/components/ui/card';
import { motion, AnimatePresence } from 'framer-motion';
import {
  MoreVertical,
  Calendar as CalendarIcon,
  Edit3,
  Trash2,
  CheckCircle,
  Circle as CircleIcon
} from 'lucide-react';

interface Task {
  id: number;
  user_id: string;
  title: string;
  description?: string;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

interface TaskItemProps {
  task: Task;
  token: string | null;
  onToggleComplete: (taskId: number, completed: boolean) => void;
  onDelete: (taskId: number) => void;
  onEdit: (task: Task) => void;
}

const TaskItem: React.FC<TaskItemProps> = ({ task, token, onToggleComplete, onDelete, onEdit }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Decode JWT token to get current user ID
  const getTokenUserId = (): string | null => {
    if (!token) return null;

    try {
      // Split the token and decode the payload
      const parts = token.split('.');
      if (parts.length !== 3) {
        console.error('Invalid token format');
        return null;
      }

      const payload = parts[1];
      const decodedPayload = atob(payload);
      const parsedPayload = JSON.parse(decodedPayload);

      return parsedPayload.sub || parsedPayload.userId || parsedPayload.id; // Handle different JWT claim names
    } catch (error) {
      console.error('Error decoding token:', error);
      return null;
    }
  };

  const currentUserIsOwner = getTokenUserId() === task.user_id;

  const handleToggleComplete = async () => {
    setLoading(true);
    setError(null);
    try {
      await taskApi.toggleTaskCompletion(task.id, !task.completed);
      onToggleComplete(task.id, !task.completed);
    } catch (error: any) {
      setError(error.message || 'Error toggling task completion');
      console.error('Error toggling task completion:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    setLoading(true);
    setError(null);
    try {
      await taskApi.deleteTask(task.id);
      onDelete(task.id);
    } catch (error: any) {
      setError(error.message || 'Error deleting task');
      console.error('Error deleting task:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.2 }}
    >
      <Card className={`border-0 shadow-sm transition-all duration-200 hover:shadow-md ${
        task.completed
          ? 'bg-gray-50/50 dark:bg-gray-800/50 border border-gray-200 dark:border-gray-700/50'
          : 'bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700'
      }`}>
        <CardContent className="p-5">
          {error && (
            <div className="mb-3 p-2 bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 rounded-md text-sm">
              {error}
            </div>
          )}

          <div className="flex items-start gap-4">
            <div className="pt-1">
              <Checkbox
                id={`task-${task.id}`}
                checked={task.completed}
                onCheckedChange={handleToggleComplete}
                disabled={loading}
                className="data-[state=checked]:bg-green-500 data-[state=checked]:border-green-500"
              />
            </div>

            <div className="flex-1 min-w-0">
              <div className="flex items-start justify-between gap-2">
                <div className="flex-1">
                  <h3 className={`text-base font-medium ${
                    task.completed
                      ? 'line-through text-gray-500 dark:text-gray-400'
                      : 'text-gray-900 dark:text-white'
                  }`}>
                    {task.title}
                  </h3>

                  {task.description && (
                    <p className={`text-sm mt-1 ${
                      task.completed
                        ? 'line-through text-gray-500 dark:text-gray-500'
                        : 'text-gray-600 dark:text-gray-300'
                    }`}>
                      {task.description.length > 150
                        ? `${task.description.substring(0, 150)}...`
                        : task.description}
                    </p>
                  )}

                  <div className="mt-3 flex items-center gap-4 text-xs text-gray-500 dark:text-gray-400">
                    <div className="flex items-center gap-1">
                      <CalendarIcon className="h-3 w-3" />
                      <span>Created: {formatDate(task.created_at)}</span>
                    </div>

                    {task.updated_at !== task.created_at && (
                      <div className="flex items-center gap-1">
                        <CheckCircle className="h-3 w-3" />
                        <span>Updated: {formatDate(task.updated_at)}</span>
                      </div>
                    )}
                  </div>
                </div>

                <div className="flex items-center gap-1">
                  {task.completed ? (
                    <Badge variant="secondary" className="text-xs bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">
                      Completed
                    </Badge>
                  ) : (
                    <Badge variant="outline" className="text-xs border-blue-200 text-blue-800 dark:border-blue-800 dark:text-blue-400">
                      Pending
                    </Badge>
                  )}
                </div>
              </div>
            </div>

            {currentUserIsOwner && (
              <div className="flex items-center gap-1">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onEdit(task)}
                  disabled={loading}
                  className="h-8 w-8 p-0 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
                >
                  <Edit3 className="h-4 w-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleDelete}
                  disabled={loading}
                  className="h-8 w-8 p-0 text-red-500 hover:text-red-700 dark:text-red-400 dark:hover:text-red-300"
                >
                  <Trash2 className="h-4 w-4" />
                </Button>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
};

export default TaskItem;