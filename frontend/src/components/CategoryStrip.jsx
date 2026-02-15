import { useState, useRef, useEffect } from 'react';
import { ChevronLeft, ChevronRight, Image as ImageIcon } from 'lucide-react';
import { getImageUrl } from '../utils/urlUtils';
import { getApiUrl } from '../utils/api';
import { getDominantColor, isLightColor } from '../utils/colorUtils';
import './CategoryStrip.css';

export default function CategoryStrip() {
    const scrollRef = useRef(null);
    const [categories, setCategories] = useState([]);
    const [canScrollLeft, setCanScrollLeft] = useState(false);
    const [canScrollRight, setCanScrollRight] = useState(true);
    const [dynamicColors, setDynamicColors] = useState({});
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchCategories();
    }, []);

    const fetchCategories = async () => {
        try {
            const res = await fetch(getApiUrl('categories/'));
            if (res.ok) {
                const data = await res.json();
                const cats = Array.isArray(data) ? data : data.results || [];
                setCategories(cats);
                loadColors(cats);
            }
        } catch (error) {
            console.error('Failed to fetch categories', error);
        } finally {
            setLoading(false);
        }
    };

    const loadColors = async (cats) => {
        const newColors = {};

        for (const cat of cats) {
            if (cat.image) {
                try {
                    const imageUrl = getImageUrl(cat.image);
                    const color = await getDominantColor(imageUrl);
                    const isLight = isLightColor(color);
                    newColors[cat.id] = {
                        color,
                        textColor: isLight ? 'var(--color-text)' : '#FFFFFF'
                    };
                } catch (err) {
                    console.error(`Failed to extract color for ${cat.name}`, err);
                }
            } else {
                // Default fallback for no image
                newColors[cat.id] = {
                    color: 'var(--color-surface)',
                    textColor: 'var(--color-text)'
                };
            }
        }

        setDynamicColors(newColors);
    };

    const checkScroll = () => {
        if (!scrollRef.current) return;
        const { scrollLeft, scrollWidth, clientWidth } = scrollRef.current;
        setCanScrollLeft(scrollLeft > 5);
        setCanScrollRight(scrollLeft + clientWidth < scrollWidth - 5);
    };

    const scroll = (direction) => {
        if (!scrollRef.current) return;
        const cardWidth = scrollRef.current.querySelector('.category-card')?.offsetWidth || 260;
        const gap = 16;
        scrollRef.current.scrollBy({
            left: direction === 'left' ? -(cardWidth + gap) * 2 : (cardWidth + gap) * 2,
            behavior: 'smooth',
        });
    };

    if (loading) return null; // Or a skeleton loader
    if (categories.length === 0) return null;

    return (
        <section className="category-strip theme-transition">
            <div className="container">
                <div className="category-strip-header">
                    <div>
                        <span className="category-eyebrow">Browse By</span>
                        <h2 className="heading category-strip-title">Categories</h2>
                    </div>
                    <div className="category-arrows">
                        <button
                            className={`cat-arrow-btn ${!canScrollLeft ? 'disabled' : ''}`}
                            onClick={() => scroll('left')}
                            disabled={!canScrollLeft}
                            aria-label="Scroll categories left"
                        >
                            <ChevronLeft size={20} strokeWidth={1.5} />
                        </button>
                        <button
                            className={`cat-arrow-btn ${!canScrollRight ? 'disabled' : ''}`}
                            onClick={() => scroll('right')}
                            disabled={!canScrollRight}
                            aria-label="Scroll categories right"
                        >
                            <ChevronRight size={20} strokeWidth={1.5} />
                        </button>
                    </div>
                </div>
            </div>

            <div className="category-filmstrip-wrapper">
                <div
                    className="category-filmstrip container-wide"
                    ref={scrollRef}
                    onScroll={checkScroll}
                >
                    {categories.map((cat) => {
                        const style = dynamicColors[cat.id] || {
                            color: 'var(--color-surface)',
                            textColor: 'var(--color-text)'
                        };

                        return (
                            <a
                                key={cat.id}
                                href={`/category/${cat.slug}`}
                                className="category-card"
                                style={{ '--hover-color': style.color, '--hover-text-color': style.textColor }}
                            >
                                <div className="category-card-image">
                                    {cat.image ? (
                                        <img
                                            src={getImageUrl(cat.image)}
                                            alt={cat.name}
                                            className="category-product-img"
                                            loading="lazy"
                                        />
                                    ) : (
                                        <ImageIcon size={48} strokeWidth={1} className="category-icon" />
                                    )}
                                </div>

                                <div className="category-card-label">
                                    <span className="category-card-name heading">{cat.name}</span>
                                    {/* Product count could be added if backend supports it */}
                                </div>
                            </a>
                        );
                    })}
                </div>
            </div>
        </section>
    );
}
