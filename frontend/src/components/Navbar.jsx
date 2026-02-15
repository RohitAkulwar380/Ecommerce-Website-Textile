import { Search, ShoppingBag, Menu, X } from 'lucide-react';
import { useState } from 'react';
import ThemeToggle from './ThemeToggle';
import './Navbar.css';

const NAV_LINKS = [
    { label: 'New Arrivals', href: '#' },
    { label: 'Collections', href: '#' },
    { label: 'Shirts', href: '#' },
    { label: 'Accessories', href: '#' },
];

export default function Navbar() {
    const [mobileOpen, setMobileOpen] = useState(false);
    const [searchOpen, setSearchOpen] = useState(false);
    const [overlayOpen, setOverlayOpen] = useState(false);
    const [searchQuery, setSearchQuery] = useState('');
    const handleSearchSubmit = (e) => {
        e.preventDefault();
        // TODO: Implement search page navigation
        console.log('Searching for:', searchQuery);
        setSearchOpen(false);
        setOverlayOpen(false);
    };

    return (
        <>
            <nav className="navbar theme-transition">
                <div className="navbar-inner container">
                    {/* Left nav links */}
                    <div className="nav-links desktop-only">
                        {NAV_LINKS.map(link => (
                            <a key={link.label} href={link.href} className="nav-link">
                                {link.label}
                            </a>
                        ))}
                    </div>

                    {/* Mobile menu button */}
                    <button
                        className="mobile-menu-btn mobile-only"
                        onClick={() => setMobileOpen(!mobileOpen)}
                        aria-label="Toggle menu"
                    >
                        {mobileOpen ? <X size={24} /> : <Menu size={24} />}
                    </button>

                    {/* Center logo */}
                    <a href="/" className="nav-logo heading">
                        LOOM
                    </a>

                    {/* Right actions */}
                    <div className="nav-actions">
                        <ThemeToggle />

                        <div className={`nav-search-wrapper ${searchOpen ? 'active' : ''}`}>
                            <button
                                className="nav-icon-btn search-trigger"
                                aria-label="Search"
                                onClick={() => {
                                    if (searchOpen && !searchQuery) {
                                        setSearchOpen(false);
                                    } else if (searchOpen && searchQuery) {
                                        handleSearchSubmit({ preventDefault: () => { } });
                                    } else {
                                        setSearchOpen(true);
                                    }
                                }}
                            >
                                <Search size={20} strokeWidth={1.5} />
                            </button>

                            <input
                                type="text"
                                placeholder="SEARCH"
                                className="nav-search-input"
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                onKeyDown={(e) => {
                                    if (e.key === 'Enter') handleSearchSubmit(e);
                                    if (e.key === 'Escape') {
                                        setSearchOpen(false);
                                        setSearchQuery('');
                                    }
                                }}
                                onBlur={() => {
                                    if (!searchQuery) setSearchOpen(false);
                                }}
                                onDoubleClick={() => setOverlayOpen(true)}
                                title="Double-click for full screen search"
                            />

                            {searchOpen && (
                                <button
                                    className="nav-search-close"
                                    onClick={() => {
                                        setSearchOpen(false);
                                        setSearchQuery('');
                                    }}
                                >
                                    <X size={16} />
                                </button>
                            )}
                        </div>

                        <button className="nav-icon-btn cart-btn" aria-label="Cart">
                            <ShoppingBag size={20} strokeWidth={1.5} />
                            <span className="cart-badge">3</span>
                        </button>
                    </div>
                </div>

                {/* Mobile menu dropdown */}
                {mobileOpen && (
                    <div className="mobile-menu">
                        {NAV_LINKS.map(link => (
                            <a
                                key={link.label}
                                href={link.href}
                                className="mobile-link"
                                onClick={() => setMobileOpen(false)}
                            >
                                {link.label}
                            </a>
                        ))}
                    </div>
                )}
            </nav>

            {/* Search Overlay - Activated on Double Click */}
            <div className={`search-overlay ${overlayOpen ? 'open' : ''}`}>
                <div className="search-container container">
                    <form onSubmit={handleSearchSubmit} className="search-form">
                        <Search className="search-icon" size={24} strokeWidth={1.5} />
                        <input
                            type="text"
                            placeholder="Type to search..."
                            className="search-input heading"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            autoFocus={overlayOpen}
                        />
                        <button
                            type="button"
                            className="search-close-btn"
                            onClick={() => setOverlayOpen(false)}
                            aria-label="Close search"
                        >
                            <X size={24} strokeWidth={1.5} />
                        </button>
                    </form>
                </div>
            </div>
        </>
    );
}
