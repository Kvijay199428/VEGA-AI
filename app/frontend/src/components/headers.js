import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Settings, Home, Sparkles, Boxes, Server, Sun, Moon, MoonStar, Menu, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useTheme } from "@/context/ThemeContext";

const Header = () => {
    const location = useLocation();
    const { theme, setLightMode, setDarkMode, setExtraDarkMode } = useTheme();
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

    const isActive = (path) => location.pathname === path;

    const getThemeIcon = () => {
        switch (theme) {
            case 'light':
                return <Sun className="h-5 w-5" />;
            case 'dark':
                return <Moon className="h-5 w-5" />;
            case 'extra-dark':
                return <MoonStar className="h-5 w-5" />;
            default:
                return <Sun className="h-5 w-5" />;
        }
    };

    const getThemeLabel = () => {
        switch (theme) {
            case 'light':
                return 'Light';
            case 'dark':
                return 'Dark';
            case 'extra-dark':
                return 'Extra Dark';
            default:
                return 'Light';
        }
    };

    const NavItems = ({ mobile = false }) => (
        <>
            <Link to="/" onClick={() => mobile && setMobileMenuOpen(false)}>
                <Button
                    variant={isActive("/") ? "default" : "ghost"}
                    className={`flex items-center space-x-2 ${mobile ? 'w-full justify-start' : ''}`}
                    data-testid="nav-home-button"
                >
                    <Home className="h-4 w-4" />
                    <span>Home</span>
                </Button>
            </Link>

            <Link to="/generator" onClick={() => mobile && setMobileMenuOpen(false)}>
                <Button
                    variant={isActive("/generator") ? "default" : "ghost"}
                    className={`flex items-center space-x-2 ${mobile ? 'w-full justify-start' : ''}`}
                    data-testid="nav-generator-button"
                >
                    <Sparkles className="h-4 w-4" />
                    <span>Generator</span>
                </Button>
            </Link>

            <Link to="/models" onClick={() => mobile && setMobileMenuOpen(false)}>
                <Button
                    variant={isActive("/models") ? "default" : "ghost"}
                    className={`flex items-center space-x-2 ${mobile ? 'w-full justify-start' : ''}`}
                    data-testid="nav-models-button"
                >
                    <Boxes className="h-4 w-4" />
                    <span>Models</span>
                </Button>
            </Link>

            <Link to="/local-servers" onClick={() => mobile && setMobileMenuOpen(false)}>
                <Button
                    variant={isActive("/local-servers") ? "default" : "ghost"}
                    className={`flex items-center space-x-2 ${mobile ? 'w-full justify-start' : ''}`}
                    data-testid="nav-servers-button"
                >
                    <Server className="h-4 w-4" />
                    <span>Custom Servers</span>
                </Button>
            </Link>

            <Link to="/settings" onClick={() => mobile && setMobileMenuOpen(false)}>
                <Button
                    variant={isActive("/settings") ? "default" : "ghost"}
                    className={`flex items-center space-x-2 ${mobile ? 'w-full justify-start' : ''}`}
                    data-testid="nav-settings-button"
                >
                    <Settings className="h-4 w-4" />
                    <span>Settings</span>
                </Button>
            </Link>
        </>
    );

    return (
        <header className="sticky top-0 z-50 border-b bg-background shadow-sm transition-colors duration-300 backdrop-blur supports-[backdrop-filter]:bg-background/95">
            <div className="container mx-auto px-4">
                <div className="flex items-center justify-between h-16">
                    {/* Logo/Brand */}
                    <Link to="/" className="flex items-center space-x-2">
                        <img
                            src="/apple-touch-icon.png"
                            alt="VEGA AI Logo"
                            className="h-8 w-8 rounded"
                        />
                        <span className="text-xl font-semibold text-foreground">
                            VEGA AI
                        </span>
                    </Link>

                    {/* Desktop Navigation */}
                    <nav className="hidden md:flex items-center space-x-2">
                        <NavItems />

                        {/* Theme Toggle Dropdown */}
                        <DropdownMenu>
                            <DropdownMenuTrigger asChild>
                                <Button
                                    variant="outline"
                                    size="icon"
                                    className="relative overflow-hidden transition-all duration-300 hover:scale-110"
                                >
                                    <div className="transform transition-transform duration-300 hover:rotate-12">
                                        {getThemeIcon()}
                                    </div>
                                    <span className="sr-only">Toggle theme</span>
                                </Button>
                            </DropdownMenuTrigger>
                            <DropdownMenuContent align="end" className="w-40">
                                <DropdownMenuItem
                                    onClick={setLightMode}
                                    className={`cursor-pointer ${theme === 'light' ? 'bg-accent' : ''}`}
                                >
                                    <Sun className="h-4 w-4 mr-2" />
                                    <span>Light</span>
                                    {theme === 'light' && <span className="ml-auto">✓</span>}
                                </DropdownMenuItem>
                                <DropdownMenuItem
                                    onClick={setDarkMode}
                                    className={`cursor-pointer ${theme === 'dark' ? 'bg-accent' : ''}`}
                                >
                                    <Moon className="h-4 w-4 mr-2" />
                                    <span>Dark</span>
                                    {theme === 'dark' && <span className="ml-auto">✓</span>}
                                </DropdownMenuItem>
                                <DropdownMenuItem
                                    onClick={setExtraDarkMode}
                                    className={`cursor-pointer ${theme === 'extra-dark' ? 'bg-accent' : ''}`}
                                >
                                    <MoonStar className="h-4 w-4 mr-2" />
                                    <span>Extra Dark</span>
                                    {theme === 'extra-dark' && <span className="ml-auto">✓</span>}
                                </DropdownMenuItem>
                            </DropdownMenuContent>
                        </DropdownMenu>
                    </nav>

                    {/* Mobile Menu Button */}
                    <div className="md:hidden flex items-center space-x-2">
                        {/* Theme Toggle for Mobile */}
                        <DropdownMenu>
                            <DropdownMenuTrigger asChild>
                                <Button
                                    variant="outline"
                                    size="icon"
                                    className="relative overflow-hidden"
                                >
                                    {getThemeIcon()}
                                    <span className="sr-only">Toggle theme</span>
                                </Button>
                            </DropdownMenuTrigger>
                            <DropdownMenuContent align="end" className="w-40">
                                <DropdownMenuItem
                                    onClick={setLightMode}
                                    className={`cursor-pointer ${theme === 'light' ? 'bg-accent' : ''}`}
                                >
                                    <Sun className="h-4 w-4 mr-2" />
                                    <span>Light</span>
                                    {theme === 'light' && <span className="ml-auto">✓</span>}
                                </DropdownMenuItem>
                                <DropdownMenuItem
                                    onClick={setDarkMode}
                                    className={`cursor-pointer ${theme === 'dark' ? 'bg-accent' : ''}`}
                                >
                                    <Moon className="h-4 w-4 mr-2" />
                                    <span>Dark</span>
                                    {theme === 'dark' && <span className="ml-auto">✓</span>}
                                </DropdownMenuItem>
                                <DropdownMenuItem
                                    onClick={setExtraDarkMode}
                                    className={`cursor-pointer ${theme === 'extra-dark' ? 'bg-accent' : ''}`}
                                >
                                    <MoonStar className="h-4 w-4 mr-2" />
                                    <span>Extra Dark</span>
                                    {theme === 'extra-dark' && <span className="ml-auto">✓</span>}
                                </DropdownMenuItem>
                            </DropdownMenuContent>
                        </DropdownMenu>

                        <Button
                            variant="ghost"
                            size="icon"
                            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                            aria-label="Toggle menu"
                        >
                            {mobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
                        </Button>
                    </div>
                </div>

                {/* Mobile Navigation Menu */}
                {mobileMenuOpen && (
                    <nav className="md:hidden pb-4 pt-2 space-y-2 border-t">
                        <NavItems mobile={true} />
                    </nav>
                )}
            </div>
        </header>
    );
};

export default Header;
