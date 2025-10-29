import { useState, useEffect } from 'react';
import { getTasksByAccount } from '../api';
import { Building2, TrendingUp } from 'lucide-react';
import TaskCard from './TaskCard';

export default function AccountView() {
  const [tasksByAccount, setTasksByAccount] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedAccount, setSelectedAccount] = useState(null);

  useEffect(() => {
    loadAccounts();
  }, []);

  const loadAccounts = async () => {
    try {
      const response = await getTasksByAccount();
      setTasksByAccount(response.data);
      if (response.data.length > 0) {
        setSelectedAccount(response.data[0]);
      }
    } catch (error) {
      console.error('Error loading accounts:', error);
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

  if (tasksByAccount.length === 0) {
    return (
      <div className="text-center py-12 bg-white rounded-lg shadow">
        <Building2 className="mx-auto h-12 w-12 text-gray-400" />
        <p className="mt-4 text-gray-500">No accounts found. Start by ingesting content!</p>
      </div>
    );
  }

  return (
    <div className="flex space-x-6">
      {/* Account List */}
      <div className="w-64 flex-shrink-0">
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Accounts</h3>
          <div className="space-y-2">
            {tasksByAccount.map((accountData) => (
              <button
                key={accountData.account.id}
                onClick={() => setSelectedAccount(accountData)}
                className={`w-full text-left px-3 py-2 rounded-md transition-colors ${
                  selectedAccount?.account.id === accountData.account.id
                    ? 'bg-primary-100 text-primary-900'
                    : 'hover:bg-gray-100'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-medium">{accountData.account.name}</span>
                  <span className={`px-2 py-0.5 rounded-full text-xs ${
                    accountData.account.star_level === 'gold' ? 'bg-yellow-100 text-yellow-800' :
                    accountData.account.star_level === 'silver' ? 'bg-gray-100 text-gray-800' :
                    'bg-orange-100 text-orange-800'
                  }`}>
                    {accountData.account.star_level === 'gold' ? '⭐' :
                     accountData.account.star_level === 'silver' ? '⚪' : '🟤'}
                  </span>
                </div>
                <div className="mt-1 text-xs text-gray-500">
                  {accountData.open_count} open · {accountData.done_count} done
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Account Details */}
      {selectedAccount && (
        <div className="flex-1">
          <div className="bg-white rounded-lg shadow">
            <div className="px-6 py-4 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">
                    {selectedAccount.account.name}
                  </h2>
                  <div className="mt-2 flex items-center space-x-4 text-sm">
                    <span className={`px-3 py-1 rounded-full font-medium ${
                      selectedAccount.account.star_level === 'gold' ? 'bg-yellow-100 text-yellow-800' :
                      selectedAccount.account.star_level === 'silver' ? 'bg-gray-100 text-gray-800' :
                      'bg-orange-100 text-orange-800'
                    }`}>
                      {selectedAccount.account.star_level.toUpperCase()}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Stats */}
            <div className="px-6 py-4 bg-gray-50 border-b border-gray-200">
              <div className="grid grid-cols-4 gap-4">
                <div>
                  <div className="text-2xl font-bold text-gray-900">
                    {selectedAccount.open_count}
                  </div>
                  <div className="text-xs text-gray-500">Open</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-yellow-600">
                    {selectedAccount.waiting_count}
                  </div>
                  <div className="text-xs text-gray-500">Waiting</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-red-600">
                    {selectedAccount.at_risk_count}
                  </div>
                  <div className="text-xs text-gray-500">At Risk</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-green-600">
                    {selectedAccount.done_count}
                  </div>
                  <div className="text-xs text-gray-500">Done</div>
                </div>
              </div>
            </div>

            {/* Tasks */}
            <div className="p-6">
              {selectedAccount.tasks.length === 0 ? (
                <p className="text-gray-500 text-center py-8">No tasks for this account</p>
              ) : (
                <div className="space-y-4">
                  {/* Group by workstream */}
                  {(() => {
                    const workstreams = {};
                    selectedAccount.tasks.forEach(task => {
                      const ws = task.workstream || 'Other';
                      if (!workstreams[ws]) workstreams[ws] = [];
                      workstreams[ws].push(task);
                    });

                    return Object.entries(workstreams).map(([workstream, tasks]) => (
                      <div key={workstream}>
                        <h3 className="text-sm font-semibold text-gray-700 mb-3 flex items-center">
                          <TrendingUp className="w-4 h-4 mr-2" />
                          {workstream}
                        </h3>
                        <div className="space-y-3 pl-6">
                          {tasks
                            .sort((a, b) => b.impact_score - a.impact_score)
                            .map(task => (
                              <TaskCard key={task.id} task={task} onUpdate={loadAccounts} />
                            ))}
                        </div>
                      </div>
                    ));
                  })()}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
