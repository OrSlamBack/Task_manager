import { useEffect, useState } from "react";
import { getMyTasks } from "../api/tasks";
import type { Task } from "../types";
import TaskCard from "../components/TaskCard";

export default function TasksPage() {
    const [tasks, setTasks] = useState<Task[]>([]);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        getMyTasks()
            .then(setTasks)
            .catch(() => console.error("Не удалось загрузить задачи"))
            .finally(() => setIsLoading(false));
    }, []);

    if (isLoading) return <div className="text-center mt-10 text-gray-500">Загрузка...</div>;

    return (
        <div className="max-w-4xl mx-auto">
            <h1 className="text-3xl font-bold text-gray-900 mb-6">Мои задачи</h1>

            <div className="space-y-4">
                <h3 className="text-xl font-medium text-gray-700">Назначено на меня ({tasks.length})</h3>
                {tasks.length === 0 ? (
                    <div className="text-center py-10 text-gray-500 bg-white rounded-lg border border-dashed border-gray-300">
                        У вас пока нет активных задач.
                    </div>
                ) : (
                    tasks.map((t) => (
                        <TaskCard
                            key={t.id}
                            task={t}
                            onUpdate={(updatedTask) => {
                                setTasks(tasks.map((old) => old.id === updatedTask.id ? updatedTask : old));
                            }}
                            onDelete={(deletedId) => {
                                setTasks(tasks.filter((task) => task.id !== deletedId));
                            }}
                        />
                    ))
                )}
            </div>
        </div>
    );
}