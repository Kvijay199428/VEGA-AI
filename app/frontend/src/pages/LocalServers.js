import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Server, Plus, Trash2, Wifi, WifiOff, RefreshCw, ToggleLeft, ToggleRight, X, Info } from 'lucide-react';
import { toast } from 'sonner';
import LocalServerWizard from '@/components/LocalServerWizard';
import { useMessageBox } from '@/components/MessageBox';

import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const HEALTH_CHECK_INTERVAL = 60000; // 60 seconds

const LocalServers = () => {
    const [servers, setServers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showWizard, setShowWizard] = useState(false);
    const [selectedServer, setSelectedServer] = useState(null);
    const [showModelsPopup, setShowModelsPopup] = useState(false);
    const [serverStatuses, setServerStatuses] = useState({});
    const { confirm, MessageBox: MessageBoxComponent } = useMessageBox();

    // Initial server load
    useEffect(() => {
        loadServers();
    }, []);

    // Health monitoring effect
    useEffect(() => {
        if (servers.length === 0) return;

        // Test all servers immediately on mount/server change
        testAllServers();

        // Set up periodic health checks
        const interval = setInterval(() => {
            testAllServers();
        }, HEALTH_CHECK_INTERVAL);

        return () => clearInterval(interval);
    }, [servers.length]);

    const testAllServers = async () => {
        servers.forEach(server => {
            testServerHealth(server.id, server.name);
        });
    };

    const testServerHealth = async (serverId, serverName) => {
        try {
            const response = await fetch(`${BACKEND_URL}/api/local-servers/${serverId}/test`, {
                method: 'POST'
            });
            const data = await response.json();

            const previousStatus = serverStatuses[serverId]?.status;
            const newStatus = data.status === 'healthy' ? 'healthy' : 'offline';

            // Update server status tracking
            setServerStatuses(prev => ({
                ...prev,
                [serverId]: {
                    status: newStatus,
                    message: data.message,
                    responseTime: data.responseTime,
                    lastChecked: new Date().toISOString(),
                    error: data.error
                }
            }));

            // Show toast notification if status changed
            if (previousStatus && previousStatus !== newStatus) {
                if (newStatus === 'healthy') {
                    toast.success(`${serverName} is back online`);
                } else {
                    toast.error(`${serverName} went offline`);
                }
            }

            // Reload servers to update the UI
            await loadServers();
        } catch (error) {
            setServerStatuses(prev => ({
                ...prev,
                [serverId]: {
                    status: 'offline',
                    message: 'Connection failed',
                    error: error.message,
                    lastChecked: new Date().toISOString()
                }
            }));
        }
    };

    const handleServerAdded = async (serverId) => {
        await loadServers();
        // Immediately test the newly added server
        if (serverId) {
            const newServer = servers.find(s => s.id === serverId);
            if (newServer) {
                await testServerHealth(serverId, newServer.name);
            }
        }
    };
    const loadServers = async () => {
        setLoading(true);
        try {
            const response = await fetch(`${BACKEND_URL}/api/local-servers`);
            const data = await response.json();
            if (data.success) {
                setServers(data.servers);
            }
        } catch (error) {
            toast.error('Failed to load servers');
        } finally {
            setLoading(false);
        }
    };

    const deleteServer = async (serverId, serverName) => {
        confirm(
            'Delete Server',
            `Are you sure you want to delete "${serverName}"? This action cannot be undone.`,
            async () => {
                try {
                    const response = await fetch(`${BACKEND_URL}/api/local-servers/${serverId}`, {
                        method: 'DELETE'
                    });

                    const result = await response.json();

                    if (result.success) {
                        toast.success('Server deleted successfully');
                        loadServers();
                    } else {
                        toast.error(result.message || 'Failed to delete server');
                    }
                } catch (error) {
                    toast.error('Error deleting server');
                }
            }
        );
    };

    const testServer = async (serverId) => {
        try {
            const response = await fetch(`${BACKEND_URL}/api/local-servers/${serverId}/test`, {
                method: 'POST'
            });

            const result = await response.json();

            if (result.status === 'healthy') {
                toast.success(result.message);
            } else {
                toast.error(result.message);
            }

            loadServers();
        } catch (error) {
            toast.error('Connection test failed');
        }
    };

    const toggleModel = async (serverId, modelId, currentlyEnabled) => {
        try {
            const response = await fetch(`${BACKEND_URL}/api/local-servers/${serverId}/toggle-model`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    model_id: modelId,
                    enabled: !currentlyEnabled
                })
            });

            const result = await response.json();

            if (result.success) {
                toast.success(result.message);
                await loadServers();

                // Update selectedServer to reflect changes in popup
                if (selectedServer && selectedServer.id === serverId) {
                    const updatedServers = await fetch(`${BACKEND_URL}/api/local-servers`);
                    const data = await updatedServers.json();
                    if (data.success) {
                        const updated = data.servers.find(s => s.id === serverId);
                        if (updated) {
                            setSelectedServer(updated);
                        }
                    }
                }
            } else {
                toast.error('Failed to toggle model');
            }
        } catch (error) {
            toast.error('Error toggling model');
        }
    };

    return (
        <div className="min-h-screen bg-background p-6">
            <div className="max-w-7xl mx-auto space-y-6">
                {/* Header */}
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-3xl font-bold text-foreground">Custom Servers</h1>
                        <p className="text-muted-foreground mt-2">
                            Connect to your custom LLM servers (Ollama, LM Studio, LocalAI, vLLM, or any OpenAI-compatible API)
                        </p>
                    </div>
                    <Button
                        onClick={() => setShowWizard(true)}
                        size="lg"
                    >
                        <Plus className="h-5 w-5 mr-2" />
                        Add Custom Server
                    </Button>
                </div>

                {/* Info Card */}
                <Card className="border-blue-200 dark:border-blue-800 bg-card">
                    <CardContent className="py-4">
                        <div className="flex items-start space-x-3">
                            <Server className="h-5 w-5 text-blue-600 dark:text-blue-400 mt-0.5" />
                            <div className="flex-1">
                                <p className="text-sm font-medium text-blue-900 dark:text-blue-100">
                                    Connect Your Custom Servers
                                </p>
                                <p className="text-xs text-blue-700 dark:text-blue-300 mt-1">
                                    Connect to LLM servers running locally or remotely. All connected models will be available in the code generator.
                                </p>
                            </div>
                        </div>
                    </CardContent>
                </Card>

                {/* Server List */}
                {loading ? (
                    <Card>
                        <CardContent className="py-12">
                            <div className="flex items-center justify-center">
                                <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
                                <span className="ml-2 text-muted-foreground">Loading servers...</span>
                            </div>
                        </CardContent>
                    </Card>
                ) : servers.length === 0 ? (
                    <Card>
                        <CardContent className="py-12">
                            <div className="text-center">
                                <Server className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                                <h3 className="text-lg font-semibold mb-2">No Custom Servers Connected</h3>
                                <p className="text-muted-foreground mb-4">
                                    Connect your first custom LLM server to get started
                                </p>
                                <Button onClick={() => setShowWizard(true)}>
                                    <Plus className="h-4 w-4 mr-2" />
                                    Add Custom Server
                                </Button>
                            </div>
                        </CardContent>
                    </Card>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                        {servers.map(server => (
                            <Card key={server.id} className="hover:shadow-lg transition-shadow">
                                <CardHeader>
                                    <div className="flex items-start justify-between">
                                        <div className="flex-1">
                                            <CardTitle className="text-lg">{server.name}</CardTitle>
                                            <CardDescription className="mt-1">
                                                {server.type.charAt(0).toUpperCase() + server.type.slice(1)}
                                            </CardDescription>
                                        </div>
                                        {server.status === 'healthy' ? (
                                            <Wifi className="h-5 w-5 text-green-600 dark:text-green-400" />
                                        ) : (
                                            <WifiOff className="h-5 w-5 text-red-600 dark:text-red-400" />
                                        )}
                                    </div>
                                </CardHeader>
                                <CardContent className="space-y-3">
                                    <div>
                                        <p className="text-xs text-muted-foreground">URL</p>
                                        <p className="text-sm font-mono bg-muted px-2 py-1 rounded mt-1">
                                            {server.url}
                                        </p>
                                    </div>

                                    <div className="flex items-center justify-between">
                                        <div className="flex items-center space-x-2">
                                            <Badge variant={server.status === 'healthy' ? 'default' : 'destructive'}>
                                                {server.status === 'healthy' ? '✓ Online' : '✗ Offline'}
                                            </Badge>

                                            {/* Status Info Tooltip */}
                                            <TooltipProvider>
                                                <Tooltip>
                                                    <TooltipTrigger asChild>
                                                        <button className="inline-flex items-center justify-center rounded-sm text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50">
                                                            <Info className="h-4 w-4 text-muted-foreground cursor-help" />
                                                        </button>
                                                    </TooltipTrigger>
                                                    <TooltipContent className="max-w-xs">
                                                        <div className="space-y-1 text-sm">
                                                            {server.status === 'healthy' ? (
                                                                <>
                                                                    <p className="font-semibold text-green-600">✅ Connected</p>
                                                                    {serverStatuses[server.id]?.responseTime && (
                                                                        <p>Response: {serverStatuses[server.id].responseTime}ms</p>
                                                                    )}
                                                                    {serverStatuses[server.id]?.lastChecked && (
                                                                        <p className="text-xs text-muted-foreground">
                                                                            Last checked: {new Date(serverStatuses[server.id].lastChecked).toLocaleTimeString()}
                                                                        </p>
                                                                    )}
                                                                </>
                                                            ) : (
                                                                <>
                                                                    <p className="font-semibold text-red-600">❌ Connection Failed</p>
                                                                    {serverStatuses[server.id]?.error && (
                                                                        <p className="text-red-500">Error: {serverStatuses[server.id].error}</p>
                                                                    )}
                                                                    {serverStatuses[server.id]?.message && (
                                                                        <p>{serverStatuses[server.id].message}</p>
                                                                    )}
                                                                    {serverStatuses[server.id]?.lastChecked && (
                                                                        <p className="text-xs text-muted-foreground">
                                                                            Last attempt: {new Date(serverStatuses[server.id].lastChecked).toLocaleTimeString()}
                                                                        </p>
                                                                    )}
                                                                </>
                                                            )}
                                                        </div>
                                                    </TooltipContent>
                                                </Tooltip>
                                            </TooltipProvider>

                                            {server.registeredModels && server.registeredModels.length > 0 && (
                                                <Badge
                                                    variant="secondary"
                                                    className="cursor-pointer hover:bg-blue-100 dark:hover:bg-blue-900 transition-colors"
                                                    onClick={() => {
                                                        setSelectedServer(server);
                                                        setShowModelsPopup(true);
                                                    }}
                                                >
                                                    {(() => {
                                                        const enabledCount = server.registeredModels.filter(model => {
                                                            const isEnabled = typeof model === 'string' ? true : model.enabled !== false;
                                                            return isEnabled;
                                                        }).length;
                                                        const totalCount = server.registeredModels.length;
                                                        return `${enabledCount} enabled / ${totalCount} total`;
                                                    })()}
                                                </Badge>
                                            )}
                                        </div>
                                    </div>

                                    {server.description && (
                                        <p className="text-xs text-muted-foreground">
                                            {server.description}
                                        </p>
                                    )}

                                    {/* Registered Models */}
                                    {server.registeredModels && server.registeredModels.length > 0 && (
                                        <div className="border-t border-border pt-3 mt-3">
                                            <p className="text-xs font-medium text-muted-foreground mb-2">Registered Models</p>
                                            <div className="space-y-1.5">
                                                {server.registeredModels.map((model, idx) => {
                                                    // Handle both old format (string) and new format (object)
                                                    const modelId = typeof model === 'string' ? model : model.id;
                                                    const isEnabled = typeof model === 'string' ? true : model.enabled !== false;

                                                    return (
                                                        <div key={idx} className="flex items-center justify-between text-xs py-1">
                                                            <span className="font-mono text-muted-foreground truncate flex-1">{modelId}</span>
                                                            <button
                                                                onClick={() => toggleModel(server.id, modelId, isEnabled)}
                                                                className={`ml-2 transition-colors ${isEnabled ? 'text-green-600 hover:text-green-700' : 'text-gray-400 hover:text-gray-500'}`}
                                                                title={isEnabled ? 'Disable model' : 'Enable model'}
                                                            >
                                                                {isEnabled ? <ToggleRight className="h-4 w-4" /> : <ToggleLeft className="h-4 w-4" />}
                                                            </button>
                                                        </div>
                                                    );
                                                })}
                                            </div>
                                        </div>
                                    )}

                                    <div className="flex space-x-2 pt-2">
                                        <Button
                                            variant="outline"
                                            size="sm"
                                            onClick={() => testServer(server.id)}
                                            className="flex-1"
                                        >
                                            <RefreshCw className="h-4 w-4 mr-1" />
                                            Test
                                        </Button>
                                        <Button
                                            variant="destructive"
                                            size="sm"
                                            onClick={() => deleteServer(server.id, server.name)}
                                            className="flex-1"
                                        >
                                            <Trash2 className="h-4 w-4 mr-1" />
                                            Delete
                                        </Button>
                                    </div>
                                </CardContent>
                            </Card>
                        ))}
                    </div>
                )}

                {/* Wizard Modal */}
                {showWizard && (
                    <LocalServerWizard
                        onClose={() => setShowWizard(false)}
                        onServerAdded={handleServerAdded}
                        existingServers={servers}
                    />
                )}

                {/* Models Management Popup */}
                {showModelsPopup && selectedServer && (
                    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
                        <Card className="w-full max-w-2xl max-h-[80vh] overflow-y-auto">
                            <CardHeader>
                                <div className="flex items-center justify-between">
                                    <div>
                                        <CardTitle>Manage Models</CardTitle>
                                        <CardDescription>
                                            {selectedServer.name} - Enable or disable models
                                        </CardDescription>
                                    </div>
                                    <Button
                                        variant="ghost"
                                        size="sm"
                                        onClick={() => setShowModelsPopup(false)}
                                    >
                                        <X className="h-4 w-4" />
                                    </Button>
                                </div>
                            </CardHeader>
                            <CardContent>
                                <div className="space-y-2">
                                    {selectedServer.registeredModels && selectedServer.registeredModels.length > 0 ? (
                                        selectedServer.registeredModels.map((model, idx) => {
                                            const modelId = typeof model === 'string' ? model : model.id;
                                            const isEnabled = typeof model === 'string' ? true : model.enabled !== false;

                                            return (
                                                <div
                                                    key={idx}
                                                    className="flex items-center justify-between p-3 rounded-lg border border-border hover:bg-muted/50 transition-colors"
                                                >
                                                    <div className="flex-1">
                                                        <p className="font-medium text-sm">{modelId}</p>
                                                        <p className="text-xs text-muted-foreground">
                                                            {isEnabled ? 'Enabled' : 'Disabled'}
                                                        </p>
                                                    </div>
                                                    <button
                                                        onClick={() => toggleModel(selectedServer.id, modelId, isEnabled)}
                                                        className={`ml-4 transition-colors ${isEnabled ? 'text-green-600 hover:text-green-700' : 'text-gray-400 hover:text-gray-500'}`}
                                                        title={isEnabled ? 'Disable model' : 'Enable model'}
                                                    >
                                                        {isEnabled ? <ToggleRight className="h-6 w-6" /> : <ToggleLeft className="h-6 w-6" />}
                                                    </button>
                                                </div>
                                            );
                                        })
                                    ) : (
                                        <p className="text-center text-muted-foreground py-8">
                                            No models registered for this server
                                        </p>
                                    )}
                                </div>
                            </CardContent>
                        </Card>
                    </div>
                )}
            </div>

            {/* Message Box Dialog */}
            <MessageBoxComponent />
        </div>
    );
};

export default LocalServers;
