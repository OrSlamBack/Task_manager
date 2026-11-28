export interface User {
    id: number;
    username: string;
}

export interface Project {
    id: number;
    name: string;
    description: string | null;
    owner_id: number;
    created_at: string;
}
export interface Task {
    id: number;
    project_id: number;
    title: string;
    description: string | null;
    status: "todo" | "in_progress" | "done";
    priority: "low" | "medium" | "high" | "critical";
    due_date: string | null;
    assignee: User | null;
    creator: User | null;
    created_at: string;
    updated_at: string;
}