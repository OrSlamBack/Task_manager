import client from "./client";
import type { Task } from "../types";
// Мы добавим Task в types/index.ts, но пока просто опишем интерфейс здесь
export interface TaskCreateData {
    title: string;
    description?: string | null;
    priority: string;
    due_date?: string | null;
    assignee_id?: number | null;
}

export async function getProjectTasks(projectId: number): Promise<Task[]> {
    const response = await client.get<Task[]>(`/projects/${projectId}/tasks`);
    return response.data;
}

export async function createTask(projectId: number, data: TaskCreateData): Promise<Task> {
    const response = await client.post<Task>(`/projects/${projectId}/tasks`, data);
    return response.data;
}

export async function getMyTasks(): Promise<Task[]> {
    const response = await client.get<Task[]>("/tasks?assignee=me");
    return response.data;
}

export async function updateTask(taskId: number, data: any): Promise<Task> {
    const response = await client.patch<Task>(`/tasks/${taskId}`, data);
    return response.data;
}

export async function deleteTask(taskId: number): Promise<void> {
    await client.delete(`/tasks/${taskId}`);
}