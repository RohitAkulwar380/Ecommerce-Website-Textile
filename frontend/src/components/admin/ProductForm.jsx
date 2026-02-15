import { useState, useEffect } from 'react';
import { X, Upload, Save } from 'lucide-react';
import { getImageUrl } from '../../utils/urlUtils';
import './ProductManager.css';

export default function ProductForm({ product, categories, onSave, onCancel }) {
    const [formData, setFormData] = useState({
        name: '',
        description: '',
        price: '',
        stock: '',
        category: '',
        is_active: true,
        is_new_arrival: false,
        is_best_seller: false,
        image: null
    });
    const [preview, setPreview] = useState(null);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        if (product) {
            setFormData({
                name: product.name,
                description: product.description,
                price: product.price,
                stock: product.stock,
                category: product.category, // ID
                is_active: product.is_active,
                is_new_arrival: product.is_new_arrival,
                is_best_seller: product.is_best_seller,
                image: null // Don't preload file object
            });
            setPreview(getImageUrl(product.image));
        }
    }, [product]);

    const handleChange = (e) => {
        const { name, value, type, checked } = e.target;
        setFormData(prev => ({
            ...prev,
            [name]: type === 'checkbox' ? checked : value
        }));
    };

    const handleFileChange = (e) => {
        const file = e.target.files[0];
        if (file) {
            setFormData(prev => ({ ...prev, image: file }));
            setPreview(URL.createObjectURL(file));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);

        const data = new FormData();
        Object.keys(formData).forEach(key => {
            if (key === 'image' && !formData[key]) return; // Skip if no new image
            data.append(key, formData[key]);
        });

        // If editing, might need to handle specific logic?
        // API expects standard form data.

        await onSave(data, product?.slug);
        setLoading(false);
    };

    return (
        <div className="product-form-container">
            <div className="product-form-header">
                <h3>{product ? 'Edit Product' : 'Add New Product'}</h3>
                <button onClick={onCancel} className="btn-icon"><X size={20} /></button>
            </div>

            <form onSubmit={handleSubmit} className="product-form">
                <div className="form-group grid-2">
                    <div>
                        <label>Name</label>
                        <input name="name" value={formData.name} onChange={handleChange} required />
                    </div>
                    <div>
                        <label>Category</label>
                        <select name="category" value={formData.category} onChange={handleChange} required>
                            <option value="">Select Category</option>
                            {categories.map(cat => (
                                <option key={cat.id} value={cat.id}>{cat.name}</option>
                            ))}
                        </select>
                    </div>
                </div>

                <div className="form-group">
                    <label>Description</label>
                    <textarea name="description" value={formData.description} onChange={handleChange} rows={4} />
                </div>

                <div className="form-group grid-2">
                    <div>
                        <label>Price ($)</label>
                        <input type="number" step="0.01" name="price" value={formData.price} onChange={handleChange} required />
                    </div>
                    <div>
                        <label>Stock</label>
                        <input type="number" name="stock" value={formData.stock} onChange={handleChange} required />
                    </div>
                </div>

                <div className="form-group checkboxes">
                    <label className="checkbox-label">
                        <input type="checkbox" name="is_active" checked={formData.is_active} onChange={handleChange} />
                        Active (Visible)
                    </label>
                    <label className="checkbox-label">
                        <input type="checkbox" name="is_new_arrival" checked={formData.is_new_arrival} onChange={handleChange} />
                        New Arrival
                    </label>
                    <label className="checkbox-label">
                        <input type="checkbox" name="is_best_seller" checked={formData.is_best_seller} onChange={handleChange} />
                        Best Seller
                    </label>
                </div>

                <div className="form-group">
                    <label>Product Image</label>
                    <div className="image-upload-wrapper">
                        {preview && (
                            <img src={preview} alt="Preview" className="image-preview" />
                        )}
                        <label className="upload-btn">
                            <Upload size={16} />
                            <span>{preview ? 'Change Image' : 'Upload Image'}</span>
                            <input type="file" onChange={handleFileChange} accept="image/*" hidden />
                        </label>
                    </div>
                </div>

                <div className="form-actions">
                    <button type="button" onClick={onCancel} className="btn-secondary">Cancel</button>
                    <button type="submit" className="btn-primary" disabled={loading}>
                        <Save size={18} />
                        {loading ? 'Saving...' : 'Save Product'}
                    </button>
                </div>
            </form>
        </div>
    );
}
