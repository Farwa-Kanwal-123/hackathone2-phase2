"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { useAuth, useUserId } from "@/context/auth-context";
import { useToast } from "@/components/ui/toast";
import { DashboardSkeleton } from "@/components/ui/skeletons";
import { Button } from "@/components/ui/button";
import {
  TaskList,
  CreateTaskForm,
  EditTaskDialog,
  DeleteTaskDialog,
} from "@/components/tasks";
import {
  getTasks,
  createTask,
  updateTask,
  deleteTask,
  toggleTaskComplete,
  ApiRequestError,
} from "@/lib/api";
import type { Task } from "@/types";

export default function DashboardPage() {
  const router = useRouter();
  const { user, isLoading: authLoading, isAuthenticated, logout } = useAuth();
  const userId = useUserId();
  const { addToast } = useToast();

  // Task state
  const [tasks, setTasks] = React.useState<Task[]>([]);
  const [isLoadingTasks, setIsLoadingTasks] = React.useState(true);
  const [isCreating, setIsCreating] = React.useState(false);
  const [updatingTaskId, setUpdatingTaskId] = React.useState<string | null>(null);
  const [isDeleting, setIsDeleting] = React.useState(false);

  // Dialog state
  const [editingTask, setEditingTask] = React.useState<Task | null>(null);
  const [deletingTask, setDeletingTask] = React.useState<Task | null>(null);

  // Redirect to login if not authenticated
  React.useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [authLoading, isAuthenticated, router]);

  // Fetch tasks on mount
  React.useEffect(() => {
    if (!userId) return;

    const fetchTasks = async () => {
      try {
        setIsLoadingTasks(true);
        const fetchedTasks = await getTasks(userId);
        setTasks(fetchedTasks);
      } catch (error) {
        if (error instanceof ApiRequestError) {
          if (error.status === 401) {
            addToast("Session expired. Please sign in again.", "error");
            logout();
          } else {
            addToast(error.detail || "Failed to load tasks", "error");
          }
        } else {
          addToast("Failed to load tasks", "error");
        }
      } finally {
        setIsLoadingTasks(false);
      }
    };

    fetchTasks();
  }, [userId, addToast, logout]);

  // Handle create task
  const handleCreateTask = async (title: string, description?: string) => {
    if (!userId) return;

    setIsCreating(true);
    try {
      const newTask = await createTask(userId, { title, description });
      setTasks((prev) => [newTask, ...prev]);
      addToast("Task created successfully", "success");
    } catch (error) {
      if (error instanceof ApiRequestError) {
        addToast(error.detail || "Failed to create task", "error");
      } else {
        addToast("Failed to create task", "error");
      }
      throw error; // Re-throw to let the form handle it
    } finally {
      setIsCreating(false);
    }
  };

  // Handle toggle complete
  const handleToggleComplete = async (taskId: string, completed: boolean) => {
    if (!userId) return;

    setUpdatingTaskId(taskId);
    try {
      const updatedTask = await toggleTaskComplete(userId, taskId, completed);
      setTasks((prev) =>
        prev.map((t) => (t.id === taskId ? updatedTask : t))
      );
      addToast(
        completed ? "Task marked as complete" : "Task marked as incomplete",
        "success"
      );
    } catch (error) {
      if (error instanceof ApiRequestError) {
        addToast(error.detail || "Failed to update task", "error");
      } else {
        addToast("Failed to update task", "error");
      }
    } finally {
      setUpdatingTaskId(null);
    }
  };

  // Handle edit task
  const handleEditTask = async (
    taskId: string,
    title: string,
    description?: string
  ) => {
    if (!userId) return;

    setUpdatingTaskId(taskId);
    try {
      const updatedTask = await updateTask(userId, taskId, {
        title,
        description,
      });
      setTasks((prev) =>
        prev.map((t) => (t.id === taskId ? updatedTask : t))
      );
      addToast("Task updated successfully", "success");
    } catch (error) {
      if (error instanceof ApiRequestError) {
        addToast(error.detail || "Failed to update task", "error");
      } else {
        addToast("Failed to update task", "error");
      }
      throw error;
    } finally {
      setUpdatingTaskId(null);
    }
  };

  // Handle delete task
  const handleDeleteTask = async (taskId: string) => {
    if (!userId) return;

    setIsDeleting(true);
    try {
      await deleteTask(userId, taskId);
      setTasks((prev) => prev.filter((t) => t.id !== taskId));
      addToast("Task deleted successfully", "success");
    } catch (error) {
      if (error instanceof ApiRequestError) {
        addToast(error.detail || "Failed to delete task", "error");
      } else {
        addToast("Failed to delete task", "error");
      }
      throw error;
    } finally {
      setIsDeleting(false);
    }
  };

  // Calculate stats
  const totalTasks = tasks.length;
  const completedTasks = tasks.filter((t) => t.completed).length;
  const pendingTasks = totalTasks - completedTasks;

  // Show loading state
  if (authLoading || !isAuthenticated) {
    return (
      <div className="min-h-screen">
        <div className="mx-auto max-w-3xl px-4 py-8">
          <DashboardSkeleton />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      {/* Top Navigation Bar */}
      <nav className="sticky top-0 z-10 border-b border-indigo-100 bg-white/80 backdrop-blur-md dark:border-indigo-900/50 dark:bg-gray-900/80">
        <div className="mx-auto max-w-3xl px-4 py-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              {/* App Logo */}
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 shadow-lg shadow-indigo-500/25">
                <svg
                  className="h-6 w-6 text-white"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  aria-hidden="true"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
                  />
                </svg>
              </div>
              <div>
                <h1 className="text-lg font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent dark:from-indigo-400 dark:to-purple-400">
                  TaskFlow
                </h1>
                <p className="text-xs text-gray-500 dark:text-gray-400 truncate max-w-[150px] sm:max-w-none">
                  {user?.email}
                </p>
              </div>
            </div>
            <Button
              variant="outline"
              onClick={logout}
              className="gap-2 border-indigo-200 text-indigo-700 hover:bg-indigo-50 hover:border-indigo-300 dark:border-indigo-800 dark:text-indigo-300 dark:hover:bg-indigo-900/50 transition-all duration-200"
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
                  d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"
                />
              </svg>
              <span className="hidden sm:inline">Sign Out</span>
            </Button>
          </div>
        </div>
      </nav>

      <div className="mx-auto max-w-3xl px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
            Welcome back!
          </h2>
          <p className="mt-1 text-gray-600 dark:text-gray-400">
            Here&apos;s an overview of your tasks for today.
          </p>
        </div>

        {/* Stats Cards */}
        <div className="mb-8 grid grid-cols-3 gap-3 sm:gap-4">
          <div className="stat-card p-4 shadow-sm border border-gray-100 dark:border-gray-700 card-hover">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-indigo-100 dark:bg-indigo-900/50">
                <svg className="h-5 w-5 text-indigo-600 dark:text-indigo-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                  Total
                </p>
                <p className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                  {totalTasks}
                </p>
              </div>
            </div>
          </div>
          <div className="stat-card p-4 shadow-sm border border-gray-100 dark:border-gray-700 card-hover">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-amber-100 dark:bg-amber-900/50">
                <svg className="h-5 w-5 text-amber-600 dark:text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                  Pending
                </p>
                <p className="text-2xl font-bold text-amber-600 dark:text-amber-400">
                  {pendingTasks}
                </p>
              </div>
            </div>
          </div>
          <div className="stat-card p-4 shadow-sm border border-gray-100 dark:border-gray-700 card-hover">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-100 dark:bg-emerald-900/50">
                <svg className="h-5 w-5 text-emerald-600 dark:text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                  Done
                </p>
                <p className="text-2xl font-bold text-emerald-600 dark:text-emerald-400">
                  {completedTasks}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Create Task Form */}
        <div className="mb-6">
          <CreateTaskForm
            onSubmit={handleCreateTask}
            isSubmitting={isCreating}
          />
        </div>

        {/* Task List */}
        <TaskList
          tasks={tasks}
          isLoading={isLoadingTasks}
          updatingTaskId={updatingTaskId}
          onToggleComplete={handleToggleComplete}
          onEdit={setEditingTask}
          onDelete={setDeletingTask}
        />

        {/* Edit Task Dialog */}
        <EditTaskDialog
          task={editingTask}
          open={!!editingTask}
          onOpenChange={(open) => !open && setEditingTask(null)}
          onSave={handleEditTask}
          isSubmitting={updatingTaskId === editingTask?.id}
        />

        {/* Delete Task Dialog */}
        <DeleteTaskDialog
          task={deletingTask}
          open={!!deletingTask}
          onOpenChange={(open) => !open && setDeletingTask(null)}
          onConfirm={handleDeleteTask}
          isDeleting={isDeleting}
        />
      </div>
    </div>
  );
}
