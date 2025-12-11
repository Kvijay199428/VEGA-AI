import React from 'react';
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

/**
 * MessageBox - Reusable dialog component for confirmations, alerts, and messages
 * 
 * @param {boolean} open - Controls dialog visibility
 * @param {function} onOpenChange - Callback when dialog state changes
 * @param {string} title - Dialog title
 * @param {string} message - Dialog message/description
 * @param {string} type - Type of dialog: 'confirm', 'alert', 'error', 'success', 'warning'
 * @param {function} onConfirm - Callback for confirm action (for confirm type)
 * @param {function} onCancel - Callback for cancel action
 * @param {string} confirmText - Custom text for confirm button (default: "OK" or "Confirm")
 * @param {string} cancelText - Custom text for cancel button (default: "Cancel")
 * @param {boolean} showCancel - Whether to show cancel button (default: true for confirm, false for others)
 */
const MessageBox = ({
    open,
    onOpenChange,
    title,
    message,
    type = 'alert',
    onConfirm,
    onCancel,
    confirmText,
    cancelText = 'Cancel',
    showCancel
}) => {
    // Determine defaults based on type
    const isConfirm = type === 'confirm';
    const shouldShowCancel = showCancel !== undefined ? showCancel : isConfirm;
    const defaultConfirmText = isConfirm ? 'Confirm' : 'OK';

    // Icon and color based on type
    const getTypeStyles = () => {
        switch (type) {
            case 'error':
                return {
                    icon: '❌',
                    titleClass: 'text-red-600 dark:text-red-400'
                };
            case 'success':
                return {
                    icon: '✅',
                    titleClass: 'text-green-600 dark:text-green-400'
                };
            case 'warning':
                return {
                    icon: '⚠️',
                    titleClass: 'text-yellow-600 dark:text-yellow-400'
                };
            case 'confirm':
                return {
                    icon: '❓',
                    titleClass: 'text-blue-600 dark:text-blue-400'
                };
            default:
                return {
                    icon: 'ℹ️',
                    titleClass: ''
                };
        }
    };

    const typeStyles = getTypeStyles();

    const handleConfirm = () => {
        if (onConfirm) {
            onConfirm();
        }
        onOpenChange(false);
    };

    const handleCancel = () => {
        if (onCancel) {
            onCancel();
        }
        onOpenChange(false);
    };

    return (
        <AlertDialog open={open} onOpenChange={onOpenChange}>
            <AlertDialogContent>
                <AlertDialogHeader>
                    <AlertDialogTitle className={`flex items-center gap-2 ${typeStyles.titleClass}`}>
                        <span>{typeStyles.icon}</span>
                        {title}
                    </AlertDialogTitle>
                    <AlertDialogDescription>
                        {message}
                    </AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                    {shouldShowCancel && (
                        <AlertDialogCancel onClick={handleCancel}>
                            {cancelText}
                        </AlertDialogCancel>
                    )}
                    <AlertDialogAction onClick={handleConfirm}>
                        {confirmText || defaultConfirmText}
                    </AlertDialogAction>
                </AlertDialogFooter>
            </AlertDialogContent>
        </AlertDialog>
    );
};

export default MessageBox;

// Hook for easier usage
export const useMessageBox = () => {
    const [dialogState, setDialogState] = React.useState({
        open: false,
        title: '',
        message: '',
        type: 'alert',
        onConfirm: null,
        onCancel: null,
        confirmText: '',
        cancelText: 'Cancel',
        showCancel: undefined
    });

    const showMessage = (options) => {
        setDialogState({
            open: true,
            ...options
        });
    };

    const closeMessage = () => {
        setDialogState(prev => ({ ...prev, open: false }));
    };

    // Convenience methods
    const confirm = (title, message, onConfirm, onCancel) => {
        showMessage({
            title,
            message,
            type: 'confirm',
            onConfirm,
            onCancel
        });
    };

    const alert = (title, message) => {
        showMessage({
            title,
            message,
            type: 'alert'
        });
    };

    const error = (title, message) => {
        showMessage({
            title,
            message,
            type: 'error'
        });
    };

    const success = (title, message) => {
        showMessage({
            title,
            message,
            type: 'success'
        });
    };

    const warning = (title, message) => {
        showMessage({
            title,
            message,
            type: 'warning'
        });
    };

    return {
        dialogState,
        showMessage,
        closeMessage,
        confirm,
        alert,
        error,
        success,
        warning,
        MessageBox: () => (
            <MessageBox
                {...dialogState}
                onOpenChange={(open) => !open && closeMessage()}
            />
        )
    };
};
