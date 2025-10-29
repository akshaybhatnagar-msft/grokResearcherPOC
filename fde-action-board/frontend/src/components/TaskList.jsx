import { useState, useEffect } from 'react';
import { getTasks } from '../api';
import TaskCard from './TaskCard';
import { Filter } from 'lucide-react';

export default function TaskList() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    status: '',
    sortBy: 'impact',
  });

  useEffect(() => {
    loadTasks();
  }, [filters]);

  const loadTasks = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filters.status) params.status = filters.status;

      const response = await getTasks(params);
      let tasksData = response.data;

      // Sort tasks
      if (filters.sortBy === 'impact') {
        tasksData.sort((a, b) => b.impact_score - a.impact_score);
      } else if (filters.sortBy === 'due_date') {
        tasksData.sort((a, b) => {
          if (!a.due_date) return 1;
          if (!b.due_date) return -1;
          return new Date(a.due_date) - new Date(b.due_date);
        });
      }

      setTasks(tasksData);
    } catch (error) {
      console.error('Error loading tasks:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">All Tasks</h2>

        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <Filter className="w-4 h-4 text-gray-500" />
            <select
              value={filters.status}
              onChange={(e) => setFilters({ ...filters, status: e.target.value })}
              className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="">All Status</option>
              <option value="open">Open</option>
              <option value="waiting">Waiting</option>
              <option value="done">Done</option>
            </select>
          </div>

          <select
            value={filters.sortBy}
            onChange={(e) => setFilters({ ...filters, sortBy: e.target.value })}
            className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="impact">Sort by Impact</option>
            <option value="due_date">Sort by Due Date</option>
            <option value="created_at">Sort by Created</option>
          </select>
        </div>
      </div>

      {tasks.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow">
          <p className="text-gray-500">No tasks found.</p>
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow p-6 space-y-4">
          {tasks.map(task => (
            <TaskCard key={task.id} task={task} onUpdate={loadTasks} />
          ))}
        </div>
      )}
    </div>
  );
}
