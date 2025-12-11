import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// OpenRouter Settings API
export const settingsApi = {
    // Save OpenRouter API key
    saveOpenRouterKey: async (apiKey) => {
        const response = await axios.post(`${API}/settings/openrouter-key`, {
            api_key: apiKey,
        });
        return response.data;
    },

    // Get OpenRouter API key (masked)
    getOpenRouterKey: async () => {
        const response = await axios.get(`${API}/settings/openrouter-key`);
        return response.data;
    },

    // Delete OpenRouter API key
    deleteOpenRouterKey: async () => {
        const response = await axios.delete(`${API}/settings/openrouter-key`);
        return response.data;
    },

    // Test OpenRouter API key (or test stored key if apiKey is empty/null)
    testOpenRouterKey: async (apiKey) => {
        const requestBody = apiKey ? { api_key: apiKey } : {};
        const response = await axios.post(`${API}/settings/test-openrouter-key`, requestBody);
        return response.data;
    },

    // Test a specific API key by ID
    testSpecificKey: async (keyId) => {
        const response = await axios.post(`${API}/settings/test-openrouter-key/${keyId}`);
        return response.data;
    },

    // Model Preferences
    getModelPreferences: async () => {
        const response = await axios.get(`${API}/settings/model-preferences`);
        return response.data;
    },

    saveModelPreferences: async (enabledModels) => {
        const response = await axios.post(`${API}/settings/model-preferences`, {
            enabled_models: enabledModels,
        });
        return response.data;
    },

    // Model Statistics
    getModelStats: async () => {
        const response = await axios.get(`${API}/settings/model-stats`);
        return response.data;
    },

    // NEW: Multiple API Keys Management
    getAllKeys: async () => {
        const response = await axios.get(`${API}/settings/openrouter-keys`);
        return response.data;
    },

    saveOrUpdateKey: async (apiKey, keyName = null, updateKeyId = null) => {
        const response = await axios.post(`${API}/settings/openrouter-keys/save`, {
            api_key: apiKey,
            key_name: keyName,
            update_key_id: updateKeyId,
        });
        return response.data;
    },

    toggleKey: async (keyId) => {
        const response = await axios.post(`${API}/settings/openrouter-keys/toggle`, {
            key_id: keyId,
        });
        return response.data;
    },

    deleteSpecificKey: async (keyId) => {
        const response = await axios.delete(`${API}/settings/openrouter-keys/${keyId}`);
        return response.data;
    },

    getActiveKey: async () => {
        const response = await axios.get(`${API}/settings/openrouter-keys/active`);
        return response.data;
    },
};

export default API;
