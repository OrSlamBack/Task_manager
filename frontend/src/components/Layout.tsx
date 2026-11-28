import { Link, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout() {
    const { user, logout } = useAuth();

    return (
        <div>
            <header style={{
                background: "#333",
                color: "white",
                padding: "10px 20px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center"
            }}>
                <div style={{ display: "flex", gap: "20px", alignItems: "center" }}>
                    <Link to="/projects" style={{ color: "white", textDecoration: "none", fontWeight: "bold" }}>
                        Task Manager
                    </Link>
                    <Link to="/projects" style={{ color: "#ccc", textDecoration: "none" }}>Проекты</Link>
                    <Link to="/tasks" style={{ color: "#ccc", textDecoration: "none" }}>Мои задачи</Link>
                </div>
                <div>
                    <span style={{ marginRight: "15px" }}>{user?.username}</span>
                    <button onClick={logout}>Выйти</button>
                </div>
            </header>

            {/* Сюда будут вставляться страницы */}
            <main>
                <Outlet />
            </main>
        </div>
    );
}