import { useEffect, useState, type SubmitEvent } from "react";
import { useParams, Link, useNavigate } from "react-router-dom";
import { getProjectTasks, createTask } from "../api/tasks";
import { getProjectMembers, addProjectMember, removeProjectMember } from "../api/projects";
import { searchUsers } from "../api/users";
import type { Task, User } from "../types";
import client from "../api/client";
import TaskCard from "../components/TaskCard";

export default function ProjectDetailPage() {
    const { id } = useParams<{ id: string }>();
    const projectId = Number(id);
    const navigate = useNavigate();

    const [tasks, setTasks] = useState<Task[]>([]);
    const [projectName, setProjectName] = useState("Загрузка...");
    const [members, setMembers] = useState<User[]>([]);

    const [title, setTitle] = useState("");
    const [priority, setPriority] = useState("medium");
    const [assigneeId, setAssigneeId] = useState<string>("");
    const [isSubmitting, setIsSubmitting] = useState(false);

    const [searchQuery, setSearchQuery] = useState("");
    const [searchResults, setSearchResults] = useState<User[]>([]);
    const [showSearch, setShowSearch] = useState(false);

    useEffect(() => {
        client.get(`/projects/${projectId}`)
            .then((res) => setProjectName(res.data.name))
            .catch(() => {
                alert("Проект не найден или у вас нет доступа");
                navigate("/projects");
            });

        loadTasks();
        getProjectMembers(projectId)
            .then(setMembers)
            .catch((err) => console.error("Ошибка загрузки участников", err));
    }, [projectId]);

    useEffect(() => {
        if (!searchQuery.trim()) {
            setSearchResults([]);
            return;
        }
        const timer = setTimeout(() => {
            searchUsers(searchQuery)
                .then(setSearchResults)
                .catch((err) => console.error("Ошибка поиска", err));
        }, 300);
        return () => clearTimeout(timer);
    }, [searchQuery]);

    async function loadTasks() {
        try {
            const data = await getProjectTasks(projectId);
            setTasks(data);
        } catch (err) {
            console.error(err);
        }
    }

    async function handleCreateTask(e: SubmitEvent<HTMLFormElement>) {
        e.preventDefault();
        if (!title.trim()) return;

        setIsSubmitting(true);
        try {
            const newTask = await createTask(projectId, {
                title,
                priority,
                description: null,
                assignee_id: assigneeId ? Number(assigneeId) : null,
            });
            setTasks([newTask, ...tasks]);
            setTitle("");
            setAssigneeId("");
        } catch (err) {
            alert("Ошибка создания задачи");
        } finally {
            setIsSubmitting(false);
        }
    }

    async function handleAddMember(userId: number) {
        try {
            await addProjectMember(projectId, userId);
            const updatedMembers = await getProjectMembers(projectId);
            setMembers(updatedMembers);
            setSearchQuery("");
            setSearchResults([]);
        } catch (err) {
            alert("Не удалось добавить участника (возможно, он уже в проекте)");
        }
    }

    async function handleRemoveMember(userId: number) {
        if (!window.confirm("Удалить участника из проекта?")) return;
        try {
            await removeProjectMember(projectId, userId);
            const updatedMembers = await getProjectMembers(projectId);
            setMembers(updatedMembers);
        } catch (err) {
            alert("Не удалось удалить участника (возможно, это владелец проекта)");
        }
    }

    return (
        <div className="max-w-4xl mx-auto">
            <Link to="/projects" className="inline-flex items-center text-sm font-medium text-blue-600 hover:text-blue-800 mb-6">
                &larr; Назад к проектам
            </Link>

            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
                <h1 className="text-3xl font-bold text-gray-900">{projectName}</h1>
                <button
                    onClick={() => setShowSearch(!showSearch)}
                    className="inline-flex items-center justify-center bg-white border border-gray-300 hover:bg-gray-50 text-gray-700 px-4 py-2 rounded-md text-sm font-medium transition-colors shadow-sm"
                >
                    {showSearch ? "Закрыть управление" : "Управление участниками"}
                </button>
            </div>

            {/* Панель участников */}
            {showSearch && (
                <div className="bg-blue-50 border border-blue-100 p-6 rounded-lg mb-8 relative">
                    <h4 className="text-lg font-medium text-blue-900 mb-4">Текущие участники</h4>
                    <div className="flex flex-wrap gap-2 mb-6">
                        {members.map(m => (
                            <div key={m.id} className="bg-white px-3 py-1.5 rounded-full border border-gray-200 shadow-sm flex items-center gap-2 text-sm">
                                <span className="font-medium text-gray-700">{m.username}</span>
                                <button
                                    onClick={() => handleRemoveMember(m.id)}
                                    className="text-gray-400 hover:text-red-500 font-bold"
                                    title="Удалить из проекта"
                                >
                                    ×
                                </button>
                            </div>
                        ))}
                    </div>

                    <h4 className="text-lg font-medium text-blue-900 mb-2">Добавить нового</h4>
                    <div className="relative">
                        <input
                            placeholder="Введите логин для поиска..."
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                        />

                        {searchResults.length > 0 && (
                            <div className="absolute top-full left-0 right-0 bg-white border border-gray-200 rounded-md shadow-lg z-10 mt-1 max-h-48 overflow-y-auto">
                                {searchResults.map((u) => (
                                    <div
                                        key={u.id}
                                        onClick={() => handleAddMember(u.id)}
                                        className="px-4 py-3 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-0 transition-colors"
                                    >
                                        {u.username}
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* Форма создания задачи */}
            <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 mb-8">
                <h3 className="text-lg font-medium text-gray-900 mb-4">Новая задача</h3>
                <form onSubmit={handleCreateTask} className="flex flex-col md:flex-row gap-3">
                    <input
                        placeholder="Что нужно сделать?"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                        required
                        className="flex-1 px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
                    />
                    <div className="flex gap-3">
                        <select
                            value={priority}
                            onChange={(e) => setPriority(e.target.value)}
                            className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 outline-none bg-white"
                        >
                            <option value="low">Низкий</option>
                            <option value="medium">Средний</option>
                            <option value="high">Высокий</option>
                            <option value="critical">Критический</option>
                        </select>

                        <select
                            value={assigneeId}
                            onChange={(e) => setAssigneeId(e.target.value)}
                            className="px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 outline-none bg-white"
                        >
                            <option value="">Без исполнителя</option>
                            {members.map((m) => (
                                <option key={m.id} value={m.id}>
                                    {m.username}
                                </option>
                            ))}
                        </select>

                        <button
                            type="submit"
                            disabled={isSubmitting}
                            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-md font-medium transition-colors disabled:opacity-50"
                        >
                            {isSubmitting ? "..." : "Добавить"}
                        </button>
                    </div>
                </form>
            </div>

            {/* Список задач */}
            <div className="space-y-4">
                <h3 className="text-xl font-bold text-gray-900 mb-4">Задачи ({tasks.length})</h3>
                {tasks.length === 0 ? (
                    <div className="text-center py-10 text-gray-500 bg-white rounded-lg border border-dashed border-gray-300">
                        Задач пока нет. Создайте первую!
                    </div>
                ) : (
                    tasks.map((t) => (
                        <TaskCard
                            key={t.id}
                            task={t}
                            members={members}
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