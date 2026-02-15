import { useState, useRef, useEffect } from 'react';
import { ChevronLeft, ChevronRight, ShoppingBag } from 'lucide-react';
import { getImageUrl } from '../utils/urlUtils';
import { getApiUrl } from '../utils/api';
import './BestSellers.css';

export default function BestSellers() {
    const scrollRef = useRef(null);
    const [bestSellers, setBestSellers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [canScrollLeft, setCanScrollLeft] = useState(false);
    const [canScrollRight, setCanScrollRight] = useState(true);

    useEffect(() => {
        const fetchProducts = async () => {
            try {
                const res = await fetch(getApiUrl('products/?is_best_seller=true'));
                const data = await res.json();
                setBestSellers(Array.isArray(data) ? data : data.results || []);
            } catch (error) {
                console.error('Failed to fetch best sellers', error);
            } finally {
                setLoading(false);
            }
        };

        fetchProducts();
    }, []);

    const checkScroll = () => {
        if (!scrollRef.current) return;
        const { scrollLeft, scrollWidth, clientWidth } = scrollRef.current;
        setCanScrollLeft(scrollLeft > 0);
        setCanScrollRight(scrollLeft + clientWidth < scrollWidth - 10);
    };

    const scroll = (direction) => {
        if (!scrollRef.current) return;
        const cardWidth = scrollRef.current.children[0]?.offsetWidth || 280;
        scrollRef.current.scrollBy({
            left: direction === 'left' ? -cardWidth * 2 : cardWidth * 2,
            behavior: 'smooth',
        });
    };

    if (!loading && bestSellers.length === 0) return null;

    return (
        <section className="bestsellers theme-transition">
            <div className="container-wide">
                {/* Header */}
                <div className="bestsellers-header">
                    <div>
                        <span className="bestsellers-eyebrow editorial">Most loved by our community</span>
                        <h2 className="heading bestsellers-title">BEST SELLERS</h2>
                    </div>
                    <div className="bestsellers-arrows">
                        <button
                            className={`arrow-btn ${!canScrollLeft ? 'disabled' : ''}`}
                            onClick={() => scroll('left')}
                            disabled={!canScrollLeft}
                            aria-label="Scroll left"
                        >
                            <ChevronLeft size={20} strokeWidth={1.5} />
                        </button>
                        <button
                            className={`arrow-btn ${!canScrollRight ? 'disabled' : ''}`}
                            onClick={() => scroll('right')}
                            disabled={!canScrollRight}
                            aria-label="Scroll right"
                        >
                            <ChevronRight size={20} strokeWidth={1.5} />
                        </button>
                    </div>
                </div>

                {/* Scrollable track */}
                <div
                    className="bestsellers-track"
                    ref={scrollRef}
                    onScroll={checkScroll}
                >
                    {bestSellers.map(product => (
                        <article key={product.slug} className="bestseller-card theme-transition">
                            <div className="bestseller-image-container">
                                {product.image ? (
                                    <img src={getImageUrl(product.image)} alt={product.name} className="bestseller-image" />
                                ) : (
                                    <div className="bestseller-image-placeholder" style={{ backgroundColor: '#eee', width: '100%', height: '100%' }}></div>
                                )}
                                <div className="bestseller-image-overlay">
                                    <button className="quick-add-btn" aria-label="Quick add to bag">
                                        <ShoppingBag size={18} strokeWidth={1.5} />
                                        <span>Quick Add</span>
                                    </button>
                                </div>
                            </div>
                            <div className="bestseller-info">
                                <h3 className="bestseller-name">{product.name}</h3>
                                <div className="bestseller-cat">{product.category_detail?.name}</div>
                                <span className="bestseller-price">${product.price}</span>
                            </div>
                        </article>
                    ))}
                </div>
            </div>
        </section>
    );
}
