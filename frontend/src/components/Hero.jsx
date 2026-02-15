import { ArrowRight } from 'lucide-react';
import './Hero.css';

export default function Hero() {
    return (
        <section className="hero theme-transition">
            <div className="hero-image-wrapper">
                <div className="hero-overlay" />

                <div className="hero-content container">
                    {/* Oversized Oswald headline */}
                    <div className="hero-text">
                        <span className="hero-eyebrow">Spring/Summer 2026</span>
                        <h1 className="hero-headline heading">
                            <span className="hero-line">Woven</span>
                            <span className="hero-line">With</span>
                            <span className="hero-line hero-line-accent">
                                <span className="hero-dash">——</span>
                                Intent
                            </span>
                        </h1>
                        <p className="hero-subtitle editorial">
                            Textiles crafted for those who feel the fabric before they see the price.
                        </p>
                        <a href="#collections" className="hero-cta">
                            <span>Explore Collection</span>
                            <ArrowRight size={18} strokeWidth={2} />
                        </a>
                    </div>
                </div>
            </div>
        </section>
    );
}
