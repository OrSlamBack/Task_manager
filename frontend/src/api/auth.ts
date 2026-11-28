import client from "./client";
import type { User } from "../types";

export async function login(username: string, password: string): Promise<string> {
    const form = new URLSearchParams();
    form.append("username", username);
    form.append("password", password);

    const response = await client.post<{ access_token: string }>("/auth/login", form, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });

    return response.data.access_token;
}

export async function register(username: string, password: string): Promise<User> {
    const response = await client.post<User>("/auth/register", {
        username,
        password,
    });
    return response.data;
}