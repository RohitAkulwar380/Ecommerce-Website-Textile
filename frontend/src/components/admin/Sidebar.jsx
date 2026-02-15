import { NavLink, useNavigate } from 'react-router-dom';
import { Package, FolderTree, LogOut, LayoutDashboard } from 'lucide-react';
import ThemeToggle from '../ThemeToggle';
import './Sidebar.css';

export default function Sidebar() {
    const navigate = useNavigate();

    const handleLogout = () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        navigate('/');
    };

    return (
        <aside className="admin-sidebar">
            <div className="sidebar-header">
                <LayoutDashboard size={24} className="sidebar-logo-icon" />
                <h2 className="sidebar-title">Admin Panel</h2>
            </div>

            <nav className="sidebar-nav">
                <NavLink
                    to="/admin/products"
                    className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
                >
                    <Package size={20} />
                    <span>Products</span>
                </NavLink>

                <NavLink
                    to="/admin/categories"
                    className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
                >
                    <FolderTree size={20} />
                    <span>Categories</span>
                </NavLink>
            </nav>

            <div className="sidebar-footer">
                <div style={{ padding: '0 1rem 1rem' }}>
                    <ThemeToggle />
                </div>

                <button className="sidebar-btn logout" onClick={handleLogout}>
                    <LogOut size={20} />
                    <span>Logout</span>
                </button>
            </div>
        </aside>
    );
}
