import React, { useEffect, useRef } from 'react';
import { Radio, X, Sparkles, Shield, Cpu, ExternalLink, Code } from 'lucide-react';

interface AboutModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const AboutModal: React.FC<AboutModalProps> = ({ isOpen, onClose }) => {
  const modalRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!isOpen) return;

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="about-dialog-title"
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-background/80 backdrop-blur-sm animate-in fade-in duration-200"
      onClick={onClose}
    >
      <div
        ref={modalRef}
        onClick={(e) => e.stopPropagation()}
        className="relative w-full max-w-md rounded-2xl border border-border-subtle bg-surface-card p-6 shadow-2xl space-y-5 animate-in zoom-in-95 duration-200"
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-border-subtle pb-4">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-signal-indigo to-signal-cyan flex items-center justify-center shadow-lg shadow-indigo-500/25">
              <Radio className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 id="about-dialog-title" className="text-base font-bold text-white tracking-tight">SignalOS</h3>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-signal-cyan/15 text-signal-cyan border border-signal-cyan/30 font-semibold">
                  v0.1.0
                </span>
              </div>
              <p className="text-xs text-slate-400">AI-Powered Personal Industry Intelligence</p>
            </div>
          </div>
          <button
            onClick={onClose}
            aria-label="Close dialog"
            className="p-1 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-surface-subtle transition-colors focus:outline-none focus:ring-1 focus:ring-signal-cyan"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Content */}
        <div className="space-y-4 text-xs text-slate-300 leading-relaxed">
          <p>
            SignalOS continuously monitors global multi-source developments, separating macro industry breakthroughs from general aggregator noise using personalized context and goals.
          </p>

          <div className="space-y-2 pt-1">
            <div className="flex items-center gap-2.5 p-2.5 rounded-lg bg-surface-subtle border border-border-subtle">
              <Sparkles className="h-4 w-4 text-signal-cyan shrink-0" />
              <div>
                <span className="font-semibold text-slate-200">Personalized Synthesis:</span>
                <span className="text-slate-400 ml-1">Dual score metrics disentangling personal match from strategic impact.</span>
              </div>
            </div>

            <div className="flex items-center gap-2.5 p-2.5 rounded-lg bg-surface-subtle border border-border-subtle">
              <Cpu className="h-4 w-4 text-signal-indigo shrink-0" />
              <div>
                <span className="font-semibold text-slate-200">Autonomous LLM Engine:</span>
                <span className="text-slate-400 ml-1">Daily & weekly intelligence dossiers tailored to your role.</span>
              </div>
            </div>

            <div className="flex items-center gap-2.5 p-2.5 rounded-lg bg-surface-subtle border border-border-subtle">
              <Shield className="h-4 w-4 text-emerald-400 shrink-0" />
              <div>
                <span className="font-semibold text-slate-200">Privacy-First Architecture:</span>
                <span className="text-slate-400 ml-1">Local bookmarking and transparent intelligence sources.</span>
              </div>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between pt-3 border-t border-border-subtle text-[11px] text-slate-400">
          <span>Open-Source Intelligence Platform</span>
          <button
            onClick={onClose}
            className="px-3 py-1.5 rounded-lg bg-signal-indigo hover:bg-signal-indigo/90 text-white font-medium shadow-sm transition-all"
          >
            Got it
          </button>
        </div>
      </div>
    </div>
  );
};
