import { useTheme } from '../context/ThemeContext';
import { Sun, Moon } from 'lucide-react';
import './ThemeToggle.css';

export default function ThemeToggle() {
    const { theme, toggleTheme } = useTheme();

    return (
        <button
            className="theme-toggle"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === 'warm' ? 'cool lilac' : 'warm beige'} palette`}
            title={theme === 'warm' ? 'Switch to Cool Lilac' : 'Switch to Warm Beige'}
        >
            <span className={`toggle-track ${theme}`}>
                <span className="toggle-thumb">
                    {theme === 'warm' ? <Sun size={14} /> : <Moon size={14} />}
                </span>
            </span>
            <span className="toggle-label">
                {theme === 'warm' ? 'Warm' : 'Cool'}
            </span>
        </button>
    );
}
