'use client';

import { useState } from 'react';
import { Plus } from 'lucide-react';

export default function ProjectsPage() {
  const [projects, setProjects] = useState([
    { id: 1, name: 'Website Redesign', status: 'active', tasks: 12 },
    { id: 2, name: 'Mobile App', status: 'planning', tasks: 8 },
    { id: 3, name: 'API Integration', status: 'completed', tasks: 15 },
  ]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">Projects</h1>
            <p className="text-slate-400">Manage your team projects</p>
          </div>
          <button className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold flex items-center gap-2 transition">
            <Plus className="w-5 h-5" />
            New Project
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((project) => (
            <div
              key={project.id}
              className="bg-slate-800 border border-slate-700 rounded-lg p-6 hover:border-slate-600 transition cursor-pointer"
            >
              <h3 className="text-xl font-semibold mb-2">{project.name}</h3>
              <div className="flex justify-between items-center text-sm text-slate-400">
                <span className="bg-slate-700 px-3 py-1 rounded">
                  {project.status}
                </span>
                <span>{project.tasks} tasks</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}