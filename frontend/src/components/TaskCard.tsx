import { useState } from "react";
import type { Task, User } from "../types";
import { updateTask, deleteTask } from "../api/tasks";

interface Props {
    task: Task;
    onUpdate: (updated: Task) => void;
    onDelete?: (taskId: number) => void;
    members?: User[];
}

export default function TaskCard({ task, onUpdate, onDelete, members = [] }: Props) {
    const [isUpdating, setIsUpdating] = useState(false);

    async function handleStatusChange(newStatus: string) {
        setIsUpdating(true);
        try {
            const updated = await updateTask(task.id, { status: newStatus as any });
            onUpdate(updated);
        } catch (err) {
            alert("Не удалось обновить статус");
        } finally {
            setIsUpdating(false);
        }
    }

    async function handleAssigneeChange(newAssigneeId: string) {
        setIsUpdating(true);
        try {
            const updated = await updateTask(task.id, {
                assignee_id: newAssigneeId ? Number(newAssigneeId) : null
            });
            onUpdate(updated);
        } catch (err) {
            alert("Не удалось обновить исполнителя");
        } finally {
            setIsUpdating(false);
        }
    }

    async function handleDelete() {
        if (!window.confirm("Вы уверены, что хотите удалить задачу?")) return;

        setIsUpdating(true);
        try {
            await deleteTask(task.id);
            if (onDelete) onDelete(task.id);
        } catch (err) {
            alert("Не удалось удалить задачу");
            setIsUpdating(false);
        }
    }

    // Определяем цвет полоски приоритета
    const priorityColor = {
        critical: "border-l-red-500",
        high: "border-l-orange-500",
        medium: "border-l-blue-500",
        low: "border-l-green-500",
    }[task.priority] || "border-l-gray-300";

    return (
        <div
            className={`bg-white p-4 rounded-lg shadow-sm border border-gray-200 border-l-4 ${priorityColor} flex flex-col md:flex-row justify-between items-start md:items-center gap-4 transition-opacity ${isUpdating ? 'opacity-50' : 'opacity-100'}`}
        >
            <div className="flex-1">
                <h4 className="text-lg font-medium text-gray-900 m-0">{task.title}</h4>
                <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-500">
                    <span className="capitalize">Приоритет: {task.priority}</span>

                    <div className="flex items-center gap-2">
                        <span>Исполнитель:</span>
                        {members.length > 0 ? (
                            <select
                                value={task.assignee?.id || ""}
                                onChange={(e) => handleAssigneeChange(e.target.value)}
                                disabled={isUpdating}
                                className="border border-gray-300 rounded px-2 py-1 text-sm focus:outline-none focus:ring-1 focus:ring-blue-500 bg-gray-50"
                            >
                                <option value="">Без исполнителя</option>
                                {members.map((m) => (
                                    <option key={m.id} value={m.id}>{m.username}</option>
                                ))}
                            </select>
                        ) : (
                            <span className="font-medium text-gray-700">{task.assignee?.username || "—"}</span>
                        )}
                    </div>
                </div>
            </div>

            <div className="flex items-center gap-3 w-full md:w-auto justify-between md:justify-end">
                <select
                    value={task.status}
                    onChange={(e) => handleStatusChange(e.target.value)}
                    disabled={isUpdating}
                    className="border border-gray-300 rounded-md px-3 py-1.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white cursor-pointer"
                >
                    <option value="todo">К выполнению</option>
                    <option value="in_progress">В работе</option>
                    <option value="done">Готово</option>
                </select>

                <button
                    onClick={handleDelete}
                    disabled={isUpdating}
                    className="text-gray-400 hover:text-red-600 transition-colors p-1"
                    title="Удалить задачу"
                >
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                        <path fillRule="evenodd" d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z" clipRule="evenodd" />
                    </svg>
                </button>
            </div>
        </div>
    );
}