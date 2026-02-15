import { useState, useEffect } from 'react';
import { Plus, Edit2, Trash2, Search, X, Image as ImageIcon } from 'lucide-react';
import { getImageUrl } from '../../utils/urlUtils';
import { getApiUrl } from '../../utils/api';
import './ProductManager.css'; // Reusing efficient styles from ProductManager
import './Sidebar.css';

export default function CategoryManager() {
    const [categories, setCategories] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [isEditing, setIsEditing] = useState(false);
    const [currentCategory, setCurrentCategory] = useState(null);
    const [formData, setFormData] = useState({ name: '', description: '', image: null });
    const [previewUrl, setPreviewUrl] = useState(null);

    // const apiBase = '/api'; // Removed in favor of utility

    useEffect(() => {
        fetchCategories();
    }, []);

    const fetchCategories = async () => {
        setLoading(true);
        try {
            const res = await fetch(getApiUrl('categories/'));
            const data = await res.json();
            setCategories(Array.isArray(data) ? data : data.results || []);
        } catch (error) {
            console.error('Error fetching categories:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleEditClick = (category) => {
        setCurrentCategory(category);
        setFormData({
            name: category.name,
            description: category.description || '',
            image: null // Reset image input on edit
        });
        setPreviewUrl(getImageUrl(category.image));
        setIsEditing(true);
    };

    const handleAddClick = () => {
        setCurrentCategory(null);
        setFormData({ name: '', description: '', image: null });
        setPreviewUrl(null);
        setIsEditing(true);
    };

    const handleInputChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleImageChange = (e) => {
        const file = e.target.files[0];
        if (file) {
            setFormData(prev => ({ ...prev, image: file }));
            setPreviewUrl(URL.createObjectURL(file));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        const data = new FormData();
        data.append('name', formData.name);
        data.append('description', formData.description);
        if (formData.image) {
            data.append('image', formData.image);
        }

        const url = currentCategory
            ? getApiUrl(`categories/${currentCategory.slug}/`)
            : getApiUrl('categories/');

        const method = currentCategory ? 'PATCH' : 'POST';

        const token = localStorage.getItem('access_token');

        try {
            const res = await fetch(url, {
                method,
                headers: {
                    'Authorization': `Bearer ${token}`
                },
                body: data
            });

            if (!res.ok) {
                const errorData = await res.json();
                console.error('API Error:', errorData);
                throw new Error(JSON.stringify(errorData));
            }

            await fetchCategories();
            setIsEditing(false);
            setCurrentCategory(null);
        } catch (error) {
            alert(error.message);
        }
    };

    const handleDelete = async (slug) => {
        if (!confirm('Are you sure? Deleting a category usually deletes all products inside it!')) return;

        const token = localStorage.getItem('access_token');
        try {
            const res = await fetch(getApiUrl(`categories/${slug}/`), {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if (res.ok) {
                setCategories(prev => prev.filter(c => c.slug !== slug));
            }
        } catch (error) {
            console.error('Delete failed:', error);
        }
    };

    const filteredCategories = categories.filter(c =>
        c.name.toLowerCase().includes(searchTerm.toLowerCase())
    );

    if (isEditing) {
        return (
            <div className="product-form-container">
                <div className="product-form-card">
                    <h2>{currentCategory ? 'Edit Category' : 'New Category'}</h2>
                    <form onSubmit={handleSubmit}>
                        <div className="form-group">
                            <label>Name</label>
                            <input
                                type="text"
                                name="name"
                                value={formData.name}
                                onChange={handleInputChange}
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label>Description</label>
                            <textarea
                                name="description"
                                value={formData.description}
                                onChange={handleInputChange}
                                rows="3"
                            />
                        </div>

                        <div className="form-group">
                            <label>Image</label>
                            <div className="image-upload-preview">
                                {previewUrl ? (
                                    <img src={previewUrl} alt="Preview" className="preview-img" />
                                ) : (
                                    <div className="placeholder-preview">
                                        <ImageIcon size={40} />
                                    </div>
                                )}
                                <input type="file" onChange={handleImageChange} accept="image/*" />
                            </div>
                        </div>

                        <div className="form-actions">
                            <button type="button" className="btn-secondary" onClick={() => setIsEditing(false)}>
                                Cancel
                            </button>
                            <button type="submit" className="btn-primary">
                                Save Category
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        );
    }

    return (
        <div className="product-manager">
            <div className="pm-header">
                <div className="search-bar">
                    <Search size={20} />
                    <input
                        type="text"
                        placeholder="Search categories..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                    />
                </div>
                <button className="btn-primary" onClick={handleAddClick}>
                    <Plus size={20} /> Add Category
                </button>
            </div>

            <table className="pm-table">
                <thead>
                    <tr>
                        <th>Image</th>
                        <th>Name</th>
                        <th>Slug</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {loading ? (
                        <tr><td colSpan="4" className="text-center">Loading...</td></tr>
                    ) : filteredCategories.map(cat => (
                        <tr key={cat.id}>
                            <td>
                                {cat.image ? (
                                    <img src={getImageUrl(cat.image)} alt={cat.name} className="pm-thumb" />
                                ) : (
                                    <div className="pm-thumb-placeholder" />
                                )}
                            </td>
                            <td>
                                <div className="pm-name">{cat.name}</div>
                                <div className="pm-cat">{cat.description?.substring(0, 30)}...</div>
                            </td>
                            <td>{cat.slug}</td>
                            <td>
                                <div className="actions">
                                    <button className="btn-icon" onClick={() => handleEditClick(cat)}>
                                        <Edit2 size={18} />
                                    </button>
                                    <button className="btn-icon danger" onClick={() => handleDelete(cat.slug)}>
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
