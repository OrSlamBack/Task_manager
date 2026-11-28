import client from "./client";
import type { User } from "../types";

export async function getMe(): Promise<User> {
    const response = await client.get<User>("/users/me");
    return response.data;
}

export async function searchUsers(query: string): Promise<User[]> {
    const response = await client.get<User[]>("/users", {
        params: { q: query },
    });
    return response.data;
}