import { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

/**
 * ThemeProvider wraps the app and provides palette toggle state.
 * It switches the [data-theme] attribute on <html>, which triggers
 * the CSS variable swap defined in index.css.
 */
export function ThemeProvider({ children }) {
    const [theme, setTheme] = useState(() => {
        // Check localStorage for saved preference
        return localStorage.getItem('loom-theme') || 'warm';
    });

    useEffect(() => {
        // Apply theme to <html> element
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem('loom-theme', theme);
    }, [theme]);

    const toggleTheme = () => {
        setTheme(prev => prev === 'warm' ? 'cool' : 'warm');
    };

    return (
        <ThemeContext.Provider value={{ theme, toggleTheme }}>
            {children}
        </ThemeContext.Provider>
    );
}

export function useTheme() {
    const context = useContext(ThemeContext);
    if (!context) {
        throw new Error('useTheme must be used within a ThemeProvider');
    }
    return context;
}
