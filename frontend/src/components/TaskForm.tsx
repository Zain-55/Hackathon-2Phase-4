import React, { useState, useEffect } from 'react';
import { Button } from '@/components/components/ui/button';
import { Input } from '@/components/components/ui/input';
import { Label } from '@/components/components/ui/label';
import { Textarea } from '@/components/components/ui/textarea';
import { Checkbox } from '@/components/components/ui/checkbox';

interface Task {
  id?: number;
  title: string;
  description?: string;
  completed: boolean;
}

interface TaskFormProps {
  onSubmit: (task: Task) => void;
  onCancel: () => void;
  task?: Task | null;
}

const TaskForm: React.FC<TaskFormProps> = ({ onSubmit, onCancel, task }) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [completed, setCompleted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [showCancelAlert, setShowCancelAlert] = useState(false);
  const [isDirty, setIsDirty] = useState(false);

  useEffect(() => {
    if (task) {
      setTitle(task.title);
      setDescription(task.description || '');
      setCompleted(task.completed);
    } else {
      // Reset form for new task
      setTitle('');
      setDescription('');
      setCompleted(false);
    }
    // Clear errors when task changes
    setError(null);
    setErrors({});
    setIsDirty(false);
  }, [task]);

  const validate = () => {
    const newErrors: Record<string, string> = {};

    if (!title.trim()) {
      newErrors.title = 'Title is required';
    } else if (title.trim().length > 255) {
      newErrors.title = 'Title must be less than 255 characters';
    }

    if (description && description.length > 1000) {
      newErrors.description = 'Description must be less than 1000 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    console.log('TaskForm: handleSubmit called');

    if (!validate()) {
      console.log('TaskForm: Validation failed', errors);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const taskData: Task = {
        id: task?.id,
        title: title.trim(),
        description: description.trim() || undefined,
        completed
      };

      console.log('TaskForm: Calling onSubmit with data:', taskData);
      await onSubmit(taskData);
      console.log('TaskForm: onSubmit success');
    } catch (err: any) {
      console.error('TaskForm: Error in onSubmit:', err);
      setError(err.message || 'An error occurred while saving the task');
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = () => {
    if (!isDirty) {
      setIsDirty(true);
    }
  };

  const handleCancel = () => {
    if (isDirty && (title.trim() || description.trim())) {
      setShowCancelAlert(true);
    } else {
      onCancel();
    }
  };

  const handleConfirmCancel = () => {
    setShowCancelAlert(false);
    onCancel();
  };

  const handleDiscardCancel = () => {
    setShowCancelAlert(false);
  };

  return (
    <>
      <form onSubmit={handleSubmit} className="space-y-6">
        {error && (
          <div className="p-3 rounded-md bg-red-50 dark:bg-red-900/20 text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}

        <div className="space-y-2">
          <Label htmlFor="title" className="text-sm font-medium">
            Title *
          </Label>
          <Input
            id="title"
            value={title}
            onChange={(e) => {
              setTitle(e.target.value);
              handleInputChange();
            }}
            required
            disabled={loading}
            placeholder="Enter task title..."
            className={`${errors.title ? 'border-red-500 focus-visible:ring-red-500' : ''}`}
          />
          {errors.title && <p className="text-sm text-red-600 font-medium">{errors.title}</p>}
        </div>

        <div className="space-y-2">
          <Label htmlFor="description" className="text-sm font-medium">
            Description
          </Label>
          <Textarea
            id="description"
            value={description}
            onChange={(e) => {
              setDescription(e.target.value);
              handleInputChange();
            }}
            rows={4}
            disabled={loading}
            placeholder="Enter task description (optional)..."
            className={`${errors.description ? 'border-red-500 focus-visible:ring-red-500' : ''}`}
          />
          {errors.description && <p className="text-sm text-red-600 font-medium">{errors.description}</p>}
        </div>

        <div className="flex items-center space-x-2 pt-2">
          <Checkbox
            id="completed"
            checked={completed}
            onCheckedChange={(checked) => {
              setCompleted(!!checked);
              handleInputChange();
            }}
            disabled={loading}
          />
          <Label htmlFor="completed" className="text-sm font-medium">
            Mark as completed
          </Label>
        </div>

        <div className="flex gap-3 pt-2">
          <Button
            type="submit"
            disabled={loading}
            className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white"
          >
            {loading ? (
              <div className="flex items-center justify-center">
                <svg className="animate-spin -ml-1 mr-3 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                {task ? 'Updating...' : 'Creating...'}
              </div>
            ) : (
              task ? 'Update Task' : 'Create Task'
            )}
          </Button>

          <Button
            type="button"
            variant="outline"
            onClick={handleCancel}
            disabled={loading}
          >
            Cancel
          </Button>
        </div>
      </form>

      {/* Simple Cancel Confirmation Modal */}
      {showCancelAlert && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl max-w-sm w-full p-6">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">Unsaved Changes</h3>
            <p className="text-gray-600 dark:text-gray-400 mb-6">
              You have unsaved changes. Are you sure you want to discard them?
            </p>
            <div className="flex gap-3">
              <Button
                type="button"
                variant="outline"
                onClick={handleDiscardCancel}
                className="flex-1"
              >
                Continue Editing
              </Button>
              <Button
                type="button"
                onClick={handleConfirmCancel}
                className="flex-1 bg-red-600 hover:bg-red-700 text-white"
              >
                Discard Changes
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};

export default TaskForm;