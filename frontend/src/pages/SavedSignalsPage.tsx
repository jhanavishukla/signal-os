import React, { useMemo, useState } from 'react';
import { Bookmark, Radio, Search, ArrowRight, ArrowUpDown } from 'lucide-react';
import { IntelligenceDevelopment } from '../types';
import { DevelopmentCard } from '../components/DevelopmentCard';
import { useBookmarks } from '../hooks/useBookmarks';
import { useToast } from '../context/ToastContext';
import { NavTab } from '../components/Sidebar';

interface SavedSignalsPageProps {
  developments: IntelligenceDevelopment[];
  onNavigate: (tab: NavTab) => void;
  onBookmarkChange?: () => void;
}

export const SavedSignalsPage: React.FC<SavedSignalsPageProps> = ({
  developments,
  onNavigate,
  onBookmarkChange
}) => {
  const toast = useToast();
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState<'relevance' | 'importance' | 'recent'>('recent');

  const handleBookmarkNotification = (isSaved: boolean) => {
    if (isSaved) {
      toast.success('Signal saved successfully');
    } else {
      toast.info('Bookmark removed');
    }
    if (onBookmarkChange) {
      onBookmarkChange();
    }
  };

  const { bookmarkedIds, isBookmarked, toggleBookmark } = useBookmarks(handleBookmarkNotification);

  // Filter bookmarked developments
  const savedDevelopments = useMemo(() => {
    return developments.filter((dev) => bookmarkedIds.includes(dev.id));
  }, [developments, bookmarkedIds]);

  // Filter by search query and sort
  const filteredDevelopments = useMemo(() => {
    return savedDevelopments
      .filter((dev) => {
        if (!searchQuery.trim()) return true;
        const q = searchQuery.toLowerCase();
        const matchTitle = (dev.title || '').toLowerCase().includes(q);
        const matchSummary = (dev.summary || '').toLowerCase().includes(q);
        const matchIndustry = (dev.industry_name || '').toLowerCase().includes(q);
        const matchTopic = (dev.topic_name || '').toLowerCase().includes(q);
        return matchTitle || matchSummary || matchIndustry || matchTopic;
      })
      .sort((a, b) => {
        if (sortBy === 'relevance') return b.relevance_score - a.relevance_score;
        if (sortBy === 'importance') return b.importance_score - a.importance_score;
        return new Date(b.published_at).getTime() - new Date(a.published_at).getTime();
      });
  }, [savedDevelopments, searchQuery, sortBy]);

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-border-subtle pb-6">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Bookmark className="h-5 w-5 text-signal-cyan fill-signal-cyan/20" />
            <h1 className="text-2xl font-bold tracking-tight text-white">Saved Signals</h1>
            <span className="text-[10px] font-semibold tracking-wide uppercase px-2 py-0.5 rounded-full bg-signal-cyan/15 text-signal-cyan border border-signal-cyan/30">
              {savedDevelopments.length} {savedDevelopments.length === 1 ? 'Signal' : 'Signals'}
            </span>
          </div>
          <p className="text-sm text-slate-400">
            Your personal archive of bookmarked strategic breakthroughs, research papers, and verified developments.
          </p>
        </div>

        {savedDevelopments.length > 0 && (
          <div className="flex items-center gap-3">
            {/* Search Input */}
            <div className="relative w-full md:w-64">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
              <input
                type="text"
                placeholder="Search saved signals..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-4 py-2 rounded-lg bg-surface-card border border-border-subtle text-sm text-slate-200 placeholder-slate-400 focus:outline-none focus:border-signal-cyan transition-colors"
              />
            </div>

            {/* Sort Selector */}
            <div className="flex items-center gap-2">
              <ArrowUpDown className="h-3.5 w-3.5 text-slate-400" />
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as any)}
                className="bg-surface-subtle border border-border-subtle rounded-md px-2 py-1.5 text-xs text-slate-200 focus:outline-none"
              >
                <option value="recent">Most Recent</option>
                <option value="importance">Strategic Impact</option>
                <option value="relevance">Profile Match</option>
              </select>
            </div>
          </div>
        )}
      </div>

      {/* Main Content Area */}
      {savedDevelopments.length === 0 ? (
        <div className="flex flex-col items-center justify-center text-center py-20 px-6 rounded-2xl border border-dashed border-border-subtle bg-surface-card/40 backdrop-blur-sm animate-in fade-in duration-300">
          <div className="relative mb-5">
            <div className="h-16 w-16 rounded-2xl bg-surface-subtle border border-border-subtle flex items-center justify-center shadow-lg shadow-cyan-950/20">
              <Bookmark className="h-8 w-8 text-signal-cyan/60" />
            </div>
            <span className="absolute -top-1 -right-1 h-3 w-3 rounded-full bg-signal-cyan animate-ping"></span>
          </div>

          <h3 className="text-lg font-bold text-slate-100 mb-2 tracking-tight">
            No saved signals yet
          </h3>

          <p className="text-sm text-slate-400 max-w-md leading-relaxed mb-8">
            Bookmark interesting intelligence developments, architecture shifts, and research breakthroughs while browsing the Industry Radar or Dashboard to review them here anytime.
          </p>

          <button
            onClick={() => onNavigate('radar')}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-signal-indigo hover:bg-signal-indigo/90 text-white text-xs font-semibold shadow-lg shadow-indigo-500/25 transition-all"
          >
            <Radio className="h-3.5 w-3.5 text-signal-cyan" />
            <span>Explore Industry Radar</span>
            <ArrowRight className="h-3.5 w-3.5 ml-0.5" />
          </button>
        </div>
      ) : filteredDevelopments.length === 0 ? (
        <div className="text-center py-16 rounded-xl border border-dashed border-border-subtle bg-surface-card/40">
          <Search className="h-8 w-8 text-slate-400 mx-auto mb-3" />
          <h3 className="text-sm font-semibold text-slate-200">No matching saved signals</h3>
          <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
            Try adjusting your search query or clear the filter to view all bookmarked items.
          </p>
          <button
            onClick={() => setSearchQuery('')}
            className="mt-4 px-3 py-1.5 rounded-lg bg-surface-subtle text-signal-cyan border border-signal-cyan/30 text-xs font-semibold hover:bg-surface-hover"
          >
            Clear Search
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-400 px-1">
            <span>
              Showing <strong className="text-white">{filteredDevelopments.length}</strong> bookmarked {filteredDevelopments.length === 1 ? 'development' : 'developments'}
            </span>
            <span className="text-[11px] text-slate-400">
              Click the bookmark icon on any card to remove it from this collection.
            </span>
          </div>

          <div className="space-y-4">
            {filteredDevelopments.map((dev) => (
              <DevelopmentCard
                key={dev.id}
                development={dev}
                isBookmarked={isBookmarked(dev.id)}
                onToggleBookmark={toggleBookmark}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
