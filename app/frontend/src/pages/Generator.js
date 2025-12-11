import React, { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Sparkles, Loader2, HelpCircle, ArrowLeft, Code, Wand2, AlertCircle } from "lucide-react";
import { useMessageBox } from '@/components/MessageBox';

// Import helper modules
import * as api from '@/helpers/generator/api';
import * as utils from '@/helpers/generator/utils';
import { createHandlers } from '@/helpers/generator/handlers';
import {
    StepIndicator,
    ModelBadge,
    QuestionRenderer,
    FileList,
    CodePreview,
    SuccessHeader,
    ModelErrorPopup,
    ProgressBar
} from '@/helpers/generator/components';

const Generator = () => {
    // State management
    const [step, setStep] = useState(1);
    const [projectDescription, setProjectDescription] = useState("");
    const [questions, setQuestions] = useState([]);
    const [answers, setAnswers] = useState({});
    const [sessionId, setSessionId] = useState(null);
    const [generatedFiles, setGeneratedFiles] = useState([]);
    const [selectedFile, setSelectedFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [localServers, setLocalServers] = useState([]);
    const [selectedModelType, setSelectedModelType] = useState('openrouter');
    const [selectedLocalServer, setSelectedLocalServer] = useState(null);
    const [selectedLocalModel, setSelectedLocalModel] = useState(null);
    const [showModelErrorPopup, setShowModelErrorPopup] = useState(false);
    const { confirm, MessageBox: MessageBoxComponent } = useMessageBox();

    // Create state object for handlers
    const state = {
        step, projectDescription, questions, answers, sessionId,
        generatedFiles, selectedFile, loading, progress,
        selectedModelType, selectedLocalServer, selectedLocalModel
    };

    const setState = {
        setStep, setProjectDescription, setQuestions, setAnswers,
        setSessionId, setGeneratedFiles, setSelectedFile,
        setLoading, setProgress, setShowModelErrorPopup, confirm
    };

    // Create event handlers
    const handlers = createHandlers(state, setState);

    // Load local servers on mount
    useEffect(() => {
        const loadServers = async () => {
            try {
                const servers = await api.loadLocalServers();
                setLocalServers(servers);
            } catch (error) {
                console.error('Failed to load local servers:', error);
            }
        };
        loadServers();
    }, []);

    return (
        <div className="min-h-screen bg-background transition-colors duration-300">
            <div className="container mx-auto px-4 py-8 max-w-6xl">
                {/* Header */}
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-foreground flex items-center space-x-2">
                        <Sparkles className="h-8 w-8 text-blue-600" />
                        <span>VEGA AI Code Generator</span>
                    </h1>
                    <div className="flex items-center gap-3 mt-2">
                        <p className="text-muted-foreground">
                            Describe your project and let AI generate production-ready code
                        </p>
                        <ModelBadge
                            selectedModelType={selectedModelType}
                            selectedLocalModel={selectedLocalModel}
                        />
                    </div>
                </div>

                {/* Progress Bar */}
                <ProgressBar progress={progress} />

                {/* Step Indicator */}
                <StepIndicator step={step} />

                {/* Step 1: Project Description */}
                {step === 1 && (
                    <Card className="bg-card border-border">
                        <CardHeader>
                            <CardTitle className="text-foreground">Describe Your Project</CardTitle>
                            <CardDescription className="text-muted-foreground">
                                Tell us what you want to build. Be as detailed as possible.
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            {/* Model Selection */}
                            <div>
                                <Label htmlFor="model-select">Select AI Model</Label>
                                <select
                                    id="model-select"
                                    value={selectedModelType === 'local' ? `local:${selectedLocalServer}:${selectedLocalModel}` : 'openrouter'}
                                    onChange={(e) => {
                                        const value = e.target.value;
                                        if (value.startsWith('local:')) {
                                            const [, serverId, modelId] = value.split(':');
                                            setSelectedModelType('local');
                                            setSelectedLocalServer(serverId);
                                            setSelectedLocalModel(modelId);
                                        } else {
                                            setSelectedModelType('openrouter');
                                        }
                                    }}
                                    className="mt-2 w-full rounded-md border border-border bg-background px-3 py-2 text-sm"
                                >
                                    <optgroup label="🌐 Cloud Models (OpenRouter)">
                                        <option value="openrouter">OpenRouter (Configured in Settings)</option>
                                    </optgroup>

                                    {localServers.length > 0 && (
                                        <optgroup label="💻 Local Models">
                                            {localServers.map(server => {
                                                const models = server.registeredModels || [];
                                                const enabledModels = models.filter(m => utils.isModelEnabled(m));

                                                return enabledModels.map((model, idx) => {
                                                    const modelId = typeof model === 'string' ? model : model.id;
                                                    return (
                                                        <option key={`${server.id}-${idx}`} value={`local:${server.id}:${modelId}`}>
                                                            {utils.getModelDisplayName(model, server.name)}
                                                        </option>
                                                    );
                                                });
                                            })}
                                        </optgroup>
                                    )}

                                    {localServers.length === 0 && (
                                        <optgroup label="💻 Local Models">
                                            <option disabled>No local servers configured</option>
                                        </optgroup>
                                    )}
                                </select>
                                <p className="text-xs text-muted-foreground mt-1">
                                    {selectedModelType === 'local'
                                        ? '💻 Using local model - Free and private!'
                                        : '🌐 Using OpenRouter - Requires API key in Settings'}
                                </p>
                            </div>

                            {/* Project Description */}
                            <div>
                                <Label htmlFor="description">Project Description</Label>
                                <Textarea
                                    id="description"
                                    value={projectDescription}
                                    onChange={(e) => setProjectDescription(e.target.value)}
                                    placeholder="Example: I want to build a task management web app with user authentication, the ability to create, edit, and delete tasks, and a clean, modern UI..."
                                    className="mt-2 min-h-[200px]"
                                    data-testid="project-description-input"
                                />
                            </div>

                            <Alert>
                                <AlertCircle className="h-4 w-4" />
                                <AlertDescription>
                                    💡 Tip: Include details about features, technology preferences, and any specific requirements
                                </AlertDescription>
                            </Alert>

                            <Button
                                onClick={handlers.handleStartGeneration}
                                disabled={loading || !projectDescription.trim()}
                                className="w-full"
                                size="lg"
                                data-testid="start-generation-button"
                            >
                                {loading ? (
                                    <>
                                        <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                                        Generating Questions...
                                    </>
                                ) : (
                                    <>
                                        <Sparkles className="mr-2 h-5 w-5" />
                                        Start Generation
                                    </>
                                )}
                            </Button>
                        </CardContent>
                    </Card>
                )}

                {/* Step 2: Answer Questions */}
                {step === 2 && (
                    <Card>
                        <CardHeader>
                            <CardTitle className="flex items-center space-x-2">
                                <HelpCircle className="h-5 w-5" />
                                <span>Configure Your Project</span>
                            </CardTitle>
                            <CardDescription>
                                Please answer these questions to help us generate better code
                            </CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-6">
                            {/* Combined Answer Box */}
                            <div className="space-y-3 p-4 bg-muted/30 rounded-lg border border-border">
                                <div className="flex items-start justify-between">
                                    <Label htmlFor="combined-answers" className="text-base font-medium">
                                        💬 Your Requirements
                                    </Label>
                                    <Button
                                        variant="outline"
                                        size="sm"
                                        onClick={handlers.handleAutoAnswer}
                                        disabled={loading}
                                    >
                                        {loading ? (
                                            <>
                                                <Loader2 className="mr-2 h-3 w-3 animate-spin" />
                                                Auto-filling...
                                            </>
                                        ) : (
                                            <>
                                                <Wand2 className="mr-2 h-3 w-3" />
                                                Auto-fill
                                            </>
                                        )}
                                    </Button>
                                </div>
                                <Textarea
                                    id="combined-answers"
                                    value={answers.combined || ""}
                                    onChange={(e) => handlers.handleAnswerChange("combined", e.target.value)}
                                    placeholder="Write your answers here naturally... For example: I want a React app with Material-UI, using TypeScript, with user authentication and a dashboard..."
                                    className="min-h-[150px] bg-background"
                                />
                                <p className="text-xs text-muted-foreground">
                                    ✨ Just describe what you want in plain English. The AI will understand your requirements naturally.
                                </p>
                            </div>

                            {/* Questions for Reference */}
                            <div className="space-y-3">
                                <Label className="text-sm font-medium text-muted-foreground">
                                    📋 Questions to Consider (for reference)
                                </Label>
                                <div className="grid gap-2">
                                    {questions.map((q, idx) => (
                                        <div key={idx} className="flex items-start space-x-2 text-sm p-2 bg-muted/20 rounded">
                                            <span className="text-blue-600 font-medium">{idx + 1}.</span>
                                            <span className="text-muted-foreground">
                                                {typeof q === 'object' ? q.question : q}
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            </div>

                            <div className="flex gap-3">
                                <Button variant="outline" onClick={() => setStep(1)}>
                                    <ArrowLeft className="mr-2 h-4 w-4" />
                                    Back
                                </Button>
                                <Button
                                    onClick={() => handlers.handleGenerateCode()}
                                    disabled={loading || !answers.combined || answers.combined.trim().length < 10}
                                    className="flex-1"
                                >
                                    {loading ? (
                                        <>
                                            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                            Generating...
                                        </>
                                    ) : (
                                        <>
                                            <Code className="mr-2 h-4 w-4" />
                                            Generate Code
                                        </>
                                    )}
                                </Button>
                            </div>
                        </CardContent>
                    </Card>
                )}

                {/* Step 3: Generating */}
                {step === 3 && (
                    <Card className="bg-card">
                        <CardContent className="py-12">
                            <div className="text-center space-y-6">
                                <div className="flex justify-center">
                                    <div className="relative">
                                        <Loader2 className="h-16 w-16 text-blue-600 animate-spin" />
                                        <Sparkles className="h-8 w-8 text-yellow-500 absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2" />
                                    </div>
                                </div>
                                <h3 className="text-2xl font-bold text-foreground">Generating Your Code...</h3>
                                <p className="text-muted-foreground max-w-md mx-auto">
                                    Our AI is crafting production-ready code for your project
                                </p>
                            </div>
                        </CardContent>
                    </Card>
                )}

                {/* Step 4: Results */}
                {step === 4 && generatedFiles.length > 0 && (
                    <div className="space-y-4">
                        <SuccessHeader
                            filesCount={generatedFiles.length}
                            onDownload={handlers.handleDownloadAll}
                            onReset={handlers.handleReset}
                        />

                        {/* Split View */}
                        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                            <FileList
                                files={generatedFiles}
                                selectedFile={selectedFile}
                                onSelect={setSelectedFile}
                            />
                            <CodePreview
                                file={selectedFile}
                                onCopy={handlers.handleCopyCode}
                            />
                        </div>
                    </div>
                )}
            </div>

            {/* Model Error Popup */}
            <ModelErrorPopup
                show={showModelErrorPopup}
                onClose={() => setShowModelErrorPopup(false)}
            />

            {/* Message Box Dialog */}
            <MessageBoxComponent />
        </div>
    );
};

export default Generator;
