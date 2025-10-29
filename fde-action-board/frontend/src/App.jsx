import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { Home, Inbox, Users, Upload } from 'lucide-react';
import Dashboard from './components/Dashboard';
import TaskList from './components/TaskList';
import IngestForm from './components/IngestForm';
import AccountView from './components/AccountView';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        {/* Navigation */}
        <nav className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16">
              <div className="flex">
                <div className="flex-shrink-0 flex items-center">
                  <h1 className="text-2xl font-bold text-primary-600">FDE Action Board</h1>
                </div>
                <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
                  <Link
                    to="/"
                    className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-900 border-b-2 border-transparent hover:border-primary-500"
                  >
                    <Home className="w-4 h-4 mr-2" />
                    Dashboard
                  </Link>
                  <Link
                    to="/tasks"
                    className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-900 border-b-2 border-transparent hover:border-primary-500"
                  >
                    <Inbox className="w-4 h-4 mr-2" />
                    All Tasks
                  </Link>
                  <Link
                    to="/accounts"
                    className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-900 border-b-2 border-transparent hover:border-primary-500"
                  >
                    <Users className="w-4 h-4 mr-2" />
                    Accounts
                  </Link>
                  <Link
                    to="/ingest"
                    className="inline-flex items-center px-1 pt-1 text-sm font-medium text-gray-900 border-b-2 border-transparent hover:border-primary-500"
                  >
                    <Upload className="w-4 h-4 mr-2" />
                    Ingest Content
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/tasks" element={<TaskList />} />
            <Route path="/accounts" element={<AccountView />} />
            <Route path="/ingest" element={<IngestForm />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
