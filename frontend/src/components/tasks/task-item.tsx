"use client";

import * as React from "react";
import type { Task } from "@/types";
import { cn } from "@/lib/utils";
import { formatRelativeTime } from "@/lib/utils";
import { Checkbox } from "@/components/ui/checkbox";
import { Button } from "@/components/ui/button";

interface TaskItemProps {
  task: Task;
  onToggleComplete: (taskId: string, completed: boolean) => void;
  onEdit: (task: Task) => void;
  onDelete: (task: Task) => void;
  isUpdating?: boolean;
}

export function TaskItem({
  task,
  onToggleComplete,
  onEdit,
  onDelete,
  isUpdating = false,
}: TaskItemProps) {
  const handleToggle = () => {
    onToggleComplete(task.id, !task.completed);
  };

  return (
    <div
      className={cn(
        "group flex items-start gap-4 rounded-xl border bg-white p-4 transition-all duration-200 task-appear",
        "hover:shadow-lg hover:shadow-indigo-500/5 hover:-translate-y-0.5",
        "dark:bg-gray-800/80 dark:backdrop-blur-sm",
        task.completed
          ? "border-gray-100 bg-gray-50/80 dark:border-gray-700/50 dark:bg-gray-800/40"
          : "border-gray-200 hover:border-indigo-200 dark:border-gray-700 dark:hover:border-indigo-700/50",
        isUpdating && "opacity-50 pointer-events-none"
      )}
    >
      {/* Custom Styled Checkbox */}
      <div className="pt-0.5 flex-shrink-0">
        <label className="relative flex cursor-pointer items-center">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={() => handleToggle()}
            disabled={isUpdating}
            aria-label={`Mark "${task.title}" as ${task.completed ? "incomplete" : "complete"}`}
            className="peer sr-only"
          />
          <div
            className={cn(
              "h-5 w-5 rounded-md border-2 transition-all duration-200",
              "flex items-center justify-center",
              task.completed
                ? "border-emerald-500 bg-emerald-500 dark:border-emerald-400 dark:bg-emerald-500"
                : "border-gray-300 bg-white hover:border-indigo-400 dark:border-gray-600 dark:bg-gray-700 dark:hover:border-indigo-500",
              "peer-focus-visible:ring-2 peer-focus-visible:ring-indigo-500 peer-focus-visible:ring-offset-2"
            )}
          >
            {task.completed && (
              <svg className="h-3 w-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
              </svg>
            )}
          </div>
        </label>
      </div>

      <div className="min-w-0 flex-1">
        <h3
          className={cn(
            "text-sm font-semibold transition-colors duration-200",
            task.completed
              ? "text-gray-400 line-through dark:text-gray-500"
              : "text-gray-900 dark:text-gray-100"
          )}
        >
          {task.title}
        </h3>
        {task.description && (
          <p
            className={cn(
              "mt-1.5 text-sm leading-relaxed transition-colors duration-200",
              task.completed
                ? "text-gray-400 line-through dark:text-gray-500"
                : "text-gray-600 dark:text-gray-400"
            )}
          >
            {task.description}
          </p>
        )}
        <div className="mt-3 flex items-center gap-2 text-xs text-gray-400 dark:text-gray-500">
          <svg className="h-3.5 w-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          <span>{formatRelativeTime(task.created_at)}</span>
          {task.updated_at !== task.created_at && (
            <>
              <span className="text-gray-300 dark:text-gray-600">|</span>
              <span>Updated {formatRelativeTime(task.updated_at)}</span>
            </>
          )}
        </div>
      </div>

      <div className="flex items-center gap-1 opacity-0 transition-all duration-200 group-hover:opacity-100 focus-within:opacity-100">
        <Button
          variant="ghost"
          size="icon"
          onClick={() => onEdit(task)}
          disabled={isUpdating}
          aria-label={`Edit "${task.title}"`}
          className="h-8 w-8 rounded-lg text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 dark:hover:bg-indigo-900/30 dark:hover:text-indigo-400 transition-colors"
        >
          <svg
            className="h-4 w-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"
            />
          </svg>
        </Button>
        <Button
          variant="ghost"
          size="icon"
          onClick={() => onDelete(task)}
          disabled={isUpdating}
          aria-label={`Delete "${task.title}"`}
          className="h-8 w-8 rounded-lg text-gray-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-900/30 dark:hover:text-rose-400 transition-colors"
        >
          <svg
            className="h-4 w-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
            />
          </svg>
        </Button>
      </div>
    </div>
  );
}
