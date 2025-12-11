/**
 * Utility Functions for Generator
 * Pure utility functions with no side effects
 */

/**
 * Create downloadable project content from generated files
 */
export const createProjectContent = (generatedFiles) => {
    let content = "# Generated Project Files\n\n";
    generatedFiles.forEach((file) => {
        content += `\n## ${file.path}\n\`\`\`${file.language}\n${file.content}\n\`\`\`\n`;
    });
    return content;
};

/**
 * Validate answers before code generation
 */
export const validateAnswers = (answers) => {
    if (!answers.combined || answers.combined.trim().length < 10) {
        return {
            valid: false,
            message: "Please provide answers to the questions"
        };
    }
    return { valid: true };
};

/**
 * Get display name for a model
 */
export const getModelDisplayName = (model, serverName) => {
    const modelId = typeof model === 'string' ? model : model.id;
    return `${serverName} - ${modelId}`;
};

/**
 * Check if a model is enabled
 */
export const isModelEnabled = (model) => {
    if (typeof model === 'string') return true;
    return model.enabled !== false;
};

/**
 * Download a file to the user's computer
 */
export const downloadFile = (content, filename, mimeType = "text/markdown") => {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
};

/**
 * Copy text to clipboard
 */
export const copyToClipboard = async (text) => {
    try {
        await navigator.clipboard.writeText(text);
        return true;
    } catch (error) {
        console.error('Failed to copy:', error);
        return false;
    }
};

/**
 * Parse questions into a formatted string
 */
export const formatQuestionsForContext = (questions) => {
    return questions.map(q => typeof q === 'object' ? q.question : q).join('\n');
};

/**
 * Initial state factory
 */
export const createInitialState = () => ({
    step: 1,
    projectDescription: "",
    questions: [],
    answers: {},
    sessionId: null,
    generatedFiles: [],
    selectedFile: null,
    loading: false,
    progress: 0,
    selectedModelType: 'openrouter',
    selectedLocalServer: null,
    selectedLocalModel: null,
    showModelErrorPopup: false
});
