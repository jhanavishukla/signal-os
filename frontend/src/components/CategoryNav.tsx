import React from 'react';
import {
  Layers,
  Cpu,
  Laptop,
  Briefcase,
  Coins,
  ShieldAlert,
  FlaskConical,
  Code2
} from 'lucide-react';
import { cn } from '../lib/utils';

export type CategoryId =
  | 'all'
  | 'ai'
  | 'technology'
  | 'startups'
  | 'finance'
  | 'cybersecurity'
  | 'science'
  | 'opensource';

export interface CategoryItem {
  id: CategoryId;
  label: string;
  icon: React.ElementType;
}

export const CATEGORIES: CategoryItem[] = [
  { id: 'all', label: 'All Updates', icon: Layers },
  { id: 'ai', label: 'Artificial Intelligence', icon: Cpu },
  { id: 'technology', label: 'Technology', icon: Laptop },
  { id: 'startups', label: 'Startups & Business', icon: Briefcase },
  { id: 'finance', label: 'Finance', icon: Coins },
  { id: 'cybersecurity', label: 'Cybersecurity', icon: ShieldAlert },
  { id: 'science', label: 'Science', icon: FlaskConical },
  { id: 'opensource', label: 'Open Source', icon: Code2 },
];

interface CategoryNavProps {
  selectedCategory: CategoryId;
  onSelectCategory: (category: CategoryId) => void;
  itemCounts?: Partial<Record<CategoryId, number>>;
}

export const CategoryNav: React.FC<CategoryNavProps> = ({
  selectedCategory,
  onSelectCategory,
  itemCounts = {}
}) => {
  return (
    <div className="w-full">
      <div className="flex items-center gap-1.5 overflow-x-auto pb-2 scrollbar-none scroll-smooth">
        {CATEGORIES.map((cat) => {
          const Icon = cat.icon;
          const isSelected = selectedCategory === cat.id;
          const count = itemCounts[cat.id];

          return (
            <button
              key={cat.id}
              onClick={() => onSelectCategory(cat.id)}
              className={cn(
                "inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap transition-all duration-150 select-none group border",
                isSelected
                  ? "bg-signal-indigo text-white border-signal-indigo shadow-sm shadow-indigo-500/20 font-semibold"
                  : "bg-surface-card text-slate-400 border-border-subtle hover:text-slate-200 hover:bg-surface-hover hover:border-slate-700/80"
              )}
              aria-pressed={isSelected}
            >
              <Icon
                className={cn(
                  "h-3.5 w-3.5 transition-colors",
                  isSelected
                    ? "text-signal-cyan"
                    : "text-slate-400 group-hover:text-slate-200"
                )}
              />
              <span>{cat.label}</span>
              {typeof count === 'number' && (
                <span
                  className={cn(
                    "text-[10px] font-mono px-1.5 py-0.2 rounded",
                    isSelected
                      ? "bg-white/15 text-white"
                      : "bg-surface-subtle text-slate-400 group-hover:text-slate-300"
                  )}
                >
                  {count}
                </span>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
};
