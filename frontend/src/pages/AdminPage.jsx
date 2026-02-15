import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Navigate } from 'react-router-dom';
import { getApiUrl } from '../utils/api';
import Sidebar from '../components/admin/Sidebar';
import ProductManager from '../components/admin/ProductManager';
import CategoryManager from '../components/admin/CategoryManager';
import { Lock } from 'lucide-react';
import './AdminPage.css';

// Sub-component to route content based on URL
const AdminContent = () => {
    const location = useLocation();

    // Default to products if just /admin
    if (location.pathname === '/admin' || location.pathname === '/admin/') {
        return <Navigate to="/admin/products" replace />;
    }

    if (location.pathname.includes('/categories')) {
        return <CategoryManager />;
    }

    // Default catch-all for admin is ProductManager
    return <ProductManager />;
};

export default function AdminPage() {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [isLoading, setIsLoading] = useState(true);
    const [username, setUsername] = useState('admin');
    const [password, setPassword] = useState('admin123!');
    const [error, setError] = useState('');
    const [loading, setLoginLoading] = useState(false);

    useEffect(() => {
        checkAuth();
    }, []);

    const checkAuth = async () => {
        const token = localStorage.getItem('access_token');
        if (!token) {
            setIsLoading(false);
            return;
        }

        try {
            const res = await fetch(getApiUrl('auth/profile/me/'), {
                headers: { 'Authorization': `Bearer ${token}` }
            });

            if (res.ok) {
                const user = await res.json();
                if (user.is_staff) {
                    setIsAuthenticated(true);
                } else {
                    localStorage.removeItem('access_token');
                }
            } else {
                localStorage.removeItem('access_token');
            }
        } catch (error) {
            console.error('Auth check failed', error);
        } finally {
            setIsLoading(false);
        }
    };

    const handleLogin = async (e) => {
        e.preventDefault();
        setLoginLoading(true);
        setError('');

        try {
            const res = await fetch(getApiUrl('auth/token/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, password })
            });

            if (res.ok) {
                const data = await res.json();
                localStorage.setItem('access_token', data.access);
                localStorage.setItem('refresh_token', data.refresh);
                checkAuth();
            } else {
                setError('Invalid credentials');
            }
        } catch (error) {
            setError('Login failed');
        } finally {
            setLoginLoading(false);
        }
    };

    if (isLoading) return <div className="loading-screen">Loading Admin Panel...</div>;

    if (!isAuthenticated) {
        return (
            <div className="admin-login-container">
                <div className="admin-login-box">
                    <div className="login-header">
                        <Lock size={48} className="login-icon" />
                        <h1>Admin Access</h1>
                        <p>Authorized personnel only</p>
                    </div>

                    {error && <div className="login-error">{error}</div>}

                    <form onSubmit={handleLogin}>
                        <div className="form-group">
                            <label>Username</label>
                            <input
                                type="text"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                autoFocus
                            />
                        </div>
                        <div className="form-group">
                            <label>Password</label>
                            <input
                                type="password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                            />
                        </div>
                        <button type="submit" className="login-btn" disabled={loading}>
                            {loading ? 'Verifying...' : 'Login'}
                        </button>
                    </form>
                </div>
            </div>
        );
    }

    return (
        <div className="admin-layout">
            <Sidebar />
            <main className="admin-content">
                <AdminContent />
            </main>
        </div>
    );
}
