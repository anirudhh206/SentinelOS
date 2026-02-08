import { useEffect, useState } from 'react';
import { MapPin, Users, AlertTriangle, TrendingUp } from 'lucide-react';
import { getCommunities } from '../utils/api';
import toast from 'react-hot-toast';

export default function Communities() {
  const [communities, setCommunities] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCommunities();
  }, []);

  const loadCommunities = async () => {
    try {
      const response = await getCommunities({ active_only: true });
      setCommunities(response.data);
      toast.success('Communities loaded');
    } catch (error) {
      console.error('Failed to load communities:', error);
      toast.error('Failed to load communities');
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
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Monitored Communities</h1>
        <p className="text-slate-400">
          Managing {communities.length} active communities protecting thousands of lives
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <StatBox
          icon={<MapPin className="w-5 h-5" />}
          label="Total Communities"
          value={communities.length}
          color="blue"
        />
        <StatBox
          icon={<Users className="w-5 h-5" />}
          label="Total Population"
          value={communities.reduce((sum, c) => sum + (c.population || 0), 0).toLocaleString()}
          color="green"
        />
        <StatBox
          icon={<AlertTriangle className="w-5 h-5" />}
          label="High Vulnerability"
          value={communities.filter(c => (c.vulnerability_score || 0) > 70).length}
          color="orange"
        />
        <StatBox
          icon={<TrendingUp className="w-5 h-5" />}
          label="Active Monitoring"
          value={communities.filter(c => c.monitoring_enabled).length}
          color="purple"
        />
      </div>

      {/* Communities Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {communities.map((community) => (
          <CommunityCard key={community.id} community={community} />
        ))}
      </div>

      {communities.length === 0 && (
        <div className="text-center py-16 bg-slate-800/30 rounded-xl border border-slate-700/50">
          <MapPin className="w-16 h-16 text-slate-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-slate-300 mb-2">No Communities Yet</h3>
          <p className="text-slate-400">Add communities to start monitoring</p>
        </div>
      )}
    </div>
  );
}

function StatBox({ icon, label, value, color }) {
  const colors = {
    blue: 'from-blue-500 to-cyan-500',
    green: 'from-green-500 to-emerald-500',
    orange: 'from-orange-500 to-yellow-500',
    purple: 'from-purple-500 to-pink-500',
  };

  return (
    <div className="bg-slate-800/50 backdrop-blur-lg rounded-xl border border-slate-700/50 p-5">
      <div className="flex items-center justify-between mb-3">
        <div className={`bg-gradient-to-br ${colors[color]} p-2.5 rounded-lg`}>
          <div className="text-white">{icon}</div>
        </div>
      </div>
      <p className="text-slate-400 text-sm mb-1">{label}</p>
      <p className="text-3xl font-bold text-white">{value}</p>
    </div>
  );
}

function CommunityCard({ community }) {
  const getVulnerabilityColor = (score) => {
    if (!score) return 'bg-slate-500';
    if (score >= 70) return 'bg-red-500';
    if (score >= 40) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  return (
    <div className="bg-slate-800/50 backdrop-blur-lg rounded-xl border border-slate-700/50 p-6 hover:border-blue-500/50 transition-all duration-300">
      <div className="flex items-start justify-between mb-4">
        <div>
          <h3 className="text-xl font-bold text-white mb-1">{community.name}</h3>
          <p className="text-slate-400 text-sm">
            {community.district}, {community.state}
          </p>
        </div>
        <div className={`w-3 h-3 rounded-full ${getVulnerabilityColor(community.vulnerability_score)}`}></div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <p className="text-xs text-slate-400 mb-1">Population</p>
          <p className="text-lg font-semibold text-white">
            {community.population?.toLocaleString() || 'N/A'}
          </p>
        </div>
        <div>
          <p className="text-xs text-slate-400 mb-1">Alert Threshold</p>
          <p className="text-lg font-semibold text-white">{community.alert_threshold}/100</p>
        </div>
      </div>

      <div className="flex items-center justify-between pt-4 border-t border-slate-700/50">
        <div className="text-xs text-slate-500">
          ID: {community.location_id}
        </div>
        <div className="flex items-center space-x-2">
          {community.monitoring_enabled && (
            <span className="text-xs bg-green-500/20 text-green-300 px-2 py-1 rounded-full border border-green-500/30">
              Active
            </span>
          )}
        </div>
      </div>
    </div>
  );
}