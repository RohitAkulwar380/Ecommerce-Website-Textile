import { ArrowRight } from 'lucide-react';
import './Footer.css';

const FOOTER_LINKS = {
    Shop: ['New Arrivals', 'Collections', 'Shirts', 'Accessories', 'Sale'],
    Company: ['About Us', 'Our Story', 'Sustainability', 'Careers'],
    Support: ['Contact Us', 'Shipping & Returns', 'Size Guide', 'FAQ'],
    Legal: ['Privacy Policy', 'Terms of Service', 'Cookie Policy'],
};

export default function Footer() {
    return (
        <footer className="footer theme-transition">
            {/* Newsletter Section */}
            <div className="footer-newsletter">
                <div className="container">
                    <div className="newsletter-inner">
                        <h3 className="newsletter-title editorial">
                            Your wardrobe will love following us
                        </h3>
                        <div className="newsletter-form">
                            <input
                                type="email"
                                placeholder="Enter your email"
                                className="newsletter-input"
                            />
                            <button className="newsletter-btn" aria-label="Subscribe">
                                <ArrowRight size={18} strokeWidth={2} />
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            {/* Links Grid */}
            <div className="footer-links-section">
                <div className="container">
                    <div className="footer-grid">
                        {Object.entries(FOOTER_LINKS).map(([category, links]) => (
                            <div key={category} className="footer-column">
                                <h4 className="footer-column-title">{category}</h4>
                                <ul className="footer-list">
                                    {links.map(link => (
                                        <li key={link}>
                                            <a href="#" className="footer-link">{link}</a>
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* Bottom: Big Logo + Copyright */}
            <div className="footer-bottom">
                <div className="container">
                    <div className="footer-logo heading">LOOM</div>
                    <div className="footer-copyright">
                        <p>© 2026 LOOM. All rights reserved.</p>
                        <p className="footer-tagline">Textiles woven with intent.</p>
                    </div>
                </div>
            </div>
        </footer>
    );
}
