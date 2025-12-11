import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Badge } from "@/components/ui/badge";
import { Wifi, WifiOff, Loader2, X, Check, ChevronRight, ChevronLeft, Plus, Server } from "lucide-react";
import { toast } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

/**
 * CustomServerWizard - Multi-step wizard for registering custom LLM servers
 * Supports: Ollama, LM Studio, LocalAI, vLLM, and custom endpoints
 */
const LocalServerWizard = ({ onClose, onServerAdded, existingServers = [] }) => {
    const [step, setStep] = useState(1);
    const [loading, setLoading] = useState(false);
    const [testStatus, setTestStatus] = useState(null);
    const [detectedModels, setDetectedModels] = useState([]);
    const [registeredModels, setRegisteredModels] = useState([]); // All registered models across servers
    const [selectedModels, setSelectedModels] = useState([]); // Models user selects to register

    const [formData, setFormData] = useState({
        name: '',
        url: '',
        type: '',
        description: ''
    });
    const [showNewServerForm, setShowNewServerForm] = useState(false); // Toggle between server list and new server form

    const serverTypes = [
        { value: 'ollama', label: 'Ollama', port: '11434', docs: 'ollama.ai' },
        { value: 'lm-studio', label: 'LM Studio', port: '1234', docs: 'lmstudio.ai' },
        { value: 'localai', label: 'LocalAI', port: '8080', docs: 'localai.io' },
        { value: 'vllm', label: 'vLLM', port: '8000', docs: 'vllm.ai' },
        { value: 'other', label: 'Other', port: 'custom', docs: '' }
    ];

    const updateFormData = (field, value) => {
        setFormData(prev => ({ ...prev, [field]: value }));
    };

    const handleTypeSelect = (type) => {
        updateFormData('type', type);
        const selectedType = serverTypes.find(t => t.value === type);

        // Auto-fill URL with default port (always, even if URL has value)
        if (selectedType && selectedType.port !== 'custom') {
            updateFormData('url', `http://localhost:${selectedType.port}`);
        } else {
            // Clear URL for custom type
            updateFormData('url', '');
        }

        // Auto-fill name if empty
        if (!formData.name) {
            updateFormData('name', selectedType.label + ' Server');
        }
    };

    const testConnection = async () => {
        if (!formData.url || !formData.type) {
            toast.error('Please fill in Server URL and Type');
            return;
        }

        setLoading(true);
        setTestStatus(null);

        try {
            // Test connection WITHOUT registering server
            const response = await fetch(`${BACKEND_URL}/api/local-servers/test-connection`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    url: formData.url,
                    type: formData.type
                })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                setTestStatus({
                    success: true,
                    message: data.message,
                    responseTime: data.responseTime,
                    modelCount: data.modelCount
                });
                toast.success('✅ Connection successful!');
            } else {
                setTestStatus({
                    success: false,
                    message: data.message || 'Connection failed'
                });
                toast.error('❌ Connection failed');
            }
        } catch (error) {
            setTestStatus({
                success: false,
                message: error.message
            });
            toast.error('Connection error');
        } finally {
            setLoading(false);
        }
    };

    const detectModels = async () => {
        if (!testStatus?.success) {
            toast.error('Please test connection first');
            return;
        }

        setLoading(true);

        try {
            // Detect models WITHOUT requiring server_id
            const response = await fetch(`${BACKEND_URL}/api/local-servers/detect-from-config`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    url: formData.url,
                    type: formData.type
                })
            });

            const data = await response.json();

            if (data.success && data.status === 'success') {
                setDetectedModels(data.models);

                // Get all registered models to show which ones are already registered
                const serversResp = await fetch(`${BACKEND_URL}/api/local-servers`);
                const serversData = await serversResp.json();

                const allRegistered = [];
                if (serversData.success) {
                    serversData.servers.forEach(server => {
                        if (server.registeredModels) {
                            server.registeredModels.forEach(model => {
                                const modelId = typeof model === 'string' ? model : model.id;
                                allRegistered.push({ model_id: modelId });
                            });
                        }
                    });
                }
                setRegisteredModels(allRegistered);

                // Auto-select models that aren't already registered
                const newModels = data.models.filter(model =>
                    !allRegistered.some(reg => reg.model_id === model.id)
                );
                setSelectedModels(newModels.map(m => m.id));

                toast.success(`✅ Found ${data.count} models!`);
                setStep(3);
            } else {
                toast.error(data.message || 'Failed to detect models');
            }
        } catch (error) {
            toast.error('Model detection error');
        } finally {
            setLoading(false);
        }
    };

    const toggleModelSelection = (modelId) => {
        setSelectedModels(prev => {
            if (prev.includes(modelId)) {
                return prev.filter(id => id !== modelId);
            } else {
                return [...prev, modelId];
            }
        });
    };

    const isModelRegistered = (modelId) => {
        return registeredModels.some(reg => reg.model_id === modelId);
    };

    const completeSetup = async () => {
        if (selectedModels.length === 0) {
            toast.error('Please select at least one model to register');
            return;
        }

        setLoading(true);

        try {
            // Step 1: Register the server NOW (not before)
            const serverResponse = await fetch(`${BACKEND_URL}/api/local-servers`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: formData.name,
                    url: formData.url,
                    type: formData.type,
                    description: formData.description
                })
            });

            const serverData = await serverResponse.json();

            if (!serverResponse.ok || !serverData.success) {
                toast.error('Failed to register server');
                setLoading(false);
                return;
            }

            const serverId = serverData.server.id;

            // Step 2: Register selected models
            const modelsResponse = await fetch(`${BACKEND_URL}/api/local-servers/${serverId}/register-models`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ model_ids: selectedModels })
            });

            const modelsData = await modelsResponse.json();

            if (modelsData.success) {
                if (onServerAdded) {
                    await onServerAdded(serverId);
                }
                toast.success(`✅ Registered server with ${selectedModels.length} model(s)!`);
                onClose();
            } else {
                toast.error('Failed to register models');
            }
        } catch (error) {
            toast.error('Setup error: ' + error.message);
        } finally {
            setLoading(false);
        }
    };

    const handleServerSelect = async (server) => {
        // Pre-fill form with selected server data
        setFormData({
            name: server.name + ' (Re-register)',
            url: server.url,
            type: server.type,
            description: server.description || ''
        });
        // Skip to step 2 (test connection)
        setStep(2);
    };

    const renderStep1 = () => (
        <div className="space-y-4">
            {/* Show existing servers if any */}
            {existingServers.length > 0 && !showNewServerForm && (
                <>
                    <div>
                        <h3 className="text-lg font-semibold mb-2">Select Existing Server</h3>
                        <p className="text-sm text-muted-foreground">
                            Choose a server to add more models
                        </p>
                    </div>

                    <div className="grid grid-cols-2 gap-3">
                        {existingServers.map(server => (
                            <button
                                key={server.id}
                                onClick={() => handleServerSelect(server)}
                                className="p-4 rounded-lg border-2 transition-all hover:scale-105 border-border hover:border-blue-500 bg-card text-left"
                            >
                                <div className="font-semibold">{server.name}</div>
                                <div className="text-xs text-muted-foreground mt-1">
                                    {server.type.charAt(0).toUpperCase() + server.type.slice(1)}
                                </div>
                                <div className="text-xs text-muted-foreground font-mono mt-1">
                                    {server.url}
                                </div>
                                {server.registeredModels && server.registeredModels.length > 0 && (
                                    <div className="text-xs text-blue-600 dark:text-blue-400 mt-2">
                                        {server.registeredModels.length} model(s) registered
                                    </div>
                                )}
                            </button>
                        ))}
                    </div>

                    <div className="relative">
                        <div className="absolute inset-0 flex items-center">
                            <span className="w-full border-t border-border" />
                        </div>
                        <div className="relative flex justify-center text-xs uppercase">
                            <span className="bg-background px-2 text-muted-foreground">Or</span>
                        </div>
                    </div>

                    <Button
                        variant="outline"
                        onClick={() => setShowNewServerForm(true)}
                        className="w-full"
                    >
                        <Plus className="h-4 w-4 mr-2" />
                        Add New Server
                    </Button>
                </>
            )}

            {/* Show new server form */}
            {(existingServers.length === 0 || showNewServerForm) && (
                <>
                    {showNewServerForm && (
                        <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => setShowNewServerForm(false)}
                            className="mb-2"
                        >
                            <ChevronLeft className="h-4 w-4 mr-1" />
                            Back to Server List
                        </Button>
                    )}

                    <div>
                        <h3 className="text-lg font-semibold mb-4">Select Server Type</h3>
                        <div className="grid grid-cols-2 gap-3">
                            {serverTypes.map(type => (
                                <button
                                    key={type.value}
                                    onClick={() => handleTypeSelect(type.value)}
                                    className={`p-4 rounded-lg border-2 transition-all hover:scale-105 ${formData.type === type.value
                                        ? 'border-blue-500 bg-card'
                                        : 'border-border hover:border-blue-300'
                                        }`}
                                >
                                    <div className="font-semibold">{type.label}</div>
                                    <div className="text-xs text-muted-foreground mt-1">
                                        {type.port !== 'custom' ? `Port: ${type.port}` : 'Custom port'}
                                    </div>
                                </button>
                            ))}
                        </div>
                    </div>

                    <div className="space-y-3">
                        <div>
                            <Label htmlFor="serverName">Server Name</Label>
                            <Input
                                id="serverName"
                                placeholder="e.g., My Ollama Server"
                                value={formData.name}
                                onChange={(e) => updateFormData('name', e.target.value)}
                            />
                            <p className="text-xs text-muted-foreground mt-1">
                                Give your server a friendly name
                            </p>
                        </div>

                        <div>
                            <Label htmlFor="serverUrl">Server URL</Label>
                            <Input
                                id="serverUrl"
                                placeholder={formData.type ? "Auto-filled based on server type" : "http://localhost:11434"}
                                value={formData.url}
                                onChange={(e) => updateFormData('url', e.target.value)}
                            />
                            <p className="text-xs text-muted-foreground mt-1">
                                {formData.type && formData.type !== 'other'
                                    ? "Default URL filled automatically. You can modify if needed."
                                    : "Enter your custom server URL with port"}
                            </p>
                        </div>

                        <div>
                            <Label htmlFor="serverDesc">Description (optional)</Label>
                            <Input
                                id="serverDesc"
                                placeholder="e.g., Main inference server"
                                value={formData.description}
                                onChange={(e) => updateFormData('description', e.target.value)}
                            />
                        </div>
                    </div>

                    <Button
                        onClick={() => setStep(2)}
                        disabled={!formData.name || !formData.url || !formData.type}
                        className="w-full"
                    >
                        Next: Test Connection <ChevronRight className="ml-2 h-4 w-4" />
                    </Button>
                </>
            )}
        </div>
    );

    const renderStep2 = () => (
        <div className="space-y-4">
            <div>
                <h3 className="text-lg font-semibold mb-2">Test Connection</h3>
                <p className="text-sm text-muted-foreground">
                    Verify that the server is accessible
                </p>
            </div>

            <Card className="bg-muted/50">
                <CardContent className="pt-4">
                    <div className="space-y-2 text-sm">
                        <div className="flex justify-between">
                            <span className="text-muted-foreground">Name:</span>
                            <span className="font-medium">{formData.name}</span>
                        </div>
                        <div className="flex justify-between">
                            <span className="text-muted-foreground">URL:</span>
                            <span className="font-mono text-xs">{formData.url}</span>
                        </div>
                        <div className="flex justify-between">
                            <span className="text-muted-foreground">Type:</span>
                            <span className="font-medium capitalize">{formData.type}</span>
                        </div>
                    </div>
                </CardContent>
            </Card>

            {testStatus && (
                <Card className={testStatus.success ? 'border-green-500 bg-card' : 'border-red-500 bg-card'}>
                    <CardContent className="pt-4">
                        <div className="flex items-start space-x-2">
                            {testStatus.success ? (
                                <Wifi className="h-5 w-5 text-green-600 dark:text-green-400 mt-0.5" />
                            ) : (
                                <WifiOff className="h-5 w-5 text-red-600 dark:text-red-400 mt-0.5" />
                            )}
                            <div className="flex-1">
                                <p className={`text-sm font-medium ${testStatus.success ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'}`}>{testStatus.message}</p>
                                {testStatus.success && (
                                    <div className="text-xs text-muted-foreground mt-1">
                                        Response time: {testStatus.responseTime?.toFixed(2)}s
                                        {testStatus.modelCount > 0 && ` • ${testStatus.modelCount} models available`}
                                    </div>
                                )}
                            </div>
                        </div>
                    </CardContent>
                </Card>
            )}

            <div className="flex space-x-2">
                <Button
                    variant="outline"
                    onClick={() => setStep(1)}
                    className="flex-1"
                >
                    <ChevronLeft className="mr-2 h-4 w-4" /> Back
                </Button>

                {!testStatus?.success && (
                    <Button
                        onClick={testConnection}
                        disabled={loading}
                        className="flex-1"
                    >
                        {loading ? (
                            <>
                                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                Testing...
                            </>
                        ) : (
                            <>
                                <Server className="mr-2 h-4 w-4" />
                                Test Connection
                            </>
                        )}
                    </Button>
                )}

                {testStatus?.success && (
                    <Button
                        onClick={detectModels}
                        disabled={loading}
                        className="flex-1"
                    >
                        {loading ? (
                            <>
                                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                Detecting...
                            </>
                        ) : (
                            <>
                                Next: Detect Models <ChevronRight className="ml-2 h-4 w-4" />
                            </>
                        )}
                    </Button>
                )}
            </div>
        </div>
    );

    const renderStep3 = () => (
        <div className="space-y-4">
            <div>
                <h3 className="text-lg font-semibold mb-2">Select Models to Register</h3>
                <p className="text-sm text-muted-foreground">
                    {detectedModels.length} model(s) detected • {selectedModels.length} selected
                </p>
            </div>

            <div className="max-h-64 overflow-y-auto space-y-2">
                {detectedModels.map((model, index) => {
                    const isRegistered = isModelRegistered(model.id);
                    const isSelected = selectedModels.includes(model.id);

                    return (
                        <Card
                            key={index}
                            className={`${isRegistered ? 'bg-muted/30 opacity-60' : isSelected ? 'border-blue-500 bg-card' : 'bg-muted/50'} ${!isRegistered ? 'cursor-pointer hover:shadow-md transition-shadow' : 'cursor-not-allowed'}`}
                            onClick={() => !isRegistered && toggleModelSelection(model.id)}
                        >
                            <CardContent className="py-3">
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center space-x-3 flex-1">
                                        <input
                                            type="checkbox"
                                            checked={isSelected}
                                            disabled={isRegistered}
                                            onChange={() => toggleModelSelection(model.id)}
                                            className="h-4 w-4 rounded border-gray-300"
                                            onClick={(e) => e.stopPropagation()}
                                        />
                                        <div>
                                            <p className="font-medium">{model.name}</p>
                                            <p className="text-xs text-muted-foreground font-mono">
                                                {model.id}
                                            </p>
                                        </div>
                                    </div>
                                    {isRegistered ? (
                                        <Badge variant="secondary">
                                            Already Registered
                                        </Badge>
                                    ) : isSelected ? (
                                        <Badge variant="default">
                                            <Check className="h-3 w-3 mr-1" />
                                            Selected
                                        </Badge>
                                    ) : null}
                                </div>
                            </CardContent>
                        </Card>
                    );
                })}
            </div>

            {selectedModels.length === 0 && (
                <Card className="border-yellow-500 bg-card">
                    <CardContent className="py-3">
                        <p className="text-sm text-yellow-600 dark:text-yellow-400 font-medium mb-2">
                            ⚠️ All models are already registered
                        </p>
                        <p className="text-xs text-muted-foreground">
                            This server's models have already been registered. You can close this wizard or go back to select a different server.
                        </p>
                    </CardContent>
                </Card>
            )}

            {selectedModels.length > 0 && (
                <Card className="border-blue-500 bg-card">
                    <CardContent className="py-3">
                        <p className="text-sm text-blue-600 dark:text-blue-400">
                            ✅ Ready to register {selectedModels.length} model(s). These will be available in the Generator.
                        </p>
                    </CardContent>
                </Card>
            )}

            <Button
                onClick={selectedModels.length === 0 ? onClose : completeSetup}
                disabled={loading}
                className="w-full"
                variant={selectedModels.length === 0 ? "outline" : "default"}
            >
                {loading ? (
                    <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Registering...
                    </>
                ) : selectedModels.length === 0 ? (
                    <>
                        <X className="mr-2 h-4 w-4" />
                        Close Wizard
                    </>
                ) : (
                    <>
                        <Check className="mr-2 h-4 w-4" />
                        Complete Setup ({selectedModels.length} models)
                    </>
                )}
            </Button>
        </div>
    );

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
            <Card className="w-full max-w-2xl max-h-[90vh] overflow-y-auto">
                <CardHeader>
                    <div className="flex items-center justify-between">
                        <div>
                            <CardTitle>Custom Server Setup</CardTitle>
                            <CardDescription>
                                Step {step} of 3: {step === 1 ? 'Server Configuration' : step === 2 ? 'Connection Test' : 'Model Selection'}
                            </CardDescription>
                        </div>
                        <Button
                            variant="ghost"
                            size="sm"
                            onClick={onClose}
                        >
                            <X className="h-4 w-4" />
                        </Button>
                    </div>

                    {/* Progress Indicator */}
                    <div className="flex items-center space-x-2 mt-4">
                        {[1, 2, 3].map(i => (
                            <div
                                key={i}
                                className={`h-2 flex-1 rounded-full ${i <= step ? 'bg-blue-500' : 'bg-muted'
                                    }`}
                            />
                        ))}
                    </div>
                </CardHeader>

                <CardContent>
                    {step === 1 && renderStep1()}
                    {step === 2 && renderStep2()}
                    {step === 3 && renderStep3()}
                </CardContent>
            </Card>
        </div>
    );
};

export default LocalServerWizard;
