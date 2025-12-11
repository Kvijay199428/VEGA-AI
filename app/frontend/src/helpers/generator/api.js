/**
 * API Module for Generator
 * Handles all backend communication for the code generation workflow
 */

import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

/**
 * Load all available local servers
 */
export const loadLocalServers = async () => {
    try {
        const response = await fetch(`${BACKEND_URL}/api/local-servers`);
        const data = await response.json();
        if (data.success) {
            return data.servers;
        }
        return [];
    } catch (error) {
        console.error('Failed to load local servers:', error);
        throw error;
    }
};

/**
 * Analyze project description and generate questions
 */
export const analyzeProject = async (projectDescription) => {
    try {
        const response = await axios.post(`${API}/ai/analyze-project`, {
            project_description: projectDescription,
        });
        return {
            questions: response.data.questions,
            sessionId: response.data.session_id
        };
    } catch (error) {
        console.error("Error analyzing project:", error);
        throw error;
    }
};

/**
 * Auto-fill answers using AI
 */
export const autoAnswerQuestions = async (sessionId, projectDescription, questions) => {
    try {
        const response = await axios.post(`${API}/ai/auto-answer`, {
            session_id: sessionId,
            project_description: projectDescription,
            questions: questions,
        });
        // Backend returns a string, but we need an object with 'combined' key
        return { combined: response.data.answers };
    } catch (error) {
        console.error("Error auto-answering:", error);
        throw error;
    }
};

/**
 * Generate code based on project description and answers
 */
export const generateCode = async (options) => {
    const {
        projectDescription,
        answers,
        modelType,
        serverId,
        modelId
    } = options;

    try {
        // Create a rich context for code generation
        const answersContext = {
            project_type: projectDescription,
            requirements: answers.combined,
            questions: answers.questions?.join('\n') || ''
        };

        let response;

        // Route to appropriate endpoint based on model type
        if (modelType === 'local') {
            if (!serverId || !modelId) {
                throw new Error('Local server and model must be selected');
            }

            response = await axios.post(`${API}/local-generate`, {
                project_description: projectDescription,
                answers: answersContext,
                server_id: serverId,
                model_id: modelId
            });
        } else {
            // Use OpenRouter endpoint
            response = await axios.post(`${API}/ai/generate-code`, {
                project_description: projectDescription,
                answers: answersContext
            });
        }

        return response.data.files;
    } catch (error) {
        console.error("Error generating code:", error);
        throw error;
    }
};

export { BACKEND_URL, API };
