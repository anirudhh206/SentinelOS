import { useEffect, useState } from 'react';
import { TrendingUp, Filter, Download } from 'lucide-react';
import { getPredictions } from '../utils/api';
import toast from 'react-hot-toast';

export default function Predictions() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPredictions();
  }, []);

  const loadPredictions = async () => {
    try {
      const response = await getPredictions({ limit: 50 });
      setPredictions(response.data.predictions || []);
      toast.success('Predictions loaded');
    } catch (error) {
      console.error('Failed to load predictions:', error);
      toast.error('Failed to load predictions');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-blue-400"></div>
      </div>
    );
  }

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">All Predictions</h1>
          <p className="text-slate-400">Complete prediction history and analysis</p>
        </div>
        <div className="flex space-x-3">
          <button className="bg-slate-800/50 hover:bg-slate-700/50 text-slate-300 px-4 py-2 rounded-lg flex items-center space-x-2 transition-all border border-slate-700/50">
            <Filter className="w-4 h-4" />
            <span>Filter</span>
          </button>
          <button className="bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 px-4 py-2 rounded-lg flex items-center space-x-2 transition-all border border-blue-500/30">
            <Download className="w-4 h-4" />
            <span>Export</span>
          </button>
        </div>
      </div>

      {/* Predictions Table */}
      <div className="bg-slate-800/50 backdrop-blur-lg rounded-xl border border-slate-700/50 overflow-hidden">
        <table className="w-full">
          <thead className="bg-slate-900/50 border-b border-slate-700/50">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Location</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Type</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Risk</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Confidence</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Lead Time</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Status</th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase">Created</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700/50">
            {predictions.map((pred) => (
              <tr key={pred.id} className="hover:bg-slate-700/30 transition-colors">
                <td className="px-6 py-4 text-sm text-white font-medium">{pred.location_name}</td>
                <td className="px-6 py-4 text-sm text-slate-300 capitalize">{pred.disaster_type}</td>
                <td className="px-6 py-4">
                  <span className={`text-sm font-semibold ${
                    pred.risk_score >= 70 ? 'text-red-400' :
                    pred.risk_score >= 40 ? 'text-yellow-400' :
                    'text-green-400'
                  }`}>
                    {pred.risk_score}/100
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-slate-300">{(pred.confidence * 100).toFixed(0)}%</td>
                <td className="px-6 py-4 text-sm text-slate-300">{pred.lead_time_hours}h</td>
                <td className="px-6 py-4">
                  <span className={`text-xs px-2 py-1 rounded-full border ${
                    pred.risk_level === 'CRITICAL' ? 'bg-red-500/20 text-red-300 border-red-500/50' :
                    pred.risk_level === 'HIGH' ? 'bg-orange-500/20 text-orange-300 border-orange-500/50' :
                    pred.risk_level === 'MEDIUM' ? 'bg-yellow-500/20 text-yellow-300 border-yellow-500/50' :
                    'bg-green-500/20 text-green-300 border-green-500/50'
                  }`}>
                    {pred.risk_level}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-slate-400">
                  {new Date(pred.created_at).toLocaleDateString()}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {predictions.length === 0 && (
          <div className="text-center py-16">
            <TrendingUp className="w-16 h-16 text-slate-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-slate-300 mb-2">No Predictions Yet</h3>
            <p className="text-slate-400">Create your first prediction to get started</p>
          </div>
        )}
      </div>
    </div>
  );
}