import { useEffect } from "react";
import { Link } from "react-router-dom";
import axios from "axios";
import { Sparkles, Settings as SettingsIcon } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Home = () => {
    const helloWorldApi = async () => {
        try {
            const response = await axios.get(`${API}/`);
            console.log(response.data.message);
        } catch (e) {
            console.error(e, `errored out requesting / api`);
        }
    };

    useEffect(() => {
        helloWorldApi();
    }, []);

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 [html[data-theme='extra-dark']_&]:from-black [html[data-theme='extra-dark']_&]:via-black [html[data-theme='extra-dark']_&]:to-black">
            <div className="container mx-auto px-4 py-16">
                <header className="text-center">
                    <a
                        href="https://emergent.sh"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-block mb-8"
                    >
                        <img
                            src="/apple-touch-icon.png"
                            alt="VEGA AI Logo"
                            className="w-32 h-32 rounded-lg shadow-lg mx-auto hover:scale-105 transition-transform"
                        />
                    </a>
                    <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-4">
                        VEGA AI - Multi-Model Code Generator
                    </h1>
                    <p className="text-xl text-gray-600 dark:text-gray-300 mb-8">
                        Generate production-ready code with multiple AI models from OpenRouter and custom servers
                    </p>

                    {/* CTA Buttons */}
                    <div className="flex justify-center space-x-4 mb-12">
                        <Link to="/generator">
                            <button className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-8 py-3 rounded-lg shadow-lg hover:shadow-xl transition-all flex items-center space-x-2">
                                <Sparkles className="h-5 w-5" />
                                <span>Start Generating</span>
                            </button>
                        </Link>
                        <Link to="/settings">
                            <button className="bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 text-gray-800 dark:text-white font-semibold px-8 py-3 rounded-lg shadow-md hover:shadow-lg transition-all flex items-center space-x-2 border dark:border-gray-700">
                                <SettingsIcon className="h-5 w-5" />
                                <span>Configure API Key</span>
                            </button>
                        </Link>
                    </div>

                    {/* Features */}
                    <div className="grid md:grid-cols-3 gap-6 max-w-5xl mx-auto mb-12">
                        <div className="bg-white dark:bg-gray-800 [html[data-theme='extra-dark']_&]:bg-gray-950 rounded-lg shadow-md p-6 hover:shadow-lg hover:scale-105 transition-all">
                            <div className="text-3xl mb-3">🤖</div>
                            <h3 className="font-bold text-lg mb-2 dark:text-white">Multi-Model Routing</h3>
                            <p className="text-gray-600 dark:text-gray-300 text-sm">
                                Automatically selects the best AI model based on project complexity
                            </p>
                        </div>
                        <div className="bg-white dark:bg-gray-800 [html[data-theme='extra-dark']_&]:bg-gray-950 rounded-lg shadow-md p-6 hover:shadow-lg hover:scale-105 transition-all">
                            <div className="text-3xl mb-3">⚡</div>
                            <h3 className="font-bold text-lg mb-2 dark:text-white">Production Ready</h3>
                            <p className="text-gray-600 dark:text-gray-300 text-sm">
                                Generates complete, working code with best practices
                            </p>
                        </div>
                        <div className="bg-white dark:bg-gray-800 [html[data-theme='extra-dark']_&]:bg-gray-950 rounded-lg shadow-md p-6 hover:shadow-lg hover:scale-105 transition-all">
                            <div className="text-3xl mb-3">🎯</div>
                            <h3 className="font-bold text-lg mb-2 dark:text-white">Smart Questions</h3>
                            <p className="text-gray-600 dark:text-gray-300 text-sm">
                                AI asks clarifying questions to understand your exact needs
                            </p>
                        </div>
                    </div>

                    {/* Getting Started */}
                    <div className="bg-white dark:bg-gray-800 [html[data-theme='extra-dark']_&]:bg-gray-950 rounded-lg shadow-md p-8 max-w-2xl mx-auto">
                        <h2 className="text-2xl font-semibold mb-6 dark:text-white">How It Works</h2>
                        <ol className="text-left space-y-4 text-gray-700 dark:text-gray-300">
                            <li className="flex items-start">
                                <span className="font-bold text-blue-600 mr-3 text-xl">1.</span>
                                <div>
                                    <strong>Setup:</strong> Add your OpenRouter API key in Settings
                                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Get a free key at openrouter.ai</p>
                                </div>
                            </li>
                            <li className="flex items-start">
                                <span className="font-bold text-blue-600 mr-3 text-xl">2.</span>
                                <div>
                                    <strong>Describe:</strong> Tell us what you want to build
                                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Be as detailed as possible</p>
                                </div>
                            </li>
                            <li className="flex items-start">
                                <span className="font-bold text-blue-600 mr-3 text-xl">3.</span>
                                <div>
                                    <strong>Configure:</strong> Answer AI-generated questions
                                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Customize tech stack and features</p>
                                </div>
                            </li>
                            <li className="flex items-start">
                                <span className="font-bold text-blue-600 mr-3 text-xl">4.</span>
                                <div>
                                    <strong>Generate:</strong> Get complete, working code
                                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">Download and start building! 🚀</p>
                                </div>
                            </li>
                        </ol>
                    </div>

                    {/* Available Models */}
                    <div className="mt-12 max-w-3xl mx-auto">
                        <h3 className="text-xl font-semibold mb-4 dark:text-white">Powered by VEGA SOL</h3>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                            <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-3">
                                <div className="font-semibold text-green-800 dark:text-green-300">Llama 3.1 70B</div>
                                <div className="text-green-600 dark:text-green-400 text-xs">Complex Projects</div>
                            </div>
                            <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-3">
                                <div className="font-semibold text-green-800 dark:text-green-300">Llama 3.1 8B</div>
                                <div className="text-green-600 dark:text-green-400 text-xs">Medium Projects</div>
                            </div>
                            <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-3">
                                <div className="font-semibold text-green-800 dark:text-green-300">Llama 3.2 3B</div>
                                <div className="text-green-600 dark:text-green-400 text-xs">Simple Projects</div>
                            </div>
                            <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-3">
                                <div className="font-semibold text-green-800 dark:text-green-300">Gemini Flash</div>
                                <div className="text-green-600 dark:text-green-400 text-xs">Fast Generation</div>
                            </div>
                        </div>
                    </div>
                </header>
            </div>
        </div>
    );
};

export default Home;
