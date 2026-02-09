import React from 'react';
import { Skeleton } from '@/components/components/ui/skeleton';

const TaskSkeleton = () => {
  return (
    <div className="p-5 space-y-4">
      <div className="flex items-center gap-4">
        <Skeleton className="h-5 w-5 rounded-sm" />
        <div className="flex-1 space-y-2">
          <Skeleton className="h-4 w-3/4" />
          <Skeleton className="h-4 w-1/2" />
          <div className="flex gap-2">
            <Skeleton className="h-6 w-16" />
            <Skeleton className="h-6 w-16" />
          </div>
        </div>
        <div className="flex gap-1">
          <Skeleton className="h-8 w-8 rounded" />
          <Skeleton className="h-8 w-8 rounded" />
        </div>
      </div>
    </div>
  );
};

export default TaskSkeleton;