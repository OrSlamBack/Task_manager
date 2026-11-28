import { useEffect, useState, type SubmitEvent } from "react";
import { Link } from "react-router-dom";
import { getProjects, createProject, deleteProject } from "../api/projects";
import type { Project } from "../types";
import { useAuth } from "../context/AuthContext";

export default function ProjectsPage() {
    const [projects, setProjects] = useState<Project[]>([]);
    const [name, setName] = useState("");
    const [description, setDescription] = useState("");
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState("");

    const { logout } = useAuth();

    // Загружаем проекты при открытии страницы
    useEffect(() => {
        loadProjects();
    }, []);

    async function loadProjects() {
        try {
            const data = await getProjects();
            setProjects(data);
        } catch (err) {
            setError("Не удалось загрузить проекты");
        } finally {
            setIsLoading(false);
        }
    }

    async function handleCreate(e: SubmitEvent<HTMLFormElement>) {
        e.preventDefault();
        if (!name.trim()) return;

        try {
            const newProject = await createProject(name, description);
            setProjects([newProject, ...projects]); // Добавляем в начало списка
            setName("");
            setDescription("");
        } catch (err) {
            alert("Ошибка при создании проекта");
        }
    }

    async function handleDeleteProject(e: React.MouseEvent, projectId: number) {
        e.preventDefault(); // Чтобы не переходить по ссылке проекта
        e.stopPropagation(); // Останавливаем всплытие событий

        if (!window.confirm("Удалить проект со всеми задачами?")) return;

        try {
            await deleteProject(projectId);
            setProjects(projects.filter((p) => p.id !== projectId));
        } catch (err) {
            alert("Не удалось удалить проект");
        }
    }

    if (isLoading) return <div>Загрузка...</div>;

    return (
        <div style={{ padding: "20px", maxWidth: "800px", margin: "0 auto" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h1>Мои проекты</h1>
                <div>
                    <Link to="/tasks" style={{ marginRight: "15px" }}>Мои задачи</Link>
                    <button onClick={logout}>Выйти</button>
                </div>
            </div>

            {error && <div style={{ color: "red" }}>{error}</div>}

            {/* Форма создания */}
            <div style={{ background: "#f4f4f4", padding: "15px", margin: "20px 0", borderRadius: "8px" }}>
                <h3>Создать новый проект</h3>
                <form onSubmit={handleCreate} style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                    <input
                        placeholder="Название проекта"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        required
                        style={{ padding: "8px", flex: "1" }}
                    />
                    <input
                        placeholder="Описание (необязательно)"
                        value={description}
                        onChange={(e) => setDescription(e.target.value)}
                        style={{ padding: "8px", flex: "2" }}
                    />
                    <button type="submit" style={{ padding: "8px 16px" }}>Создать</button>
                </form>
            </div>

            {/* Список проектов */}
            <div style={{ display: "grid", gap: "10px" }}>
                {projects.length === 0 ? (
                    <p>У вас пока нет проектов. Создайте первый!</p>
                ) : (
                    projects.map((p) => (
                        <div key={p.id} style={{ position: "relative" }}>
                            <Link
                                to={`/projects/${p.id}`}
                                style={{ display: "block", padding: "15px", border: "1px solid #ddd", borderRadius: "8px", textDecoration: "none", color: "black" }}
                            >
                                <h3 style={{ margin: "0 0 5px 0" }}>{p.name}</h3>
                                <p style={{ margin: 0, color: "#666" }}>{p.description || "Без описания"}</p>
                            </Link>

                            {/* Кнопка удаления поверх ссылки */}
                            <button
                                onClick={(e) => handleDeleteProject(e, p.id)}
                                style={{ position: "absolute", top: "15px", right: "15px", background: "none", border: "none", color: "red", cursor: "pointer", fontSize: "1.2em" }}
                                title="Удалить проект"
                            >
                                ×
                            </button>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}