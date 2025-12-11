/**
 * Event Handlers for Generator
 * All user interaction handlers
 */

import { toast } from "sonner";
import * as api from './api';
import * as utils from './utils';

/**
 * Create event handlers with access to state setters
 */
export const createHandlers = (state, setState) => {
    const {
        setStep,
        setProjectDescription,
        setQuestions,
        setAnswers,
        setSessionId,
        setGeneratedFiles,
        setSelectedFile,
        setLoading,
        setProgress,
        setShowModelErrorPopup,
        confirm
    } = setState;

    const {
        projectDescription,
        sessionId,
        questions,
        answers,
        generatedFiles,
        selectedModelType,
        selectedLocalServer,
        selectedLocalModel
    } = state;

    /**
     * Reset all state for new chat
     */
    const handleNewChat = () => {
        const initialState = utils.createInitialState();
        setStep(initialState.step);
        setProjectDescription(initialState.projectDescription);
        setQuestions(initialState.questions);
        setAnswers(initialState.answers);
        setSessionId(initialState.sessionId);
        setGeneratedFiles(initialState.generatedFiles);
        setSelectedFile(initialState.selectedFile);
    };

    /**
     * Start project analysis
     */
    const handleStartGeneration = async () => {
        if (!projectDescription.trim()) {
            toast.error("Please describe your project");
            return;
        }

        setLoading(true);
        setProgress(10);

        try {
            const result = await api.analyzeProject(projectDescription);
            setQuestions(result.questions);
            setSessionId(result.sessionId);
            setProgress(100);
            setStep(2);
            toast.success("Analysis complete! Please answer the questions.");
        } catch (error) {
            const errorMsg = error.response?.data?.detail || "Failed to analyze project";
            toast.error(errorMsg);
        } finally {
            setLoading(false);
            setTimeout(() => setProgress(0), 500);
        }
    };

    /**
     * Handle answer field changes
     */
    const handleAnswerChange = (questionId, value) => {
        setAnswers((prev) => ({
            ...prev,
            [questionId]: value,
        }));
    };

    /**
     * Auto-fill answers using AI
     */
    const handleAutoAnswer = async () => {
        setLoading(true);
        try {
            const generatedAnswers = await api.autoAnswerQuestions(
                sessionId,
                projectDescription,
                questions
            );

            setAnswers(generatedAnswers);
            toast.success("Answers auto-filled! Starting code generation...");

            // Automatically proceed to code generation
            setTimeout(() => {
                handleGenerateCode(generatedAnswers);
            }, 1000);
        } catch (error) {
            const errorMsg = error.response?.data?.message || "";
            if (errorMsg.includes('No models available') || errorMsg.includes('enable models')) {
                setShowModelErrorPopup(true);
                toast.error("No LLM models enabled");
            } else {
                toast.error("Failed to auto-fill answers");
            }
            setLoading(false);
        }
    };

    /**
     * Generate code from answers
     */
    const handleGenerateCode = async (providedAnswers = null) => {
        const currentAnswers = providedAnswers || answers;

        // Validate answers
        const validation = utils.validateAnswers(currentAnswers);
        if (!validation.valid) {
            toast.error(validation.message);
            return;
        }

        setLoading(true);
        setProgress(30);
        setStep(3);

        try {
            // Add questions to context for better code generation
            const answersWithQuestions = {
                ...currentAnswers,
                questions: questions.map(q => typeof q === 'object' ? q.question : q)
            };

            const files = await api.generateCode({
                projectDescription,
                answers: answersWithQuestions,
                modelType: selectedModelType,
                serverId: selectedLocalServer,
                modelId: selectedLocalModel
            });

            setProgress(90);
            setGeneratedFiles(files);
            setSelectedFile(files[0]);
            setProgress(100);
            setStep(4);
            toast.success("Code generated successfully!");
        } catch (error) {
            const errorMsg = error.response?.data?.detail || error.message || "Failed to generate code";
            toast.error(errorMsg);
            setStep(2);
        } finally {
            setLoading(false);
            setTimeout(() => setProgress(0), 500);
        }
    };

    /**
     * Download all project files
     */
    const handleDownloadProject = () => {
        const content = utils.createProjectContent(generatedFiles);
        utils.downloadFile(content, "generated-project.md");
        toast.success("Project files downloaded!");
    };

    /**
     * Copy code to clipboard
     */
    const handleCopyCode = async (content) => {
        const success = await utils.copyToClipboard(content);
        if (success) {
            toast.success("Code copied to clipboard!");
        } else {
            toast.error("Failed to copy code");
        }
    };

    /**
     * Reset to start new project
     */
    const handleReset = () => {
        const currentStep = state.step;

        if (currentStep > 1) {
            confirm(
                'Start New Project',
                'Are you sure you want to start a new project? All current progress will be lost.',
                () => {
                    handleNewChat();
                    toast.success('Ready for new project');
                }
            );
        } else {
            handleNewChat();
        }
    };

    return {
        handleNewChat,
        handleStartGeneration,
        handleAnswerChange,
        handleAutoAnswer,
        handleGenerateCode,
        handleDownloadProject,
        handleDownloadAll: handleDownloadProject, // Alias
        handleCopyCode,
        handleReset
    };
};
