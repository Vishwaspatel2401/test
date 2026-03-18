import axios from 'axios';
import { Task, User, Project } from '../types';

const BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000';
const api = axios.create({ baseURL: BASE });

export const getTasks = (params?: Record<string, string>) =>
  api.get<Task[]>('/tasks', { params }).then(r => r.data);

export const getTask = (id: string) =>
  api.get<Task>(`/tasks/${id}`).then(r => r.data);

export const createTask = (data: Partial<Task>) =>
  api.post<Task>('/tasks', data).then(r => r.data);

export const updateTask = (id: string, data: Partial<Task>) =>
  api.patch<Task>(`/tasks/${id}`, data).then(r => r.data);

export const deleteTask = (id: string) =>
  api.delete(`/tasks/${id}`);

export const getUsers = () =>
  api.get<User[]>('/users').then(r => r.data);

export const getProjects = () =>
  api.get<Project[]>('/projects').then(r => r.data);
