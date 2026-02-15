import { useState, useEffect } from 'react';
import { ArrowRight, ShoppingBag } from 'lucide-react';
import { getImageUrl } from '../utils/urlUtils';
import { getApiUrl } from '../utils/api';
import './FeaturedProducts.css';

export default function FeaturedProducts() {
    const [featuredProducts, setFeaturedProducts] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchProducts = async () => {
            try {
                const res = await fetch(getApiUrl('products/?is_new_arrival=true'));
                const data = await res.json();
                setFeaturedProducts(Array.isArray(data) ? data : data.results || []);
            } catch (error) {
                console.error('Failed to fetch featured products', error);
            } finally {
                setLoading(false);
            }
        };

        fetchProducts();
    }, []);

    // If no featured products, you might want to hide the section or show placeholders
    if (!loading && featuredProducts.length === 0) return null;

    return (
        <section className="featured-section theme-transition">
            <div className="container-wide">
                <div className="section-header">
                    <div>
                        <p className="subheading editorial">Curated specifically for this season</p>
                        <h2 className="section-title heading">NEW ARRIVALS</h2>
                    </div>
                    <a href="/shop" className="view-all-link">
                        <span>View All</span>
                        <ArrowRight size={16} strokeWidth={1.5} />
                    </a>
                </div>

                <div className="product-grid">
                    {featuredProducts.slice(0, 4).map((product) => (
                        <article key={product.slug} className="product-card theme-transition">
                            <div className="product-image">
                                {product.image ? (
                                    <img
                                        src={getImageUrl(product.image)}
                                        alt={product.name}
                                        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                                    />
                                ) : (
                                    <div style={{ width: '100%', height: '100%' }}></div>
                                )}
                                <div className="product-image-overlay">
                                    <button className="quick-add-btn" aria-label="Quick add to bag">
                                        <ShoppingBag size={18} strokeWidth={1.5} />
                                        <span>Quick Add</span>
                                    </button>
                                </div>
                                {product.stock < 5 && product.stock > 0 && (
                                    <span className="stock-badge">Low Stock</span>
                                )}
                            </div>
                            <div className="product-info">
                                <div className="product-meta">
                                    <span className="product-category">{product.category_detail?.name || 'Collection'}</span>
                                    <span className="product-price">${product.price}</span>
                                </div>
                                <h3 className="product-name">{product.name}</h3>
                            </div>
                        </article>
                    ))}
                </div>
            </div>
        </section>
    );
}