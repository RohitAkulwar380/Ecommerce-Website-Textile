import { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, Check, X, Search, RefreshCw } from 'lucide-react';
import { getImageUrl } from '../../utils/urlUtils';
import { getApiUrl } from '../../utils/api';
import ProductForm from './ProductForm';
import './ProductManager.css';

export default function ProductManager() {
    const [products, setProducts] = useState([]);
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [isEditing, setIsEditing] = useState(false);
    const [currentProduct, setCurrentProduct] = useState(null);

    const apiBase = '/api';
    // Get token from parent or context?
    // Using localStorage directly for simplicity in this swift implementation
    const getAuthHeaders = () => {
        const token = localStorage.getItem('access_token');
        return {
            'Authorization': `Bearer ${token}`,
            // 'Content-Type': 'application/json' (handled by fetch usually, but needed for JSON)
        };
    };

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [prodRes, catRes] = await Promise.all([
                fetch(getApiUrl('products/?limit=1000')), // Get all for admin
                fetch(getApiUrl('categories/'))
            ]);

            const prodData = await prodRes.json();
            const catData = await catRes.json();

            // Handle pagination if needed, but for now assuming list
            setProducts(Array.isArray(prodData) ? prodData : prodData.results || []);
            setCategories(Array.isArray(catData) ? catData : catData.results || []);
        } catch (error) {
            console.error('Error fetching data:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async (formData, slug) => {
        const token = localStorage.getItem('access_token');
        const url = slug
            ? getApiUrl(`products/${slug}/`)
            : getApiUrl('products/');

        const method = slug ? 'PATCH' : 'POST'; // PATCH for partial updates, PUT for full

        try {
            const res = await fetch(url, {
                method,
                headers: {
                    'Authorization': `Bearer ${token}`,
                    // Boundary is handled automatically by browser for FormData
                },
                body: formData
            });

            if (!res.ok) {
                const err = await res.json();
                throw new Error(JSON.stringify(err));
            }

            await fetchData(); // Refresh list
            setIsEditing(false);
            setCurrentProduct(null);
        } catch (error) {
            alert('Failed to save product: ' + error.message);
        }
    };

    const handleDelete = async (slug) => {
        if (!confirm('Are you sure you want to delete this product?')) return;

        try {
            const res = await fetch(getApiUrl(`products/${slug}/`), {
                method: 'DELETE',
                headers: getAuthHeaders()
            });
            if (res.ok) {
                setProducts(prev => prev.filter(p => p.slug !== slug));
            }
        } catch (error) {
            console.error('Delete failed:', error);
        }
    };

    const handleToggle = async (slug, field, currentValue) => {
        // Optimistic update
        setProducts(prev => prev.map(p =>
            p.slug === slug ? { ...p, [field]: !currentValue } : p
        ));

        try {
            const res = await fetch(getApiUrl(`products/${slug}/`), {
                method: 'PATCH',
                headers: {
                    ...getAuthHeaders(),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ [field]: !currentValue })
            });
            if (!res.ok) throw new Error('Failed to update');
        } catch (error) {
            // Revert on failure
            setProducts(prev => prev.map(p =>
                p.slug === slug ? { ...p, [field]: currentValue } : p
            ));
            console.error('Toggle failed:', error);
        }
    };

    const filteredProducts = products.filter(p =>
        p.name.toLowerCase().includes(searchTerm.toLowerCase())
    );

    if (isEditing) {
        return (
            <ProductForm
                product={currentProduct}
                categories={categories}
                onSave={handleSave}
                onCancel={() => { setIsEditing(false); setCurrentProduct(null); }}
            />
        );
    }

    return (
        <div className="product-manager">
            <div className="pm-header">
                <div className="search-bar">
                    <Search size={20} />
                    <input
                        type="text"
                        placeholder="Search products..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                    />
                </div>
                <button className="btn-primary" onClick={() => { setCurrentProduct(null); setIsEditing(true); }}>
                    <Plus size={20} /> Add Product
                </button>
            </div>

            <table className="pm-table">
                <thead>
                    <tr>
                        <th>Image</th>
                        <th>Name</th>
                        <th>Price</th>
                        <th>Stock</th>
                        <th>New</th>
                        <th>Best</th>
                        <th>Active</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {loading ? (
                        <tr><td colSpan="8" className="text-center">Loading...</td></tr>
                    ) : filteredProducts.map(product => (
                        <tr key={product.id} className={!product.is_active ? 'row-inactive' : ''}>
                            <td>
                                {product.image ? (
                                    <img src={getImageUrl(product.image)} alt={product.name} className="pm-thumb" />
                                ) : (
                                    <div className="pm-thumb-placeholder" />
                                )}
                            </td>
                            <td>
                                <div className="pm-name">{product.name}</div>
                                <div className="pm-cat">{product.category_detail?.name}</div>
                            </td>
                            <td>${product.price}</td>
                            <td>
                                <span className={product.stock < 5 ? 'stock-low' : 'stock-ok'}>
                                    {product.stock}
                                </span>
                            </td>
                            <td>
                                <button
                                    className={`toggle-btn ${product.is_new_arrival ? 'on' : 'off'}`}
                                    onClick={() => handleToggle(product.slug, 'is_new_arrival', product.is_new_arrival)}
                                >
                                    {product.is_new_arrival ? <Check size={14} /> : <X size={14} />}
                                </button>
                            </td>
                            <td>
                                <button
                                    className={`toggle-btn ${product.is_best_seller ? 'on' : 'off'}`}
                                    onClick={() => handleToggle(product.slug, 'is_best_seller', product.is_best_seller)}
                                >
                                    {product.is_best_seller ? <Check size={14} /> : <X size={14} />}
                                </button>
                            </td>
                            <td>
                                <span className={`status-badge ${product.is_active ? 'active' : 'inactive'}`}>
                                    {product.is_active ? 'Active' : 'Hidden'}
                                </span>
                            </td>
                            <td>
                                <div className="actions">
                                    <button className="btn-icon" onClick={() => { setCurrentProduct(product); setIsEditing(true); }}>
                                        <Edit2 size={18} />
                                    </button>
                                    <button className="btn-icon danger" onClick={() => handleDelete(product.slug)}>
                                        <Trash2 size={18} />
                                    </button>
                                </div>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}
