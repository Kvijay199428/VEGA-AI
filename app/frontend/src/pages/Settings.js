import React, { useState, useEffect } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import {
    AlertDialog,
    AlertDialogAction,
    AlertDialogCancel,
    AlertDialogContent,
    AlertDialogDescription,
    AlertDialogFooter,
    AlertDialogHeader,
    AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Eye, EyeOff, Key, Check, Loader2, Trash2, TestTube, Settings as SettingsIcon, Shield, Users, CreditCard, Plus, Edit2 } from "lucide-react";
import { settingsApi } from "@/services/api";
import { toast } from "sonner";

const Settings = () => {
    const [allKeys, setAllKeys] = useState([]);
    const [activeKeyId, setActiveKeyId] = useState(null);
    const [loading, setLoading] = useState(false);
    const [testingKeyId, setTestingKeyId] = useState(null); // Track which key is being tested

    // New/Edit Key Dialog
    const [showKeyDialog, setShowKeyDialog] = useState(false);
    const [dialogMode, setDialogMode] = useState("new"); // "new" or "edit"
    const [editingKeyId, setEditingKeyId] = useState(null);
    const [keyInput, setKeyInput] = useState("");
    const [keyNameInput, setKeyNameInput] = useState("");
    const [showKeyInput, setShowKeyInput] = useState(false);

    // Delete Dialog
    const [showDeleteDialog, setShowDeleteDialog] = useState(false);
    const [deletingKeyId, setDeletingKeyId] = useState(null);

    const [activeTab, setActiveTab] = useState("api-keys");

    useEffect(() => {
        loadAllKeys();
    }, []);

    const loadAllKeys = async () => {
        try {
            const data = await settingsApi.getAllKeys();
            setAllKeys(data.keys || []);
            setActiveKeyId(data.active_key_id);
        } catch (error) {
            console.error("Error loading API keys:", error);
        }
    };

    const handleOpenNewKeyDialog = () => {
        setDialogMode("new");
        setKeyInput("");
        setKeyNameInput("");
        setEditingKeyId(null);
        setShowKeyDialog(true);
    };

    const handleOpenEditKeyDialog = (key) => {
        setDialogMode("edit");
        setKeyInput("");  // Don't show existing key for security
        setKeyNameInput(key.key_name || "");
        setEditingKeyId(key.id);
        setShowKeyDialog(true);
    };

    const handleSaveKey = async () => {
        if (!keyInput.trim()) {
            toast.error("Please enter an API key");
            return;
        }

        setLoading(true);
        try {
            const result = await settingsApi.saveOrUpdateKey(
                keyInput,
                keyNameInput || null,
                editingKeyId
            );

            toast.success(result.message);
            setShowKeyDialog(false);
            setKeyInput("");
            setKeyNameInput("");
            loadAllKeys();
        } catch (error) {
            toast.error(error.response?.data?.detail || "Failed to save API key");
            console.error(error);
        } finally {
            setLoading(false);
        }
    };

    const handleTestKey = async (keyId) => {
        if (!keyId) return;

        setTestingKeyId(keyId);
        try {
            const result = await settingsApi.testSpecificKey(keyId);

            if (result.valid || result.success) {
                toast.success("✓ API key is valid!");
            } else {
                toast.error(`✗ ${result.message || "API key is invalid"}`);
            }
        } catch (error) {
            toast.error("Failed to test API key");
            console.error(error);
        } finally {
            setTestingKeyId(null);
        }
    };

    const handleToggleKey = async (keyId, currentStatus) => {
        try {
            const result = await settingsApi.toggleKey(keyId);
            toast.success(result.message);
            loadAllKeys();
        } catch (error) {
            toast.error("Failed to toggle API key");
            console.error(error);
        }
    };

    const handleDeleteKey = async () => {
        try {
            await settingsApi.deleteSpecificKey(deletingKeyId);
            toast.success("API key deleted successfully");
            setShowDeleteDialog(false);
            setDeletingKeyId(null);
            loadAllKeys();
        } catch (error) {
            toast.error("Failed to delete API key");
            console.error(error);
        }
    };

    const menuItems = [
        { id: "general", label: "General", icon: SettingsIcon },
        { id: "security", label: "Security", icon: Shield },
        { id: "api-keys", label: "API Keys", icon: Key },
        { id: "team", label: "Team", icon: Users },
        { id: "billing", label: "Billing", icon: CreditCard },
    ];

    return (
        <div className="min-h-screen bg-background transition-colors duration-300">
            <div className="flex">
                {/* Sidebar */}
                <div className="w-64 bg-card border-r border-border min-h-screen p-6">
                    <nav className="space-y-1">
                        {menuItems.map((item) => {
                            const Icon = item.icon;
                            const isActive = activeTab === item.id;
                            return (
                                <button
                                    key={item.id}
                                    onClick={() => setActiveTab(item.id)}
                                    className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${isActive
                                        ? "bg-primary/10 text-primary"
                                        : "text-foreground hover:bg-accent"
                                        }`}
                                >
                                    <Icon className="h-4 w-4" />
                                    <span>{item.label}</span>
                                </button>
                            );
                        })}
                    </nav>
                </div>

                {/* Main Content */}
                <div className="flex-1 p-8 bg-background">
                    <div className="max-w-5xl">
                        <h1 className="text-3xl font-bold mb-8 text-foreground">Settings</h1>

                        {activeTab === "api-keys" && (
                            <Card className="shadow-sm bg-card border-border">
                                <CardContent className="p-8">
                                    <div className="flex items-center justify-between mb-6">
                                        <div className="flex items-center space-x-3">
                                            <Key className="h-6 w-6 text-foreground" />
                                            <h2 className="text-2xl font-semibold text-foreground">OpenRouter API Keys</h2>
                                        </div>
                                        <Button onClick={handleOpenNewKeyDialog}>
                                            <Plus className="h-4 w-4 mr-2" />
                                            Add New Key
                                        </Button>
                                    </div>

                                    {allKeys.length === 0 ? (
                                        <Alert className="bg-muted border-border">
                                            <AlertDescription className="text-sm text-muted-foreground">
                                                No API keys configured yet. Click "Add New Key" to get started.
                                            </AlertDescription>
                                        </Alert>
                                    ) : (
                                        <div className="space-y-4">
                                            {allKeys.map((key) => (
                                                <Card
                                                    key={key.id}
                                                    className={`
                                                        border-2 relative overflow-hidden group
                                                        ${key.is_active
                                                            ? 'border-green-500 bg-green-50 dark:bg-green-950/20 active-api-card'
                                                            : 'border-border bg-card'}
                                                        ${testingKeyId === key.id ? 'animate-pulse scale-[1.02]' : ''}
                                                        transition-all duration-300
                                                    `}
                                                >
                                                    {/* Gradient Background Animation */}
                                                    <div className={`
                                                        absolute inset-0 
                                                        bg-gradient-to-r from-blue-600 to-indigo-600 
                                                        translate-y-[100%] group-hover:translate-y-[0%] 
                                                        transition-transform duration-300
                                                    `} />

                                                    {/* Background Icon */}
                                                    <Key className={`
                                                        absolute z-10 -top-12 -right-12 text-9xl 
                                                        ${key.is_active ? 'text-green-100 dark:text-green-900/30' : 'text-muted'}
                                                        group-hover:text-blue-400 group-hover:rotate-12 
                                                        transition-all duration-300
                                                    `} />

                                                    <CardContent className="p-4 relative z-20">
                                                        <div className="flex items-center justify-between">
                                                            <div className="flex-1">
                                                                <div className="flex items-center space-x-3 mb-2">
                                                                    <h3 className={`
                                                                        font-semibold text-lg transition-colors duration-300
                                                                        ${key.is_active ? 'text-green-900 dark:text-green-300' : 'text-foreground'}
                                                                        group-hover:text-white
                                                                    `}>
                                                                        {key.key_name}
                                                                    </h3>
                                                                    {key.is_active && (
                                                                        <span className="px-2 py-1 bg-green-100 dark:bg-green-900/50 text-green-700 dark:text-green-300 text-xs font-medium rounded-full group-hover:bg-white group-hover:text-blue-600 transition-colors duration-300">
                                                                            Active
                                                                        </span>
                                                                    )}
                                                                </div>
                                                                <p className={`
                                                                    text-sm font-mono transition-colors duration-300
                                                                    ${key.is_active ? 'text-green-700 dark:text-green-400' : 'text-muted-foreground'}
                                                                    group-hover:text-white
                                                                `}>
                                                                    {key.masked_key}
                                                                </p>
                                                                <p className={`
                                                                    text-xs mt-1 transition-colors duration-300
                                                                    ${key.is_active ? 'text-green-600 dark:text-green-500' : 'text-muted-foreground'}
                                                                    group-hover:text-blue-200
                                                                `}>
                                                                    Added: {new Date(key.created_at).toLocaleDateString()}
                                                                </p>
                                                            </div>

                                                            {/* Test Button in Center */}
                                                            <div className="mx-6">
                                                                <Button
                                                                    onClick={() => handleTestKey(key.id)}
                                                                    disabled={testingKeyId === key.id}
                                                                    variant="outline"
                                                                    size="lg"
                                                                    className={`
                                                                        font-semibold relative z-30 transition-all duration-300 overflow-hidden
                                                                        group-hover:bg-white group-hover:text-blue-600 
                                                                        group-hover:border-white group-hover:shadow-lg
                                                                        hover:scale-105 hover:shadow-xl
                                                                        ${testingKeyId === key.id ? 'scale-110 shadow-2xl' : ''}
                                                                    `}
                                                                >
                                                                    {/* Shimmer effect when testing - flows left to right */}
                                                                    {testingKeyId === key.id && (
                                                                        <div
                                                                            className="absolute inset-0 -translate-x-full animate-[shimmer_1s_ease-in-out_infinite] bg-gradient-to-r from-transparent via-white/30 to-transparent"
                                                                            style={{
                                                                                animation: 'shimmer 1s ease-in-out infinite'
                                                                            }}
                                                                        />
                                                                    )}

                                                                    {testingKeyId === key.id ? (
                                                                        <>
                                                                            <Loader2 className="h-5 w-5 animate-spin mr-2" />
                                                                            Testing...
                                                                        </>
                                                                    ) : (
                                                                        <>
                                                                            <TestTube className="h-5 w-5 mr-2 group-hover:scale-110 hover:rotate-12 transition-all duration-300" />
                                                                            Test
                                                                        </>
                                                                    )}
                                                                </Button>

                                                                {/* Add keyframes for shimmer animation */}
                                                                <style jsx>{`
                                                                    @keyframes shimmer {
                                                                        0% {
                                                                            transform: translateX(-100%);
                                                                        }
                                                                        100% {
                                                                            transform: translateX(100%);
                                                                        }
                                                                    }
                                                                `}</style>
                                                            </div>

                                                            <div className="flex items-center space-x-3 relative z-30">
                                                                <div className="flex items-center space-x-2">
                                                                    <Label
                                                                        htmlFor={`switch-${key.id}`}
                                                                        className="text-sm transition-colors duration-300 group-hover:text-white cursor-pointer hover:scale-105"
                                                                    >
                                                                        {key.is_active ? "Enabled" : "Disabled"}
                                                                    </Label>
                                                                    <Switch
                                                                        id={`switch-${key.id}`}
                                                                        checked={key.is_active}
                                                                        onCheckedChange={() => handleToggleKey(key.id, key.is_active)}
                                                                        className="group-hover:scale-110 hover:scale-125 transition-all duration-300 cursor-pointer"
                                                                    />
                                                                </div>

                                                                <Button
                                                                    onClick={() => handleOpenEditKeyDialog(key)}
                                                                    variant="outline"
                                                                    size="sm"
                                                                    className="
                                                                        transition-all duration-300 
                                                                        group-hover:bg-white group-hover:text-blue-600 group-hover:border-white group-hover:shadow-md
                                                                        hover:scale-110 hover:shadow-lg hover:-translate-y-1
                                                                        active:scale-95
                                                                    "
                                                                >
                                                                    <Edit2 className="h-4 w-4 group-hover:rotate-12 hover:rotate-45 transition-all duration-300" />
                                                                </Button>

                                                                <Button
                                                                    onClick={() => {
                                                                        setDeletingKeyId(key.id);
                                                                        setShowDeleteDialog(true);
                                                                    }}
                                                                    variant="destructive"
                                                                    size="sm"
                                                                    className="
                                                                        transition-all duration-300 
                                                                        group-hover:bg-red-500 group-hover:shadow-md group-hover:scale-110
                                                                        hover:scale-125 hover:shadow-xl hover:-translate-y-1 hover:rotate-3
                                                                        active:scale-95 active:rotate-0
                                                                    "
                                                                >
                                                                    <Trash2 className="h-4 w-4 group-hover:rotate-12 hover:rotate-[-15deg] hover:scale-110 transition-all duration-300" />
                                                                </Button>
                                                            </div>
                                                        </div>
                                                    </CardContent>
                                                </Card>
                                            ))}
                                        </div>
                                    )}

                                    <div className="mt-8 pt-6 border-t border-border">
                                        <h3 className="font-semibold mb-2 text-foreground">Model Management</h3>
                                        <p className="text-sm text-muted-foreground mb-3">
                                            Configure which AI models to use for code generation
                                        </p>
                                        <Button onClick={() => window.location.href = '/models'} variant="outline">
                                            Go to Models Page →
                                        </Button>
                                    </div>
                                </CardContent>
                            </Card>
                        )}

                        {activeTab === "general" && (
                            <Card className="shadow-sm bg-card border-border">
                                <CardContent className="p-8">
                                    <h2 className="text-2xl font-semibold mb-4 text-foreground">General Settings</h2>
                                    <p className="text-muted-foreground">General settings coming soon...</p>
                                </CardContent>
                            </Card>
                        )}

                        {activeTab === "security" && (
                            <Card className="shadow-sm bg-card border-border">
                                <CardContent className="p-8">
                                    <h2 className="text-2xl font-semibold mb-4 text-foreground">Security Settings</h2>
                                    <p className="text-muted-foreground">Security settings coming soon...</p>
                                </CardContent>
                            </Card>
                        )}

                        {activeTab === "team" && (
                            <Card className="shadow-sm bg-card border-border">
                                <CardContent className="p-8">
                                    <h2 className="text-2xl font-semibold mb-4 text-foreground">Team Management</h2>
                                    <p className="text-muted-foreground">Team management coming soon...</p>
                                </CardContent>
                            </Card>
                        )}

                        {activeTab === "billing" && (
                            <Card className="shadow-sm bg-card border-border">
                                <CardContent className="p-8">
                                    <h2 className="text-2xl font-semibold mb-4 text-foreground">Billing Settings</h2>
                                    <p className="text-muted-foreground">Billing settings coming soon...</p>
                                </CardContent>
                            </Card>
                        )}
                    </div>
                </div>
            </div>

            {/* Add/Edit Key Dialog */}
            <Dialog open={showKeyDialog} onOpenChange={setShowKeyDialog}>
                <DialogContent>
                    <DialogHeader>
                        <DialogTitle>
                            {dialogMode === "new" ? "Add New API Key" : "Update API Key"}
                        </DialogTitle>
                        <DialogDescription>
                            {dialogMode === "new"
                                ? "Enter your OpenRouter API key and give it a name for easy identification."
                                : "Update the API key or change its name."}
                        </DialogDescription>
                    </DialogHeader>

                    <div className="space-y-4 py-4">
                        <div>
                            <Label htmlFor="key-name">Key Name (Optional)</Label>
                            <Input
                                id="key-name"
                                value={keyNameInput}
                                onChange={(e) => setKeyNameInput(e.target.value)}
                                placeholder="e.g., Production Key, Development Key"
                                className="mt-2"
                            />
                        </div>

                        <div>
                            <Label htmlFor="api-key">API Key</Label>
                            <div className="relative mt-2">
                                <Input
                                    id="api-key"
                                    type={showKeyInput ? "text" : "password"}
                                    value={keyInput}
                                    onChange={(e) => setKeyInput(e.target.value)}
                                    placeholder="sk-or-..."
                                    className="pr-10"
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowKeyInput(!showKeyInput)}
                                    className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                                >
                                    {showKeyInput ? (
                                        <EyeOff className="h-4 w-4" />
                                    ) : (
                                        <Eye className="h-4 w-4" />
                                    )}
                                </button>
                            </div>
                        </div>
                    </div>

                    <DialogFooter>
                        <Button variant="outline" onClick={() => setShowKeyDialog(false)}>
                            Cancel
                        </Button>
                        <Button onClick={handleSaveKey} disabled={loading}>
                            {loading ? (
                                <Loader2 className="h-4 w-4 animate-spin mr-2" />
                            ) : (
                                <Check className="h-4 w-4 mr-2" />
                            )}
                            {dialogMode === "new" ? "Add Key" : "Update Key"}
                        </Button>
                    </DialogFooter>
                </DialogContent>
            </Dialog>

            {/* Delete Confirmation Dialog */}
            <AlertDialog open={showDeleteDialog} onOpenChange={setShowDeleteDialog}>
                <AlertDialogContent>
                    <AlertDialogHeader>
                        <AlertDialogTitle>Delete API Key?</AlertDialogTitle>
                        <AlertDialogDescription>
                            This will permanently remove this API key. If it's the active key, another key will be activated automatically.
                        </AlertDialogDescription>
                    </AlertDialogHeader>
                    <AlertDialogFooter>
                        <AlertDialogCancel>Cancel</AlertDialogCancel>
                        <AlertDialogAction onClick={handleDeleteKey}>Delete</AlertDialogAction>
                    </AlertDialogFooter>
                </AlertDialogContent>
            </AlertDialog>
        </div>
    );
};

export default Settings;
