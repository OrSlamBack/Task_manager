import client from "./client";
import type { Project } from "../types";
import type { User } from "../types"
export async function getProjects(): Promise<Project[]> {
    const response = await client.get<Project[]>("/projects");
    return response.data;
}

export async function createProject(name: string, description: string): Promise<Project> {
    const response = await client.post<Project>("/projects", {
        name,
        description: description || null, // Пустая строка -> null
    });
    return response.data;
}

export async function deleteProject(projectId: number): Promise<void> {
    await client.delete(`/projects/${projectId}`);
}

export async function getProjectMembers(projectId: number): Promise<User[]> {
    const response = await client.get<User[]>(`/projects/${projectId}/members`);
    return response.data;
}

export async function addProjectMember(projectId: number, userId: number): Promise<void> {
    await client.post(`/projects/${projectId}/members`, { user_id: userId });
}

export async function removeProjectMember(projectId: number, userId: number): Promise<void> {
    await client.delete(`/projects/${projectId}/members/${userId}`);
}