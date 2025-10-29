import { useState, useEffect } from 'react';
import { getDashboardStats, getTasksByAccount } from '../api';
import { AlertCircle, Clock, CheckCircle, TrendingUp } from 'lucide-react';
import TaskCard from './TaskCard';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [tasksByAccount, setTasksByAccount] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      const [statsRes, tasksRes] = await Promise.all([
        getDashboardStats(),
        getTasksByAccount()
      ]);
      setStats(statsRes.data);
      setTasksByAccount(tasksRes.data);
    } catch (error) {
      console.error('Error loading dashboard:', error);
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
      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          title="Overdue"
          value={stats?.overdue_tasks || 0}
          icon={AlertCircle}
          color="red"
        />
        <StatCard
          title="This Week"
          value={stats?.this_week_tasks || 0}
          icon={Clock}
          color="yellow"
        />
        <StatCard
          title="High Impact"
          value={stats?.high_impact_tasks || 0}
          icon={TrendingUp}
          color="purple"
        />
        <StatCard
          title="Completed"
          value={stats?.done_tasks || 0}
          icon={CheckCircle}
          color="green"
        />
      </div>

      {/* Tasks by Account */}
      <div className="space-y-6">
        <h2 className="text-2xl font-bold text-gray-900">Tasks by Account</h2>

        {tasksByAccount.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-lg shadow">
            <p className="text-gray-500">No tasks found. Start by ingesting content!</p>
          </div>
        ) : (
          tasksByAccount.map((accountData) => (
            <div key={accountData.account.id} className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      {accountData.account.name}
                    </h3>
                    <div className="mt-1 flex items-center space-x-4 text-sm">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        accountData.account.star_level === 'gold' ? 'bg-yellow-100 text-yellow-800' :
                        accountData.account.star_level === 'silver' ? 'bg-gray-100 text-gray-800' :
                        'bg-orange-100 text-orange-800'
                      }`}>
                        {accountData.account.star_level.toUpperCase()}
                      </span>
                      <span className="text-gray-500">
                        {accountData.open_count} open
                      </span>
                      <span className="text-gray-500">
                        {accountData.waiting_count} waiting
                      </span>
                      {accountData.at_risk_count > 0 && (
                        <span className="text-red-600 font-medium">
                          {accountData.at_risk_count} at risk
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              <div className="p-6">
                {accountData.tasks.filter(t => t.status !== 'done').length === 0 ? (
                  <p className="text-gray-500 text-center py-4">All tasks completed!</p>
                ) : (
                  <div className="space-y-3">
                    {accountData.tasks
                      .filter(t => t.status !== 'done')
                      .sort((a, b) => b.impact_score - a.impact_score)
                      .slice(0, 5)
                      .map(task => (
                        <TaskCard key={task.id} task={task} onUpdate={loadDashboard} />
                      ))}
                    {accountData.tasks.filter(t => t.status !== 'done').length > 5 && (
                      <p className="text-sm text-gray-500 text-center pt-2">
                        + {accountData.tasks.filter(t => t.status !== 'done').length - 5} more tasks
                      </p>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

function StatCard({ title, value, icon: Icon, color }) {
  const colorClasses = {
    red: 'bg-red-100 text-red-600',
    yellow: 'bg-yellow-100 text-yellow-600',
    purple: 'bg-purple-100 text-purple-600',
    green: 'bg-green-100 text-green-600',
  };

  return (
    <div className="bg-white overflow-hidden shadow rounded-lg">
      <div className="p-5">
        <div className="flex items-center">
          <div className={`flex-shrink-0 rounded-md p-3 ${colorClasses[color]}`}>
            <Icon className="h-6 w-6" />
          </div>
          <div className="ml-5 w-0 flex-1">
            <dl>
              <dt className="text-sm font-medium text-gray-500 truncate">{title}</dt>
              <dd className="text-3xl font-semibold text-gray-900">{value}</dd>
            </dl>
          </div>
        </div>
      </div>
    </div>
  );
}
