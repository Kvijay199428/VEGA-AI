import { useState, useCallback } from 'react';

export function useToast() {
    const [toasts, setToasts] = useState([]);

    const toast = useCallback(({ title, description, variant = 'default' }) => {
        const id = Math.random().toString(36).substr(2, 9);
        const newToast = {
            id,
            title,
            description,
            variant,
        };

        setToasts((prevToasts) => [...prevToasts, newToast]);

        // Auto-dismiss after 3 seconds
        setTimeout(() => {
            setToasts((prevToasts) => prevToasts.filter((t) => t.id !== id));
        }, 3000);

        return id;
    }, []);

    const dismiss = useCallback((toastId) => {
        setToasts((prevToasts) => prevToasts.filter((t) => t.id !== toastId));
    }, []);

    return {
        toast,
        toasts,
        dismiss,
    };
}
