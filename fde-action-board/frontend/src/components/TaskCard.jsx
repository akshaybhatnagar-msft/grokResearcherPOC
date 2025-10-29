import { useState } from 'react';
import { format } from 'date-fns';
import { Calendar, User, TrendingUp, MessageSquare, Send } from 'lucide-react';
import { updateTask, generateNudge } from '../api';

export default function TaskCard({ task, onUpdate }) {
  const [showNudge, setShowNudge] = useState(false);
  const [nudge, setNudge] = useState(null);
  const [loadingNudge, setLoadingNudge] = useState(false);

  const handleStatusChange = async (newStatus) => {
    try {
      await updateTask(task.id, { status: newStatus });
      onUpdate();
    } catch (error) {
      console.error('Error updating task:', error);
    }
  };

  const handleGenerateNudge = async () => {
    setLoadingNudge(true);
    try {
      const response = await generateNudge(task.id);
      setNudge(response.data);
      setShowNudge(true);
    } catch (error) {
      console.error('Error generating nudge:', error);
    } finally {
      setLoadingNudge(false);
    }
  };

  const getImpactColor = (score) => {
    if (score >= 70) return 'text-red-600 bg-red-50';
    if (score >= 50) return 'text-yellow-600 bg-yellow-50';
    return 'text-green-600 bg-green-50';
  };

  const isOverdue = task.due_date && new Date(task.due_date) < new Date() && task.status !== 'done';

  return (
    <div className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-2">
            <h4 className="text-base font-semibold text-gray-900">{task.title}</h4>
            {task.impact_score > 0 && (
              <span className={`px-2 py-1 text-xs font-medium rounded-full ${getImpactColor(task.impact_score)}`}>
                <TrendingUp className="inline w-3 h-3 mr-1" />
                {task.impact_score.toFixed(0)}
              </span>
            )}
            {isOverdue && (
              <span className="px-2 py-1 text-xs font-medium rounded-full bg-red-100 text-red-800">
                OVERDUE
              </span>
            )}
          </div>

          {task.description && (
            <p className="mt-1 text-sm text-gray-600">{task.description}</p>
          )}

          <div className="mt-2 flex flex-wrap gap-3 text-xs text-gray-500">
            {task.assignee && (
              <span className="flex items-center">
                <User className="w-3 h-3 mr-1" />
                {task.assignee.name}
              </span>
            )}
            {task.due_date && (
              <span className="flex items-center">
                <Calendar className="w-3 h-3 mr-1" />
                {format(new Date(task.due_date), 'MMM d, yyyy')}
              </span>
            )}
            {task.workstream && (
              <span className="px-2 py-0.5 bg-gray-100 rounded">
                {task.workstream}
              </span>
            )}
          </div>

          {task.amount_or_kpi && (
            <div className="mt-2 text-xs text-purple-600 font-medium">
              KPI: {task.amount_or_kpi}
            </div>
          )}
        </div>

        <div className="ml-4 flex flex-col space-y-2">
          <select
            value={task.status}
            onChange={(e) => handleStatusChange(e.target.value)}
            className="text-xs border border-gray-300 rounded px-2 py-1 focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="open">Open</option>
            <option value="waiting">Waiting</option>
            <option value="done">Done</option>
          </select>

          <button
            onClick={handleGenerateNudge}
            disabled={loadingNudge}
            className="text-xs bg-primary-600 text-white px-2 py-1 rounded hover:bg-primary-700 disabled:bg-gray-400"
          >
            <Send className="inline w-3 h-3 mr-1" />
            Nudge
          </button>
        </div>
      </div>

      {showNudge && nudge && (
        <div className="mt-4 border-t border-gray-200 pt-4">
          <div className="bg-blue-50 rounded-lg p-4 space-y-3">
            <div>
              <h5 className="text-sm font-semibold text-gray-900 mb-2">Email Subject:</h5>
              <p className="text-sm text-gray-700">{nudge.email_subject}</p>
            </div>
            <div>
              <h5 className="text-sm font-semibold text-gray-900 mb-2">Email Body:</h5>
              <pre className="text-sm text-gray-700 whitespace-pre-wrap font-sans">{nudge.email_body}</pre>
            </div>
            <div>
              <h5 className="text-sm font-semibold text-gray-900 mb-2">Teams Message:</h5>
              <p className="text-sm text-gray-700">{nudge.teams_message}</p>
            </div>
            <button
              onClick={() => setShowNudge(false)}
              className="text-sm text-gray-600 hover:text-gray-900"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
