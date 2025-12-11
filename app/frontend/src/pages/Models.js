import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Switch } from "@/components/ui/switch";
import { Badge } from "@/components/ui/badge";
import { AlertCircle, Plus, Trash2, Check, Loader2 } from "lucide-react";
import { getAllFreeModels, getAllPaidModels, TIER_INFO } from "@/config/models";
import { settingsApi } from "@/services/api";
import { toast } from "sonner";

const Models = () => {
    const navigate = useNavigate();
    const [enabledModels, setEnabledModels] = useState([]);
    const [customModels, setCustomModels] = useState([]);
    const [loading, setLoading] = useState(false);
    const [newModelId, setNewModelId] = useState("");
    const [newModelName, setNewModelName] = useState("");

    // Paid models state
    const [paidModelsAutoEnable, setPaidModelsAutoEnable] = useState(false);
    const [savedPaidPreferences, setSavedPaidPreferences] = useState(null);
    const [isAllPaidEnabled, setIsAllPaidEnabled] = useState(false);

    // Free models state - three modes: 'recommended', 'user', 'all'
    const [freeModelsMode, setFreeModelsMode] = useState('user'); // Default to user preferences
    const [savedFreePreferences, setSavedFreePreferences] = useState(null);

    // Custom models state - mode: 'user' or 'all'
    const [customModelsMode, setCustomModelsMode] = useState('user');
    const [savedCustomPreferences, setSavedCustomPreferences] = useState(null);

    // Local server wizard state
    const [showLocalServerWizard, setShowLocalServerWizard] = useState(false);

    useEffect(() => {
        loadModelPreferences();
    }, []);

    // Smart detection: Auto-switch modes when all models are manually enabled
    useEffect(() => {
        if (enabledModels.length > 0) {
            // Paid models detection
            const paidModelIds = getAllPaidModels().map(m => m.id);
            const enabledPaidModels = enabledModels.filter(id =>
                paidModelIds.includes(id)
            );
            if (paidModelIds.length > 0 && enabledPaidModels.length === paidModelIds.length) {
                if (!paidModelsAutoEnable) {
                    setPaidModelsAutoEnable(true);
                    setIsAllPaidEnabled(true);
                }
            }

            // Free models detection
            const freeModelIds = getAllFreeModels().map(m => m.id);
            const enabledFreeModels = enabledModels.filter(id =>
                freeModelIds.includes(id)
            );
            if (freeModelIds.length > 0 && enabledFreeModels.length === freeModelIds.length) {
                if (freeModelsMode !== 'all') {
                    setFreeModelsMode('all');
                }
            }
        }
    }, [enabledModels]);

    const loadModelPreferences = async () => {
        setLoading(true);
        try {
            const data = await settingsApi.getModelPreferences();
            setEnabledModels(data.enabled_models || []);
            setCustomModels(data.custom_models || []);
        } catch (error) {
            console.error("Failed to load preferences:", error);
        } finally {
            setLoading(false);
        }
    };

    const savePreferences = async (models) => {
        try {
            await settingsApi.saveModelPreferences(models);
            setEnabledModels(models);
            toast.success("Preferences saved!");
        } catch (error) {
            toast.error("Failed to save preferences");
            console.error(error);
        }
    };

    const toggleModel = (modelId) => {
        const updated = enabledModels.includes(modelId)
            ? enabledModels.filter(id => id !== modelId)
            : [...enabledModels, modelId];

        // Smart detection for PAID models
        const isPaidModel = getAllPaidModels().some(m => m.id === modelId);
        if (isPaidModel && paidModelsAutoEnable) {
            // User is manually changing a paid model while in "Enable All" mode
            // Switch to "User Preferences" and save current selection
            setPaidModelsAutoEnable(false);
            setIsAllPaidEnabled(false);
            const currentPaidSelections = updated.filter(id =>
                getAllPaidModels().some(m => m.id === id)
            );
            setSavedPaidPreferences(currentPaidSelections);
            toast.success("Switched to User Preferences");
        }

        // Smart detection for FREE models
        const isFreeModel = getAllFreeModels().some(m => m.id === modelId);
        if (isFreeModel && (freeModelsMode === 'recommended' || freeModelsMode === 'all')) {
            // User manually changed a free model while in "Recommended" or "Enable All" mode
            // Switch to "User Preferences" and save current selection
            setFreeModelsMode('user');
            const currentFreeSelections = updated.filter(id =>
                getAllFreeModels().some(m => m.id === id)
            );
            setSavedFreePreferences(currentFreeSelections);
            toast.success("Switched to User Preferences");
        }

        savePreferences(updated);
    };

    const enableAll = () => {
        // Save current free preferences before enabling all
        const currentFreeSelections = enabledModels.filter(id =>
            getAllFreeModels().some(m => m.id === id)
        );
        setSavedFreePreferences(currentFreeSelections);
        setFreeModelsMode('all');

        // Only enable all FREE models, preserve existing paid/custom selections
        const freeModelIds = getAllFreeModels().map(m => m.id);
        const currentPaidAndCustom = enabledModels.filter(id =>
            !getAllFreeModels().some(m => m.id === id)
        );
        const updated = [...freeModelIds, ...currentPaidAndCustom];
        savePreferences(updated);
    };

    const enableRecommended = () => {
        // Save current free preferences before switching to recommended
        const currentFreeSelections = enabledModels.filter(id =>
            getAllFreeModels().some(m => m.id === id)
        );
        setSavedFreePreferences(currentFreeSelections);
        setFreeModelsMode('recommended');

        // Only enable recommended FREE models, preserve existing paid/custom selections
        const recommendedFreeIds = getAllFreeModels().filter(m => m.recommended).map(m => m.id);
        const currentPaidAndCustom = enabledModels.filter(id =>
            !getAllFreeModels().some(m => m.id === id)
        );
        const updated = [...recommendedFreeIds, ...currentPaidAndCustom];
        savePreferences(updated);
    };

    const enableFreeUserPreferences = () => {
        // Restore saved free model preferences
        const currentPaidAndCustom = enabledModels.filter(id =>
            !getAllFreeModels().some(m => m.id === id)
        );
        const restoredFree = savedFreePreferences || [];
        const updated = [...currentPaidAndCustom, ...restoredFree];
        setFreeModelsMode('user');
        savePreferences(updated);
    };

    const togglePaidModelsAutoEnable = () => {
        const newValue = !paidModelsAutoEnable;
        setPaidModelsAutoEnable(newValue);

        if (newValue) {
            // SAVE current paid model selections before enabling all
            const currentPaidSelections = enabledModels.filter(id =>
                getAllPaidModels().some(m => m.id === id)
            );
            setSavedPaidPreferences(currentPaidSelections);
            setIsAllPaidEnabled(false); // This is a manual "enable all" action

            // Enable all paid models, preserve free and custom
            const paidModelIds = getAllPaidModels().map(m => m.id);
            const currentFreeAndCustom = enabledModels.filter(id =>
                !getAllPaidModels().some(m => m.id === id)
            );
            const updated = [...currentFreeAndCustom, ...paidModelIds];
            savePreferences(updated);
        } else {
            // Check if user wants all-or-nothing vs partial selection
            if (isAllPaidEnabled) {
                // User manually enabled ALL → disable all when toggling off
                const onlyFreeAndCustom = enabledModels.filter(id =>
                    !getAllPaidModels().some(m => m.id === id)
                );
                savePreferences(onlyFreeAndCustom);
                setIsAllPaidEnabled(false);
            } else {
                // User enabled SOME → restore saved preferences
                const currentFreeAndCustom = enabledModels.filter(id =>
                    !getAllPaidModels().some(m => m.id === id)
                );
                const restoredPaid = savedPaidPreferences || [];
                const updated = [...currentFreeAndCustom, ...restoredPaid];
                savePreferences(updated);
            }
        }
    };

    const addCustomModel = () => {
        if (!newModelId.trim() || !newModelName.trim()) {
            toast.error("Please provide both ID and name");
            return;
        }

        const newModel = {
            id: newModelId.trim(),
            name: newModelName.trim(),
            params: "Unknown",
            context: "Unknown",
            description: "Custom model",
            tier: "custom",
            is_free: false
        };

        setCustomModels([...customModels, newModel]);
        setNewModelId("");
        setNewModelName("");
        toast.success("Custom model added!");
    };

    const removeCustomModel = (modelId) => {
        setCustomModels(customModels.filter(m => m.id !== modelId));
        setEnabledModels(enabledModels.filter(id => id !== modelId));
        toast.success("Model removed");
    };

    const renderModelCard = (model) => {
        const isEnabled = enabledModels.includes(model.id);

        return (
            <div
                key={model.id}
                className={`
                    group p-4 rounded-lg border-2 relative overflow-hidden
                    ${isEnabled
                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/40 enabled-model-card'
                        : 'border-border bg-card disabled-model-card'}
                    transition-all duration-300
                    hover:shadow-lg hover:scale-[1.02]
                `}
            >
                {/* Gradient Background Animation on Hover */}
                <div className={`
                    absolute inset-0 
                    bg-gradient-to-r from-blue-600 to-indigo-600 
                    translate-y-[100%] group-hover:translate-y-[0%] 
                    transition-transform duration-300
                    opacity-0 group-hover:opacity-100
                `} />

                <div className="flex items-start justify-between relative z-10">
                    <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-1">
                            <h4 className={`
                                font-semibold transition-colors duration-300
                                ${isEnabled ? 'text-blue-900 dark:text-blue-100' : 'text-foreground'}
                                group-hover:text-white
                            `}>{model.name}</h4>
                            {model.recommended && (
                                <Badge variant="default" className="text-xs transition-colors duration-300 group-hover:bg-white group-hover:text-blue-600">⭐ Recommended</Badge>
                            )}
                            {model.tier === 'custom' && (
                                <Badge variant="outline" className="text-xs transition-colors duration-300 group-hover:bg-white group-hover:text-blue-600">Custom</Badge>
                            )}
                        </div>
                        <p className={`
                            text-sm mb-2 transition-colors duration-300
                            ${isEnabled ? 'text-blue-700 dark:text-blue-300' : 'text-muted-foreground'}
                            group-hover:text-white
                        `}>{model.description}</p>
                        <div className={`
                            flex flex-wrap gap-2 text-xs transition-colors duration-300
                            ${isEnabled ? 'text-blue-600 dark:text-blue-400' : 'text-muted-foreground'}
                            group-hover:text-blue-200
                        `}>
                            <span>📊 {model.params}</span>
                            <span>•</span>
                            <span>📝 {model.context} context</span>
                            {model.speed && (
                                <>
                                    <span>•</span>
                                    <span>⚡ Speed: {model.speed}/10</span>
                                </>
                            )}
                        </div>
                        {model.capabilities && (
                            <div className="flex flex-wrap gap-1 mt-2">
                                {model.capabilities.map(cap => (
                                    <Badge key={cap} variant="outline" className="text-xs">{cap}</Badge>
                                ))}
                            </div>
                        )}
                    </div>
                    <div className="flex items-center space-x-2 ml-4 relative z-20">
                        <Switch
                            checked={isEnabled}
                            onCheckedChange={() => toggleModel(model.id)}
                            className="transition-transform duration-300 group-hover:scale-110"
                        />
                        {model.tier === 'custom' && (
                            <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => removeCustomModel(model.id)}
                                className="transition-all duration-300 group-hover:bg-white group-hover:text-red-600 hover:scale-110"
                            >
                                <Trash2 className="h-4 w-4 text-red-500 group-hover:text-red-600" />
                            </Button>
                        )}
                    </div>
                </div>
            </div>
        );
    };

    const renderTier = (tier, models) => {
        if (models.length === 0) return null;

        const tierInfo = TIER_INFO[tier] || { title: tier, icon: '📦', subtitle: '' };
        const enabledCount = models.filter(m => enabledModels.includes(m.id)).length;

        return (
            <div key={tier} className="space-y-3">
                <div className="flex items-center justify-between pb-2 border-b border-border">
                    <div className="flex items-center space-x-2">
                        <span className="text-2xl">{tierInfo.icon}</span>
                        <div>
                            <h3 className="font-semibold text-lg text-foreground">{tierInfo.title}</h3>
                            <p className="text-sm text-muted-foreground">{tierInfo.subtitle}</p>
                        </div>
                    </div>
                    <Badge variant="secondary">
                        {enabledCount}/{models.length} enabled
                    </Badge>
                </div>
                <div className="grid gap-3">
                    {models.map(renderModelCard)}
                </div>
            </div>
        );
    };

    const freeModels = getAllFreeModels();
    const paidModels = getAllPaidModels();

    // Group by tier
    const freeByTier = freeModels.reduce((acc, model) => {
        const tier = model.tier || 'other';
        if (!acc[tier]) acc[tier] = [];
        acc[tier].push(model);
        return acc;
    }, {});

    const paidByTier = paidModels.reduce((acc, model) => {
        const tier = model.tier || 'premium';
        if (!acc[tier]) acc[tier] = [];
        acc[tier].push(model);
        return acc;
    }, {});

    return (
        <div className="min-h-screen bg-background transition-colors duration-300">
            <div className="container mx-auto p-6 max-w-6xl">
                <div className="mb-6">
                    <h1 className="text-3xl font-bold mb-2 text-foreground">AI Models</h1>
                    <p className="text-muted-foreground">Manage your OpenRouter model preferences</p>
                </div>


                {loading ? (
                    <div className="flex justify-center py-12">
                        <Loader2 className="h-8 w-8 animate-spin" />
                    </div>
                ) : (
                    <Tabs defaultValue="free" className="space-y-6">
                        <TabsList className="grid w-full grid-cols-3">
                            <TabsTrigger value="free">
                                Free Models ({freeModels.length})
                            </TabsTrigger>
                            <TabsTrigger value="paid">
                                Paid Models ({paidModels.length})
                            </TabsTrigger>
                            <TabsTrigger value="custom">
                                Custom ({customModels.length})
                            </TabsTrigger>
                        </TabsList>

                        <TabsContent value="free" className="space-y-6">
                            {/* Free Models Control Panel - Enhanced aesthetics */}
                            <Card className="bg-gradient-to-r from-blue-50/50 to-purple-50/50 dark:from-blue-950/20 dark:to-purple-950/20 border-blue-200 dark:border-blue-800">
                                <CardContent className="py-4">
                                    <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-3">
                                        <div className="flex flex-wrap items-center gap-2">
                                            <Button
                                                variant={freeModelsMode === 'recommended' ? "default" : "outline"}
                                                size="sm"
                                                onClick={enableRecommended}
                                                disabled={freeModelsMode === 'recommended'}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                <Check className="h-4 w-4 mr-2" />
                                                Recommended Only
                                            </Button>
                                            <Button
                                                variant={freeModelsMode === 'user' ? "default" : "outline"}
                                                size="sm"
                                                onClick={enableFreeUserPreferences}
                                                disabled={freeModelsMode === 'user'}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                User Preferences
                                            </Button>
                                            <Button
                                                variant={freeModelsMode === 'all' ? "default" : "outline"}
                                                size="sm"
                                                onClick={enableAll}
                                                disabled={freeModelsMode === 'all'}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                Enable All
                                            </Button>
                                            <Button
                                                variant="destructive"
                                                size="sm"
                                                onClick={() => {
                                                    const freeModelIds = getAllFreeModels().map(m => m.id);
                                                    const updated = enabledModels.filter(id => !freeModelIds.includes(id));
                                                    savePreferences(updated);
                                                }}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                Disable All
                                            </Button>
                                        </div>
                                        <div className="flex flex-wrap items-center gap-2">
                                            <Badge variant="secondary" className="text-sm px-3 py-1">
                                                {getAllFreeModels().filter(m => enabledModels.includes(m.id)).length}/{getAllFreeModels().length} enabled
                                            </Badge>
                                            <Badge
                                                variant={freeModelsMode === 'recommended' || freeModelsMode === 'all' ? "default" : "outline"}
                                                className="text-xs"
                                            >
                                                {freeModelsMode === 'recommended' ? '⭐ Recommended' :
                                                    freeModelsMode === 'all' ? '✓ All Models' :
                                                        '👤 Custom'}
                                            </Badge>
                                        </div>
                                    </div>
                                </CardContent>
                            </Card>

                            {Object.entries(freeByTier).map(([tier, models]) =>
                                renderTier(tier, models)
                            )}
                        </TabsContent>

                        <TabsContent value="paid" className="space-y-6">
                            <Card className="bg-yellow-50 dark:bg-yellow-950/20 border-yellow-200 dark:border-yellow-800">
                                <CardContent className="py-3 flex items-start space-x-2">
                                    <AlertCircle className="h-5 w-5 text-yellow-600 dark:text-yellow-400 mt-0.5" />
                                    <div className="text-sm text-yellow-800 dark:text-yellow-200">
                                        <strong>Note:</strong> Paid models require credits on OpenRouter. Check pricing at openrouter.ai/models
                                    </div>
                                </CardContent>
                            </Card>

                            {/* Paid Models Control Panel - Enhanced aesthetics */}
                            <Card className="bg-gradient-to-r from-yellow-50/50 to-orange-50/50 dark:from-yellow-950/20 dark:to-orange-950/20 border-yellow-200 dark:border-yellow-800">
                                <CardContent className="py-4">
                                    <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-3">
                                        <div className="flex flex-wrap items-center gap-2">
                                            <Button
                                                variant={!paidModelsAutoEnable ? "default" : "outline"}
                                                size="sm"
                                                onClick={paidModelsAutoEnable ? togglePaidModelsAutoEnable : null}
                                                disabled={!paidModelsAutoEnable}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                User Preferences
                                            </Button>
                                            <Button
                                                variant={paidModelsAutoEnable ? "default" : "outline"}
                                                size="sm"
                                                onClick={!paidModelsAutoEnable ? togglePaidModelsAutoEnable : null}
                                                disabled={paidModelsAutoEnable}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                Enable All
                                            </Button>
                                            <Button
                                                variant="destructive"
                                                size="sm"
                                                onClick={() => {
                                                    const paidModelIds = getAllPaidModels().map(m => m.id);
                                                    const updated = enabledModels.filter(id => !paidModelIds.includes(id));
                                                    savePreferences(updated);
                                                }}
                                                className="transition-all duration-200 hover:scale-105"
                                            >
                                                Disable All
                                            </Button>
                                        </div>
                                        <div className="flex flex-wrap items-center gap-2">
                                            <Badge variant="secondary" className="text-sm px-3 py-1">
                                                {getAllPaidModels().filter(m => enabledModels.includes(m.id)).length}/{getAllPaidModels().length} enabled
                                            </Badge>
                                            <Badge
                                                variant={paidModelsAutoEnable ? "default" : "outline"}
                                                className="text-xs"
                                            >
                                                {paidModelsAutoEnable ? '✓ All Models' : '👤 Custom'}
                                            </Badge>
                                        </div>
                                    </div>
                                </CardContent>
                            </Card>

                            {Object.entries(paidByTier).map(([tier, models]) =>
                                renderTier(tier, models)
                            )}
                        </TabsContent>

                        <TabsContent value="custom" className="space-y-6">
                            {/* Custom Models Control Panel - Enhanced aesthetics */}
                            {customModels.length > 0 && (
                                <Card className="bg-gradient-to-r from-green-50/50 to-teal-50/50 dark:from-green-950/20 dark:to-teal-950/20 border-green-200 dark:border-green-800">
                                    <CardContent className="py-4">
                                        <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-3">
                                            <div className="flex flex-wrap items-center gap-2">
                                                <Button
                                                    variant={customModelsMode === 'user' ? "default" : "outline"}
                                                    size="sm"
                                                    onClick={() => {
                                                        const currentPaidAndFree = enabledModels.filter(id =>
                                                            !customModels.some(m => m.id === id)
                                                        );
                                                        const restoredCustom = savedCustomPreferences || [];
                                                        const updated = [...currentPaidAndFree, ...restoredCustom];
                                                        setCustomModelsMode('user');
                                                        savePreferences(updated);
                                                    }}
                                                    disabled={customModelsMode === 'user'}
                                                    className="transition-all duration-200 hover:scale-105"
                                                >
                                                    User Preferences
                                                </Button>
                                                <Button
                                                    variant={customModelsMode === 'all' ? "default" : "outline"}
                                                    size="sm"
                                                    onClick={() => {
                                                        const currentCustomSelections = customModels.filter(m => enabledModels.includes(m.id)).map(m => m.id);
                                                        setSavedCustomPreferences(currentCustomSelections);
                                                        setCustomModelsMode('all');
                                                        const allCustomIds = customModels.map(m => m.id);
                                                        const updated = [...enabledModels.filter(id => !allCustomIds.includes(id)), ...allCustomIds];
                                                        savePreferences(updated);
                                                    }}
                                                    disabled={customModelsMode === 'all'}
                                                    className="transition-all duration-200 hover:scale-105"
                                                >
                                                    Enable All
                                                </Button>
                                                <Button
                                                    variant="destructive"
                                                    size="sm"
                                                    onClick={() => {
                                                        const allCustomIds = customModels.map(m => m.id);
                                                        const updated = enabledModels.filter(id => !allCustomIds.includes(id));
                                                        savePreferences(updated);
                                                    }}
                                                    className="transition-all duration-200 hover:scale-105"
                                                >
                                                    Disable All
                                                </Button>
                                            </div>
                                            <div className="flex flex-wrap items-center gap-2">
                                                <Badge variant="secondary" className="text-sm px-3 py-1">
                                                    {customModels.filter(m => enabledModels.includes(m.id)).length}/{customModels.length} enabled
                                                </Badge>
                                            </div>
                                        </div>
                                    </CardContent>
                                </Card>
                            )}

                            <Card className="bg-card border-border">
                                <CardHeader>
                                    <CardTitle className="text-foreground">Add Custom Model</CardTitle>
                                    <CardDescription className="text-muted-foreground">
                                        Add OpenRouter models or setup local LLM servers
                                    </CardDescription>
                                </CardHeader>
                                <CardContent className="space-y-4">
                                    {/* Local Server Setup Button */}
                                    <div className="bg-gradient-to-r from-purple-50 to-blue-50 dark:from-purple-950/20 dark:to-blue-950/20 border border-purple-200 dark:border-purple-800 rounded-lg p-4">
                                        <div className="flex items-start justify-between">
                                            <div className="flex-1">
                                                <h4 className="font-semibold text-sm mb-1">🖥️ Local Servers</h4>
                                                <p className="text-xs text-muted-foreground">
                                                    Connect to Ollama, LM Studio, LocalAI, or vLLM running on your machine
                                                </p>
                                            </div>
                                            <Button
                                                onClick={() => navigate('/local-servers')}
                                                variant="default"
                                                size="sm"
                                                className="ml-4 whitespace-nowrap"
                                            >
                                                <Plus className="h-4 w-4 mr-2" />
                                                Setup Server
                                            </Button>
                                        </div>
                                    </div>

                                    {/* Divider */}
                                    <div className="relative">
                                        <div className="absolute inset-0 flex items-center">
                                            <span className="w-full border-t border-border" />
                                        </div>
                                        <div className="relative flex justify-center text-xs uppercase">
                                            <span className="bg-card px-2 text-muted-foreground">Or add OpenRouter model</span>
                                        </div>
                                    </div>

                                    <div className="grid grid-cols-2 gap-4">
                                        <div>
                                            <Label htmlFor="model-id">Model ID</Label>
                                            <Input
                                                id="model-id"
                                                placeholder="e.g., openai/gpt-4"
                                                value={newModelId}
                                                onChange={(e) => setNewModelId(e.target.value)}
                                            />
                                        </div>
                                        <div>
                                            <Label htmlFor="model-name">Display Name</Label>
                                            <Input
                                                id="model-name"
                                                placeholder="e.g., GPT-4"
                                                value={newModelName}
                                                onChange={(e) => setNewModelName(e.target.value)}
                                            />
                                        </div>
                                    </div>
                                    <Button onClick={addCustomModel}>
                                        <Plus className="h-4 w-4 mr-2" />
                                        Add Custom Model
                                    </Button>
                                </CardContent>
                            </Card>

                            {customModels.length > 0 && (
                                <div className="space-y-3">
                                    {customModels.map(renderModelCard)}
                                </div>
                            )}
                        </TabsContent>
                    </Tabs>
                )}
            </div>
        </div>
    );
};

export default Models;
