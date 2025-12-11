import { useEffect } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import axios from "axios";
import Header from "@/components/headers";
import Settings from "@/pages/Settings";
import Generator from "@/pages/Generator";
import Models from "@/pages/Models";
import LocalServers from "@/pages/LocalServers";
import Home from "@/pages/Home";
import { Toaster } from "sonner";
import { Sparkles, Settings as SettingsIcon, Server } from "lucide-react";
import { ThemeProvider } from "@/context/ThemeContext";

function App() {
    return (
        <ThemeProvider>
            <div className="App min-h-screen bg-background text-foreground transition-colors duration-300">
                <BrowserRouter>
                    <Header />
                    <Routes>
                        <Route path="/" element={<Home />} />
                        <Route path="/generator" element={<Generator />} />
                        <Route path="/settings" element={<Settings />} />
                        <Route path="/models" element={<Models />} />
                        <Route path="/local-servers" element={<LocalServers />} />
                    </Routes>
                    <Toaster position="bottom-right" richColors />
                </BrowserRouter>
            </div>
        </ThemeProvider>
    );
}

export default App;