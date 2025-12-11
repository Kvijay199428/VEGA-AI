/**
 * UI Components for Generator
 * Reusable sub-components that make up the Generator interface
 */

import React from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Progress } from "@/components/ui/progress";
import {
    Check, ChevronRight, FileCode, Download, Copy,
    Sparkles, AlertCircle, X, Server
} from "lucide-react";

/**
 * Step Indicator Component
 */
export const StepIndicator = ({ step }) => {
    return (
        <div className="mb-8 flex items-center justify-center space-x-4">
            <div className={`flex items-center space-x-2 ${step >= 1 ? "text-blue-600" : "text-muted-foreground"}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 1 ? "bg-blue-600 text-white" : "bg-muted"}`}>
                    {step > 1 ? <Check className="h-5 w-5" /> : "1"}
                </div>
                <span className="font-medium">Describe</span>
            </div>
            <ChevronRight className="text-muted-foreground" />
            <div className={`flex items-center space-x-2 ${step >= 2 ? "text-blue-600" : "text-muted-foreground"}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 2 ? "bg-blue-600 text-white" : "bg-muted"}`}>
                    {step > 2 ? <Check className="h-5 w-5" /> : "2"}
                </div>
                <span className="font-medium">Configure</span>
            </div>
            <ChevronRight className="text-muted-foreground" />
            <div className={`flex items-center space-x-2 ${step >= 4 ? "text-blue-600" : "text-muted-foreground"}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center ${step >= 4 ? "bg-blue-600 text-white" : "bg-muted"}`}>
                    {step >= 4 ? <Check className="h-5 w-5" /> : "3"}
                </div>
                <span className="font-medium">Generate</span>
            </div>
        </div>
    );
};

/**
 * Model Selection Badge Component
 */
export const ModelBadge = ({ selectedModelType, selectedLocalModel }) => {
    if (selectedModelType === 'local' && selectedLocalModel) {
        return (
            <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-green-100 dark:bg-green-900/30 border border-green-300 dark:border-green-700">
                <Server className="h-4 w-4 text-green-600 dark:text-green-400" />
                <span className="text-xs font-medium text-green-700 dark:text-green-300">
                    Local: {selectedLocalModel.split(':')[0]}
                </span>
            </div>
        );
    }

    return (
        <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-blue-100 dark:bg-blue-900/30 border border-blue-300 dark:border-blue-700">
            <Sparkles className="h-4 w-4 text-blue-600 dark:text-blue-400" />
            <span className="text-xs font-medium text-blue-700 dark:text-blue-300">
                Cloud: OpenRouter
            </span>
        </div>
    );
};

/**
 * Question Renderer Component
 */
export const QuestionRenderer = ({ question, answer, onChange }) => {
    switch (question.type) {
        case "choice":
            return (
                <RadioGroup
                    value={answer || question.default}
                    onValueChange={onChange}
                >
                    {question.options?.map((option) => (
                        <div key={option} className="flex items-center space-x-2">
                            <RadioGroupItem value={option} id={`${question.id}-${option}`} />
                            <Label htmlFor={`${question.id}-${option}`}>{option}</Label>
                        </div>
                    ))}
                </RadioGroup>
            );

        case "boolean":
            return (
                <RadioGroup
                    value={answer || question.default}
                    onValueChange={onChange}
                >
                    <div className="flex items-center space-x-2">
                        <RadioGroupItem value="true" id={`${question.id}-yes`} />
                        <Label htmlFor={`${question.id}-yes`}>Yes</Label>
                    </div>
                    <div className="flex items-center space-x-2">
                        <RadioGroupItem value="false" id={`${question.id}-no`} />
                        <Label htmlFor={`${question.id}-no`}>No</Label>
                    </div>
                </RadioGroup>
            );

        case "text":
        default:
            return (
                <Input
                    value={answer || ""}
                    onChange={(e) => onChange(e.target.value)}
                    placeholder="Enter your answer..."
                />
            );
    }
};

/**
 * File List Component
 */
export const FileList = ({ files, selectedFile, onSelect }) => {
    return (
        <Card className="lg:col-span-1">
            <CardHeader>
                <CardTitle className="text-base flex items-center">
                    <FileCode className="h-4 w-4 mr-2" />
                    Generated Files
                </CardTitle>
            </CardHeader>
            <CardContent className="p-0">
                <div className="divide-y divide-border">
                    {files.map((file, index) => (
                        <button
                            key={index}
                            onClick={() => onSelect(file)}
                            className={`w-full text-left px-4 py-3 hover:bg-muted/50 transition-colors ${selectedFile === file ? "bg-muted border-l-4 border-blue-600" : ""
                                }`}
                        >
                            <div className="flex items-center space-x-2">
                                <FileCode className="h-4 w-4 text-blue-600" />
                                <div className="flex-1 min-w-0">
                                    <p className="font-medium text-sm truncate">{file.path}</p>
                                    <p className="text-xs text-muted-foreground">{file.language}</p>
                                </div>
                            </div>
                        </button>
                    ))}
                </div>
            </CardContent>
        </Card>
    );
};

/**
 * Code Preview Component
 */
export const CodePreview = ({ file, onCopy }) => {
    if (!file) return null;

    return (
        <Card className="lg:col-span-2">
            <CardHeader>
                <div className="flex items-center justify-between">
                    <CardTitle className="text-base">{file.path}</CardTitle>
                    <Button
                        variant="outline"
                        size="sm"
                        onClick={() => onCopy(file.content)}
                    >
                        <Copy className="h-4 w-4 mr-2" />
                        Copy
                    </Button>
                </div>
            </CardHeader>
            <CardContent>
                <div className="relative">
                    <pre className="bg-muted p-4 rounded-lg overflow-x-auto text-sm">
                        <code className={`language-${file.language}`}>
                            {file.content}
                        </code>
                    </pre>
                </div>
            </CardContent>
        </Card>
    );
};

/**
 * Success Header Component
 */
export const SuccessHeader = ({ filesCount, onDownload, onReset }) => {
    return (
        <Card className="bg-green-50 border-green-200">
            <CardContent className="py-4">
                <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                        <Check className="h-6 w-6 text-green-600" />
                        <div>
                            <h3 className="text-lg font-bold text-green-900">Code Generated Successfully!</h3>
                            <p className="text-sm text-green-700">{filesCount} files created</p>
                        </div>
                    </div>
                    <div className="flex gap-2">
                        <Button onClick={onDownload} size="sm">
                            <Download className="mr-2 h-4 w-4" />
                            Download All
                        </Button>
                        <Button onClick={onReset} variant="outline" size="sm">
                            <Sparkles className="mr-2 h-4 w-4" />
                            New Project
                        </Button>
                    </div>
                </div>
            </CardContent>
        </Card>
    );
};

/**
 * Model Error Popup Component
 */
export const ModelErrorPopup = ({ show, onClose }) => {
    if (!show) return null;

    return (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-background border border-border rounded-lg shadow-2xl p-6 max-w-md w-full mx-4">
                <div className="flex items-start gap-4">
                    <div className="flex-shrink-0">
                        <AlertCircle className="h-6 w-6 text-red-500" />
                    </div>
                    <div className="flex-1">
                        <h3 className="text-lg font-semibold text-foreground mb-2">
                            No LLM Models Enabled
                        </h3>
                        <p className="text-muted-foreground mb-4">
                            You haven't enabled any LLM models. Please enable at least one model from the Settings page to use the AI Code Generator.
                        </p>
                        <div className="flex gap-3">
                            <Button
                                onClick={() => {
                                    onClose();
                                    window.location.href = '/settings';
                                }}
                                className="flex-1"
                            >
                                <Server className="h-4 w-4 mr-2" />
                                Go to Settings
                            </Button>
                            <Button
                                onClick={onClose}
                                variant="outline"
                                className="flex-1"
                            >
                                <X className="h-4 w-4 mr-2" />
                                Close
                            </Button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

/**
 * Progress Bar Component (simple wrapper)
 */
export const ProgressBar = ({ progress }) => {
    if (progress <= 0) return null;
    return (
        <div className="mb-6">
            <Progress value={progress} className="h-2" />
        </div>
    );
};
