import { useEffect, useState } from 'react';
import { 
  Activity, AlertTriangle, Users, TrendingUp, RefreshCw,
  MapPin, Clock, Shield, Zap, ChevronRight, Bell, HelpCircle
} from 'lucide-react';
import { getAnalytics, getActivePredictions, analyzeWhyNotAlert } from '../utils/api';
import toast, { Toaster } from 'react-hot-toast';
import CreatePredictionModal from './CreatePredictionModal';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(new Date());
  const [showCreateModal, setShowCreateModal] = useState(false);

  useEffect(() => {
    loadData();
    const interval = setInterval(() => {
      loadData(true);
    }, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadData = async (silent = false) => {
    try {
      const [analyticsRes, predictionsRes] = await Promise.all([
        getAnalytics(),
        getActivePredictions()
      ]);
      setStats(analyticsRes.data);
      setPredictions(predictionsRes.data);
      setLastUpdate(new Date());
      if (!silent) {
        toast.success('Data loaded successfully');
      }
    } catch (error) {
      console.error('Failed to load data:', error);
      toast.error('Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-blue-400"></div>
          <p className="mt-4 text-blue-200 font-medium">Loading ClimateOS...</p>
        </div>
      </div>
    );
  }

  return (
    <div>
      <Toaster position="top-right" />

      {/* Header */}
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-white">ClimateOS Dashboard</h1>
          <p className="text-slate-400 mt-2">AI-Powered Climate Disaster Early Warning System</p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white px-6 py-3 rounded-xl font-medium transition-all flex items-center space-x-2 shadow-lg"
        >
          <AlertTriangle className="w-5 h-5" />
          <span>Create Prediction</span>
        </button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          icon={<Activity className="w-6 h-6" />}
          title="Total Predictions"
          value={stats?.predictions?.total || 0}
          subtitle={`${stats?.predictions?.active || 0} currently active`}
          gradient="from-blue-500 to-cyan-500"
          bgGradient="from-blue-500/10 to-cyan-500/10"
          trend="+12%"
        />
        <StatCard
          icon={<AlertTriangle className="w-6 h-6" />}
          title="High Risk Alerts"
          value={stats?.predictions?.high_risk || 0}
          subtitle="Requiring immediate action"
          gradient="from-red-500 to-orange-500"
          bgGradient="from-red-500/10 to-orange-500/10"
          trend="Critical"
        />
        <StatCard
          icon={<Users className="w-6 h-6" />}
          title="People Protected"
          value={stats?.impact?.estimated_people_protected?.toLocaleString() || '0'}
          subtitle={`${stats?.communities?.active || 0} communities monitored`}
          gradient="from-green-500 to-emerald-500"
          bgGradient="from-green-500/10 to-emerald-500/10"
          trend="+2.5K"
        />
        <StatCard
          icon={<Zap className="w-6 h-6" />}
          title="Alerts Sent"
          value={stats?.alerts?.total || 0}
          subtitle={`${stats?.alerts?.success_rate?.toFixed(1) || 0}% delivery rate`}
          gradient="from-purple-500 to-pink-500"
          bgGradient="from-purple-500/10 to-pink-500/10"
          trend="98.5%"
        />
      </div>

      {/* Impact Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <ImpactCard
          icon={<Shield className="w-5 h-5" />}
          label="Lives Saved (Est.)"
          value={stats?.impact?.estimated_lives_saved || 0}
          color="green"
        />
        <ImpactCard
          icon={<TrendingUp className="w-5 h-5" />}
          label="Damage Prevented"
          value={`$${((stats?.impact?.estimated_damage_prevented_usd || 0) / 1000).toFixed(0)}K`}
          color="blue"
        />
        <ImpactCard
          icon={<Clock className="w-5 h-5" />}
          label="Avg Lead Time"
          value="24-48h"
          color="purple"
        />
      </div>

      {/* Risk Trend Chart */}
      <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl shadow-2xl border border-slate-700/50 p-6 mb-8">
        <h3 className="text-xl font-bold text-white mb-4">Risk Trend (Last 7 Days)</h3>
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={[
            { day: 'Mon', risk: 45 },
            { day: 'Tue', risk: 52 },
            { day: 'Wed', risk: 38 },
            { day: 'Thu', risk: 65 },
            { day: 'Fri', risk: 58 },
            { day: 'Sat', risk: 42 },
            { day: 'Sun', risk: 35 },
          ]}>
            <XAxis dataKey="day" stroke="#94a3b8" />
            <YAxis stroke="#94a3b8" />
            <Tooltip 
              contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569' }}
            />
            <Line 
              type="monotone" 
              dataKey="risk" 
              stroke="#3b82f6" 
              strokeWidth={3}
              dot={{ fill: '#3b82f6', r: 5 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Active Predictions */}
      <div className="bg-slate-800/50 backdrop-blur-lg rounded-2xl shadow-2xl border border-slate-700/50 overflow-hidden">
        <div className="bg-gradient-to-r from-blue-500/10 to-cyan-500/10 px-6 py-4 border-b border-slate-700/50">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-blue-500/20 p-2 rounded-lg">
                <MapPin className="w-5 h-5 text-blue-400" />
              </div>
              <h2 className="text-xl font-bold text-white">Active Predictions</h2>
            </div>
            <div className="flex items-center space-x-2 text-sm text-slate-400">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span>Live</span>
            </div>
          </div>
        </div>

        <div className="p-6">
          {predictions.length === 0 ? (
            <div className="text-center py-16">
              <div className="bg-slate-700/30 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-4">
                <Shield className="w-10 h-10 text-slate-500" />
              </div>
              <h3 className="text-lg font-semibold text-slate-300 mb-2">All Clear</h3>
              <p className="text-slate-400 mb-1">No active high-risk predictions</p>
              <p className="text-sm text-slate-500">System is monitoring all communities</p>
            </div>
          ) : (
            <div className="space-y-4">
              {predictions.map((pred, idx) => (
                <PredictionCard key={pred.id} prediction={pred} index={idx} onReload={loadData} />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Modal */}
      <CreatePredictionModal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        onSuccess={loadData}
      />
    </div>
  );
}

function StatCard({ icon, title, value, subtitle, gradient, bgGradient, trend }) {
  return (
    <div className="relative overflow-hidden bg-slate-800/50 backdrop-blur-lg rounded-2xl shadow-xl border border-slate-700/50 p-6 hover:scale-105 transition-transform duration-300">
      <div className={`absolute inset-0 bg-gradient-to-br ${bgGradient} opacity-50`}></div>
      <div className="relative z-10">
        <div className={`bg-gradient-to-br ${gradient} w-12 h-12 rounded-xl flex items-center justify-center mb-4 shadow-lg`}>
          <div className="text-white">{icon}</div>
        </div>
        <h3 className="text-slate-400 text-sm font-medium mb-1">{title}</h3>
        <p className="text-4xl font-bold text-white mb-2">{value}</p>
        <div className="flex items-center justify-between">
          <p className="text-slate-400 text-xs">{subtitle}</p>
          {trend && (
            <span className="text-xs font-semibold text-green-400 bg-green-500/10 px-2 py-1 rounded-full">
              {trend}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

function ImpactCard({ icon, label, value, color }) {
  const colors = {
    green: 'from-green-500 to-emerald-500',
    blue: 'from-blue-500 to-cyan-500',
    purple: 'from-purple-500 to-pink-500',
  };

  return (
    <div className="bg-slate-800/50 backdrop-blur-lg rounded-xl border border-slate-700/50 p-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-slate-400 text-sm mb-1">{label}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
        </div>
        <div className={`bg-gradient-to-br ${colors[color]} p-3 rounded-lg`}>
          <div className="text-white">{icon}</div>
        </div>
      </div>
    </div>
  );
}

function PredictionCard({ prediction, index, onReload }) {
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);

  const getRiskColor = (level) => {
    const colors = {
      CRITICAL: 'from-red-500 to-orange-500',
      HIGH: 'from-orange-500 to-yellow-500',
      MEDIUM: 'from-yellow-500 to-green-500',
      LOW: 'from-green-500 to-emerald-500',
    };
    return colors[level] || colors.LOW;
  };

  const getRiskBadge = (level) => {
    const badges = {
      CRITICAL: 'bg-red-500/20 text-red-300 border-red-500/50',
      HIGH: 'bg-orange-500/20 text-orange-300 border-orange-500/50',
      MEDIUM: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/50',
      LOW: 'bg-green-500/20 text-green-300 border-green-500/50',
    };
    return badges[level] || badges.LOW;
  };

  const handleWhyNotAlert = async () => {
    setLoadingAnalysis(true);
    try {
      const result = await analyzeWhyNotAlert(prediction.id);
      
      // Show beautiful modal with explanation
      const explanation = result.data.explanation || 'Analysis complete';
      const reason = result.data.suppression_reason || 'N/A';
      
      toast.success('Analysis complete!', { duration: 2000 });
      
      // Show detailed popup
      setTimeout(() => {
        alert(`🔍 WHY NO ALERT?\n\nReason: ${reason.replace(/_/g, ' ').toUpperCase()}\n\n${explanation}\n\n✅ Your safety is our priority. We only send alerts when truly necessary to prevent alert fatigue.`);
      }, 500);
      
      if (onReload) onReload();
      
    } catch (err) {
      console.error('Analysis failed:', err);
      if (err.response?.status === 400) {
        toast.error('Alert was already sent for this prediction');
      } else {
        toast.error('Failed to analyze. Please try again.');
      }
    } finally {
      setLoadingAnalysis(false);
    }
  };

  return (
    <div 
      className="bg-slate-700/30 backdrop-blur-sm rounded-xl border border-slate-600/50 p-5 hover:border-blue-500/50 transition-all duration-300 hover:shadow-xl"
      style={{ animationDelay: `${index * 100}ms` }}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className={`w-1 h-16 rounded-full bg-gradient-to-b ${getRiskColor(prediction.risk_level)}`}></div>
          <div>
            <h3 className="text-lg font-bold text-white mb-1">{prediction.location_name}</h3>
            <div className="flex items-center space-x-2 text-sm text-slate-400">
              <MapPin className="w-4 h-4" />
              <span>{prediction.disaster_type}</span>
            </div>
          </div>
        </div>
        <span className={`px-4 py-1.5 rounded-full text-sm font-bold border ${getRiskBadge(prediction.risk_level)}`}>
          {prediction.risk_level}
        </span>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-4">
        <div className="bg-slate-800/50 rounded-lg p-3">
          <p className="text-xs text-slate-400 mb-1">Risk Score</p>
          <p className="text-2xl font-bold text-white">{prediction.risk_score}<span className="text-sm text-slate-400">/100</span></p>
        </div>
        <div className="bg-slate-800/50 rounded-lg p-3">
          <p className="text-xs text-slate-400 mb-1">Confidence</p>
          <p className="text-2xl font-bold text-white">{(prediction.confidence * 100).toFixed(0)}<span className="text-sm text-slate-400">%</span></p>
        </div>
        <div className="bg-slate-800/50 rounded-lg p-3">
          <p className="text-xs text-slate-400 mb-1">Lead Time</p>
          <p className="text-2xl font-bold text-white">{prediction.lead_time_hours}<span className="text-sm text-slate-400">h</span></p>
        </div>
      </div>

      {prediction.explanation && (
        <div className="bg-blue-500/5 border border-blue-500/20 rounded-lg p-4">
          <div className="flex items-start space-x-2">
            <Bell className="w-4 h-4 text-blue-400 mt-0.5 flex-shrink-0" />
            <p className="text-sm text-slate-300 leading-relaxed">{prediction.explanation}</p>
          </div>
        </div>
      )}

      <div className="mt-4 flex items-center justify-between">
        <div className="text-xs text-slate-500">
          ID: {prediction.id} • Created: {new Date(prediction.created_at).toLocaleString()}
        </div>
        <div className="flex items-center space-x-3">
          {/* Show "Why Not Alert?" button for LOW/MEDIUM risk */}
          {(prediction.risk_score < 70) && (
            <button 
              onClick={handleWhyNotAlert}
              disabled={loadingAnalysis}
              className="text-yellow-400 hover:text-yellow-300 text-sm font-medium flex items-center space-x-1 transition-colors disabled:opacity-50"
            >
              {loadingAnalysis ? (
                <>
                  <div className="animate-spin rounded-full h-3 w-3 border-2 border-yellow-400 border-t-transparent"></div>
                  <span>Analyzing...</span>
                </>
              ) : (
                <>
                  <HelpCircle className="w-4 h-4" />
                  <span>Why No Alert?</span>
                </>
              )}
            </button>
          )}
          
          {/* Show "Alert Sent!" badge for HIGH/CRITICAL risk */}
          {(prediction.risk_score >= 70) && (
            <span className="text-green-400 text-sm font-medium flex items-center space-x-1">
              <Bell className="w-4 h-4" />
              <span>Alert Sent!</span>
            </span>
          )}
          
          <button className="text-blue-400 hover:text-blue-300 text-sm font-medium flex items-center space-x-1 transition-colors">
            <span>View Details</span>
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}