import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext();

export const useTheme = () => {
    const context = useContext(ThemeContext);
    if (!context) {
        throw new Error('useTheme must be used within ThemeProvider');
    }
    return context;
};

export const ThemeProvider = ({ children }) => {
    const [theme, setTheme] = useState(() => {
        // Get theme from localStorage or default to 'light'
        const savedTheme = localStorage.getItem('app-theme');
        return savedTheme || 'light';
    });

    useEffect(() => {
        // Save theme to localStorage
        localStorage.setItem('app-theme', theme);

        // Apply theme classes to document
        const root = document.documentElement;
        root.classList.remove('light', 'dark', 'extra-dark');
        root.classList.add(theme);

        // Set data attribute for CSS targeting
        root.setAttribute('data-theme', theme);
    }, [theme]);

    const setLightMode = () => setTheme('light');
    const setDarkMode = () => setTheme('dark');
    const setExtraDarkMode = () => setTheme('extra-dark');

    const cycleTheme = () => {
        const themes = ['light', 'dark', 'extra-dark'];
        const currentIndex = themes.indexOf(theme);
        const nextIndex = (currentIndex + 1) % themes.length;
        setTheme(themes[nextIndex]);
    };

    return (
        <ThemeContext.Provider
            value={{
                theme,
                setTheme,
                setLightMode,
                setDarkMode,
                setExtraDarkMode,
                cycleTheme
            }}
        >
            {children}
        </ThemeContext.Provider>
    );
};
