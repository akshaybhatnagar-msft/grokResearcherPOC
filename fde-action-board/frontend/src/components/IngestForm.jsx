import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ingestContent } from '../api';
import { Upload, CheckCircle } from 'lucide-react';

export default function IngestForm() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    content: '',
    source_type: 'meeting',
    source_title: '',
    source_ref: '',
    account_name: '',
  });
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await ingestContent(formData);
      setResult(response.data);

      // Reset form
      setFormData({
        content: '',
        source_type: 'meeting',
        source_title: '',
        source_ref: '',
        account_name: '',
      });

      // Show success message for 2 seconds, then navigate
      setTimeout(() => {
        navigate('/');
      }, 2000);
    } catch (error) {
      console.error('Error ingesting content:', error);
      alert('Error ingesting content. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center mb-6">
          <Upload className="w-6 h-6 text-primary-600 mr-2" />
          <h2 className="text-2xl font-bold text-gray-900">Ingest Content</h2>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Source Type
            </label>
            <select
              name="source_type"
              value={formData.source_type}
              onChange={handleChange}
              required
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="meeting">Meeting</option>
              <option value="email">Email</option>
              <option value="chat">Chat</option>
              <option value="doc">Document</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Source Title *
            </label>
            <input
              type="text"
              name="source_title"
              value={formData.source_title}
              onChange={handleChange}
              required
              placeholder="e.g., Unilever/Microsoft FDE Use Case Deep Dive"
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Account Name
            </label>
            <input
              type="text"
              name="account_name"
              value={formData.account_name}
              onChange={handleChange}
              placeholder="e.g., Unilever, Truist, McKesson"
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
            <p className="mt-1 text-sm text-gray-500">
              Optional: Will be auto-detected if mentioned in content
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Source Reference URL
            </label>
            <input
              type="text"
              name="source_ref"
              value={formData.source_ref}
              onChange={handleChange}
              placeholder="e.g., Teams meeting link or email URL"
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Content *
            </label>
            <textarea
              name="content"
              value={formData.content}
              onChange={handleChange}
              required
              rows={12}
              placeholder="Paste meeting transcript, email thread, or document content here..."
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono text-sm"
            />
            <p className="mt-1 text-sm text-gray-500">
              The AI will extract action items, tasks, and follow-ups from this content
            </p>
          </div>

          <div className="flex items-center justify-between pt-4 border-t border-gray-200">
            <button
              type="button"
              onClick={() => navigate('/')}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-6 py-2 text-sm font-medium text-white bg-primary-600 rounded-md hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {loading ? 'Processing...' : 'Extract Tasks'}
            </button>
          </div>
        </form>

        {result && (
          <div className="mt-6 p-4 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-start">
              <CheckCircle className="w-5 h-5 text-green-600 mt-0.5 mr-3" />
              <div>
                <h3 className="text-sm font-semibold text-green-900">Success!</h3>
                <p className="mt-1 text-sm text-green-700">
                  Extracted {result.created_tasks.length} tasks from the content.
                  Redirecting to dashboard...
                </p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Example Content */}
      <div className="mt-8 bg-blue-50 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">Example Content</h3>
        <p className="text-sm text-gray-600 mb-4">
          Here's an example of content you can paste to extract tasks:
        </p>
        <div className="bg-white rounded border border-blue-200 p-4">
          <pre className="text-xs text-gray-700 whitespace-pre-wrap font-mono">
{`Meeting: Unilever/Microsoft FDE Use Case Deep Dive - Trade Claims
Attendees: Vik Singh, Sharoon Srivastava, Navid Azimi

Discussion: North America trade claims automation targeting €90M reduction

Key Points:
- Focus on Target and Amazon as MVP retailers
- Need data access to claims system
- Track CWA (Claims With Amazon) and overdue debt metrics
- Workshop scheduled for process walkthrough

Action Items:
1. Sharoon to coordinate data access with IT team by next week
2. Navid to prepare KPI dashboard mockup showing CWA and overdue debt
3. Schedule follow-up meeting in 2 weeks to review progress
4. Vik to align internal team on account strategy`}
          </pre>
        </div>
      </div>
    </div>
  );
}
