export type TaskStatus = 'todo' | 'in_progress' | 'review' | 'done' | 'cancelled';
export type Priority = 'low' | 'medium' | 'high' | 'critical';

export interface Task {
  id: string;
  title: string;
  description: string;
  status: TaskStatus;
  priority: Priority;
  assignee_id?: string;
  project_id?: string;
  tags: string[];
  created_at: string;
  due_date?: string;
  estimated_hours?: number;
}

export interface User {
  id: string;
  username: string;
  email: string;
  full_name: string;
  is_active: boolean;
}

export interface Project {
  id: string;
  name: string;
  description: string;
  owner_id: string;
  member_ids: string[];
  task_ids: string[];
  is_active: boolean;
}
