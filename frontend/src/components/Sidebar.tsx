import React, { useState, useRef, useEffect } from 'react';
import { 
  FileText, 
  Compass as ExploreIcon, 
  User, 
  Radio, 
  ChevronRight,
  ChevronUp,
  Activity,
  Bookmark,
  Sliders,
  Hash,
  Info
} from 'lucide-react';
import { cn } from '../lib/utils';
import { AboutModal } from './AboutModal';

export type NavTab = 'dashboard' | 'radar' | 'saved' | 'briefings' | 'explore' | 'profile';

interface SidebarProps {
  currentTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  followedCount: number;
  savedCount?: number;
}

export const Sidebar: React.FC<SidebarProps> = ({ 
  currentTab, 
  onSelectTab, 
  followedCount,
  savedCount = 0 
}) => {
  const [isProfileMenuOpen, setIsProfileMenuOpen] = useState(false);
  const [isAboutOpen, setIsAboutOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);

  const navItems: { id: NavTab; label: string; icon: React.ElementType; badge?: string; count?: number }[] = [
    { id: 'dashboard', label: 'Intelligence Desk', icon: Activity },
    { id: 'radar', label: 'Industry Radar', icon: Radio, badge: 'Live' },
    { id: 'saved', label: 'Saved Signals', icon: Bookmark, count: savedCount },
    { id: 'briefings', label: 'Executive Briefings', icon: FileText },
    { id: 'explore', label: 'Explore & Follow', icon: ExploreIcon },
    { id: 'profile', label: 'Profile & Priorities', icon: User },
  ];

  // Handle outside click and Escape key dismissal
  useEffect(() => {
    if (!isProfileMenuOpen) return;

    const handleClickOutside = (e: MouseEvent) => {
      if (
        menuRef.current && 
        !menuRef.current.contains(e.target as Node) &&
        buttonRef.current &&
        !buttonRef.current.contains(e.target as Node)
      ) {
        setIsProfileMenuOpen(false);
      }
    };

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setIsProfileMenuOpen(false);
        buttonRef.current?.focus();
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    document.addEventListener('keydown', handleKeyDown);

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [isProfileMenuOpen]);

  const handleMenuItemClick = (action: () => void) => {
    action();
    setIsProfileMenuOpen(false);
  };

  return (
    <>
      <aside className="w-64 border-r border-border-subtle bg-surface/50 backdrop-blur-xl flex flex-col justify-between shrink-0 h-screen sticky top-0 select-none">
        <div>
          {/* Brand Header */}
          <div className="h-16 flex items-center px-6 border-b border-border-subtle gap-3">
            <div className="h-9 w-9 rounded-lg bg-gradient-to-tr from-signal-indigo to-signal-cyan flex items-center justify-center shadow-lg shadow-indigo-500/20">
              <Radio className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold tracking-tight text-white text-base">SignalOS</span>
                <span className="text-[10px] uppercase font-semibold tracking-wider px-1.5 py-0.5 rounded bg-signal-indigo/20 text-signal-indigo border border-signal-indigo/30">
                  Core v0.1
                </span>
              </div>
              <p className="text-[11px] text-slate-400">Personal Industry Intelligence</p>
            </div>
          </div>

          {/* Navigation Section */}
          <div className="px-3 py-6">
            <div className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider px-3 mb-2">
              Intelligence Matrix
            </div>
            <nav className="space-y-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                const isActive = currentTab === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => onSelectTab(item.id)}
                    className={cn(
                      "w-full flex items-center justify-between px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all group",
                      isActive
                        ? "bg-signal-indigo/15 text-white border border-signal-indigo/30 shadow-sm shadow-indigo-500/10"
                        : "text-slate-400 hover:text-slate-200 hover:bg-surface-hover"
                    )}
                  >
                    <div className="flex items-center gap-3">
                      <Icon className={cn("h-4 w-4 transition-colors", isActive ? "text-signal-cyan" : "text-slate-400 group-hover:text-slate-200")} />
                      <span>{item.label}</span>
                    </div>
                    {item.badge && (
                      <span className="text-[10px] font-semibold tracking-wide uppercase px-1.5 py-0.2 rounded bg-signal-cyan/15 text-signal-cyan border border-signal-cyan/30">
                        {item.badge}
                      </span>
                    )}
                    {typeof item.count === 'number' && (
                      <span className={cn(
                        "text-[10px] font-mono px-1.5 py-0.5 rounded transition-colors",
                        isActive
                          ? "bg-signal-cyan/20 text-signal-cyan border border-signal-cyan/30 font-semibold"
                          : "bg-surface-subtle text-slate-400 group-hover:text-slate-200"
                      )}>
                        {item.count}
                      </span>
                    )}
                  </button>
                );
              })}
            </nav>
          </div>

          {/* Active Subscriptions Summary */}
          <div className="px-4 py-3 mx-3 rounded-lg bg-surface-subtle/80 border border-border-subtle">
            <div className="flex items-center justify-between text-xs mb-1.5">
              <span className="text-slate-400">Tracked Topics</span>
              <span className="font-semibold text-signal-cyan">{followedCount} Active</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div className="bg-gradient-to-r from-signal-indigo to-signal-cyan h-1.5 rounded-full" style={{ width: `${Math.min(100, followedCount * 25)}%` }}></div>
            </div>
            <p className="text-[10px] text-slate-400 mt-2">
              AI synthesis engine automatically customizes briefings to these signals.
            </p>
          </div>
        </div>

        {/* Footer Profile Section with Interactive Popover Menu */}
        <div className="p-3 border-t border-border-subtle relative">
          {/* Dropdown Menu Popup */}
          {isProfileMenuOpen && (
            <div
              ref={menuRef}
              role="menu"
              aria-orientation="vertical"
              aria-labelledby="profile-menu-button"
              className="absolute bottom-[calc(100%+8px)] left-3 right-3 rounded-xl border border-border-subtle bg-surface-card p-1.5 shadow-2xl backdrop-blur-xl z-40 animate-in fade-in zoom-in-95 duration-150"
            >
              <div className="px-3 py-2 border-b border-border-subtle/60 mb-1">
                <div className="text-xs font-semibold text-white">Alex Chen</div>
                <div className="text-[11px] text-slate-400 truncate">alex.chen@signalos.dev</div>
              </div>

              <div className="space-y-0.5">
                <button
                  type="button"
                  role="menuitem"
                  onClick={() => handleMenuItemClick(() => onSelectTab('profile'))}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-slate-300 hover:text-white hover:bg-surface-hover transition-colors"
                >
                  <User className="h-3.5 w-3.5 text-signal-cyan" />
                  <span>My Profile</span>
                </button>

                <button
                  type="button"
                  role="menuitem"
                  onClick={() => handleMenuItemClick(() => onSelectTab('profile'))}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-slate-300 hover:text-white hover:bg-surface-hover transition-colors"
                >
                  <Sliders className="h-3.5 w-3.5 text-signal-indigo" />
                  <span>Profile & Priorities</span>
                </button>

                <button
                  type="button"
                  role="menuitem"
                  onClick={() => handleMenuItemClick(() => onSelectTab('explore'))}
                  className="w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium text-slate-300 hover:text-white hover:bg-surface-hover transition-colors"
                >
                  <div className="flex items-center gap-2.5">
                    <Hash className="h-3.5 w-3.5 text-emerald-400" />
                    <span>Tracked Topics</span>
                  </div>
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-surface-subtle text-signal-cyan border border-border-subtle">
                    {followedCount}
                  </span>
                </button>

                <div className="border-t border-border-subtle/60 my-1"></div>

                <button
                  type="button"
                  role="menuitem"
                  onClick={() => handleMenuItemClick(() => setIsAboutOpen(true))}
                  className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium text-slate-300 hover:text-white hover:bg-surface-hover transition-colors"
                >
                  <Info className="h-3.5 w-3.5 text-slate-400" />
                  <span>About SignalOS</span>
                </button>
              </div>
            </div>
          )}

          {/* Trigger Button */}
          <button 
            ref={buttonRef}
            id="profile-menu-button"
            type="button"
            aria-haspopup="true"
            aria-expanded={isProfileMenuOpen}
            onClick={() => setIsProfileMenuOpen(!isProfileMenuOpen)}
            className={cn(
              "w-full flex items-center justify-between p-2 rounded-lg transition-all text-left border focus:outline-none focus:ring-1 focus:ring-signal-cyan",
              isProfileMenuOpen 
                ? "bg-surface-hover border-signal-indigo/40 shadow-sm"
                : "border-transparent hover:bg-surface-hover hover:border-border-subtle"
            )}
          >
            <div className="flex items-center gap-3 min-w-0">
              <div className="h-8 w-8 shrink-0 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-xs font-bold text-white shadow">
                AC
              </div>
              <div className="truncate min-w-0">
                <div className="text-xs font-semibold text-white truncate">Alex Chen</div>
                <div className="text-[11px] text-slate-400 truncate">Staff AI Architect</div>
              </div>
            </div>
            {isProfileMenuOpen ? (
              <ChevronUp className="h-4 w-4 text-signal-cyan shrink-0 transition-transform duration-150" />
            ) : (
              <ChevronRight className="h-4 w-4 text-slate-400 shrink-0 transition-transform duration-150" />
            )}
          </button>
        </div>
      </aside>

      {/* About Modal */}
      <AboutModal
        isOpen={isAboutOpen}
        onClose={() => setIsAboutOpen(false)}
      />
    </>
  );
};
