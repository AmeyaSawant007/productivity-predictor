'use client';

import { PersonasResponse } from '@/lib/types';
import { Card } from '@/components/ui/card';

interface PersonaCardsProps {
  personas: PersonasResponse;
}

const personaIcons = {
  'Overloaded Multitasker': '⚙️',
  'Night Owl Operator': '🦉',
  'Balanced Performer': '⚖️',
  'Deep Work Specialist': '🧠',
};

const personaColors = {
  'Overloaded Multitasker': 'from-red-500 to-orange-500',
  'Night Owl Operator': 'from-indigo-500 to-purple-500',
  'Balanced Performer': 'from-emerald-500 to-teal-500',
  'Deep Work Specialist': 'from-cyan-500 to-blue-500',
};

export function PersonaCards({ personas }: PersonaCardsProps) {
  return (
    <div className="space-y-6">
      {/* Dominant Persona Badge */}
      {personas.dominant_persona && (
        <div className="relative">
          <div className="absolute inset-0 bg-gradient-to-r from-slate-700 to-slate-700/30 rounded-lg blur" />
          <Card className="relative bg-gradient-to-r from-slate-900/80 to-slate-800/80 border-slate-600/50">
            <div className="p-6">
              <p className="text-xs text-slate-400 mb-2">DOMINANT PERSONA</p>
              <h3 className="text-2xl font-bold text-slate-50">{personas.dominant_persona}</h3>
              <p className="text-sm text-slate-400 mt-2">This persona best describes your current digital behavior</p>
            </div>
          </Card>
        </div>
      )}

      {/* Persona Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {personas.top_personas.map((persona, index) => (
          <Card
            key={persona.name}
            className={`bg-slate-800/50 border-slate-700/50 overflow-hidden hover:border-slate-600/50 transition-all duration-300 hover:shadow-lg`}
          >
            <div className="p-6">
              {/* Rank Badge */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-2">
                  <span className="text-3xl">
                    {personaIcons[persona.name as keyof typeof personaIcons] || '👤'}
                  </span>
                  <div>
                    <p className="text-xs text-slate-500">#{index + 1} Match</p>
                    <h4 className="text-lg font-bold text-slate-50">{persona.name}</h4>
                  </div>
                </div>
              </div>

              {/* Match Percentage */}
              <div className="mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm text-slate-400">Match Score</span>
                  <span className="text-2xl font-bold text-slate-50">
                    {persona.match_percentage.toFixed(0)}%
                  </span>
                </div>
                <div className="w-full bg-slate-700/50 rounded-full h-2">
                  <div
                    className={`bg-gradient-to-r ${personaColors[persona.name as keyof typeof personaColors]} h-2 rounded-full transition-all duration-500`}
                    style={{ width: `${persona.match_percentage}%` }}
                  />
                </div>
              </div>

              {/* Traits */}
              <div className="space-y-2">
                <p className="text-xs text-slate-500 font-semibold">Key Traits</p>
                <div className="flex flex-wrap gap-2">
                  {persona.traits.map((trait) => (
                    <span
                      key={trait}
                      className="inline-block bg-slate-700/50 text-slate-300 text-xs px-2.5 py-1 rounded-full"
                    >
                      {trait}
                    </span>
                  ))}
                </div>
              </div>

              {/* Explanation */}
              <div className="mt-4 pt-4 border-t border-slate-700/50">
                <p className="text-xs text-slate-400">{persona.explanation}</p>
              </div>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
}
