"use client";

import * as React from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";

interface CreateTaskFormProps {
  onSubmit: (title: string, description?: string) => Promise<void>;
  isSubmitting?: boolean;
}

export function CreateTaskForm({
  onSubmit,
  isSubmitting = false,
}: CreateTaskFormProps) {
  const [isExpanded, setIsExpanded] = React.useState(false);
  const [title, setTitle] = React.useState("");
  const [description, setDescription] = React.useState("");
  const [error, setError] = React.useState<string | null>(null);

  const inputRef = React.useRef<HTMLInputElement>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!title.trim()) {
      setError("Task title is required");
      return;
    }

    setError(null);

    try {
      await onSubmit(title.trim(), description.trim() || undefined);
      // Reset form on success
      setTitle("");
      setDescription("");
      setIsExpanded(false);
    } catch {
      // Error handling is done in the parent component
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    // Submit on Enter (without shift) in the title field
    if (e.key === "Enter" && !e.shiftKey && !isExpanded) {
      e.preventDefault();
      handleSubmit(e as unknown as React.FormEvent);
    }
    // Escape to collapse
    if (e.key === "Escape") {
      setIsExpanded(false);
      inputRef.current?.blur();
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className={cn(
        "rounded-xl border-2 bg-white p-5 transition-all duration-300 shadow-sm",
        "dark:bg-gray-800/80 dark:backdrop-blur-sm",
        isExpanded
          ? "border-indigo-300 ring-4 ring-indigo-100 shadow-lg shadow-indigo-500/10 dark:border-indigo-500 dark:ring-indigo-900/30"
          : "border-dashed border-gray-200 hover:border-indigo-300 hover:bg-indigo-50/30 dark:border-gray-700 dark:hover:border-indigo-700"
      )}
    >
      <div className="space-y-4">
        <div className="flex items-center gap-3">
          {/* Plus icon */}
          <div className={cn(
            "flex h-8 w-8 items-center justify-center rounded-lg transition-all duration-200",
            isExpanded
              ? "bg-gradient-to-br from-indigo-500 to-purple-600 text-white"
              : "bg-gray-100 text-gray-400 dark:bg-gray-700"
          )}>
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
            </svg>
          </div>

          <div className="flex-1">
            <Label htmlFor="task-title" className="sr-only">
              Task title
            </Label>
            <Input
              ref={inputRef}
              id="task-title"
              type="text"
              placeholder="Add a new task..."
              value={title}
              onChange={(e) => {
                setTitle(e.target.value);
                if (error) setError(null);
              }}
              onFocus={() => setIsExpanded(true)}
              onKeyDown={handleKeyDown}
              error={error || undefined}
              disabled={isSubmitting}
              className="border-0 px-0 text-base font-medium placeholder:text-gray-400 focus:ring-0 dark:bg-transparent dark:placeholder:text-gray-500"
              aria-label="New task title"
            />
          </div>
        </div>

        {isExpanded && (
          <div className="animate-in fade-in slide-in-from-top-2 duration-200">
            <div className="ml-11 space-y-4">
              <div className="space-y-2">
                <Label htmlFor="task-description" className="text-xs font-medium text-gray-500 dark:text-gray-400">
                  Description (optional)
                </Label>
                <Textarea
                  id="task-description"
                  placeholder="Add more details about this task..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  onKeyDown={handleKeyDown}
                  disabled={isSubmitting}
                  className="min-h-[80px] resize-none rounded-lg border-gray-200 bg-gray-50/50 focus:border-indigo-300 focus:ring-indigo-200 dark:border-gray-600 dark:bg-gray-900/50 dark:focus:border-indigo-600"
                  aria-label="Task description"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-2">
                <Button
                  type="button"
                  variant="ghost"
                  size="sm"
                  onClick={() => {
                    setIsExpanded(false);
                    setTitle("");
                    setDescription("");
                    setError(null);
                  }}
                  disabled={isSubmitting}
                  className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  size="sm"
                  isLoading={isSubmitting}
                  className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white shadow-md shadow-indigo-500/25 transition-all duration-200"
                >
                  {isSubmitting ? "Adding..." : "Add Task"}
                </Button>
              </div>
            </div>
          </div>
        )}

        {!isExpanded && title && (
          <div className="ml-11 flex justify-end">
            <Button
              type="submit"
              size="sm"
              isLoading={isSubmitting}
              className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white shadow-md shadow-indigo-500/25"
            >
              {isSubmitting ? "Adding..." : "Add Task"}
            </Button>
          </div>
        )}
      </div>
    </form>
  );
}
