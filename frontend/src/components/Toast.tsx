import React, { useEffect, useState } from 'react';
import { 
  CheckCircle2, 
  AlertCircle, 
  Info, 
  AlertTriangle, 
  X 
} from 'lucide-react';
import { cn } from '../lib/utils';

export type ToastType = 'success' | 'error' | 'info' | 'warning';

export interface ToastProps {
  id: string;
  type: ToastType;
  message: string;
  duration?: number;
  onClose: () => void;
}

const variantStyles: Record<
  ToastType,
  {
    icon: React.ElementType;
    iconClass: string;
    containerClass: string;
    borderClass: string;
  }
> = {
  success: {
    icon: CheckCircle2,
    iconClass: 'text-emerald-400',
    containerClass: 'bg-surface-card/95 text-slate-100 shadow-emerald-950/20',
    borderClass: 'border-emerald-500/30'
  },
  error: {
    icon: AlertCircle,
    iconClass: 'text-rose-400',
    containerClass: 'bg-surface-card/95 text-slate-100 shadow-rose-950/20',
    borderClass: 'border-rose-500/30'
  },
  info: {
    icon: Info,
    iconClass: 'text-signal-cyan',
    containerClass: 'bg-surface-card/95 text-slate-100 shadow-cyan-950/20',
    borderClass: 'border-signal-cyan/30'
  },
  warning: {
    icon: AlertTriangle,
    iconClass: 'text-amber-400',
    containerClass: 'bg-surface-card/95 text-slate-100 shadow-amber-950/20',
    borderClass: 'border-amber-500/30'
  }
};

export const Toast: React.FC<ToastProps> = ({
  type,
  message,
  duration = 3000,
  onClose
}) => {
  const [isExiting, setIsExiting] = useState(false);
  const variant = variantStyles[type];
  const Icon = variant.icon;

  useEffect(() => {
    if (duration <= 0) return;

    // Trigger subtle exit animation 200ms before removing
    const exitTimer = setTimeout(() => {
      setIsExiting(true);
    }, Math.max(0, duration - 200));

    const removeTimer = setTimeout(() => {
      onClose();
    }, duration);

    return () => {
      clearTimeout(exitTimer);
      clearTimeout(removeTimer);
    };
  }, [duration, onClose]);

  const handleManualDismiss = () => {
    setIsExiting(true);
    setTimeout(onClose, 200);
  };

  return (
    <div
      role="status"
      aria-live="polite"
      className={cn(
        "flex items-center justify-between gap-3 p-3.5 rounded-xl border backdrop-blur-md shadow-xl transition-all duration-200 select-none",
        variant.containerClass,
        variant.borderClass,
        isExiting
          ? "opacity-0 translate-y-2 scale-95"
          : "opacity-100 translate-y-0 scale-100 animate-in fade-in slide-in-from-bottom-3 duration-200"
      )}
    >
      <div className="flex items-center gap-2.5 min-w-0">
        <Icon className={cn("h-4 w-4 shrink-0", variant.iconClass)} />
        <span className="text-xs font-medium text-slate-200 leading-snug truncate">
          {message}
        </span>
      </div>

      <button
        type="button"
        onClick={handleManualDismiss}
        aria-label="Dismiss notification"
        className="text-slate-400 hover:text-slate-200 p-1 rounded-md hover:bg-surface-subtle transition-colors shrink-0 focus:outline-none focus:ring-1 focus:ring-signal-cyan"
      >
        <X className="h-3.5 w-3.5" />
      </button>
    </div>
  );
};
