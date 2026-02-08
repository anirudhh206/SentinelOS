import { useState } from 'react';
import { X, MapPin, AlertTriangle } from 'lucide-react';
import { createIntelligentPrediction } from '../utils/api';
import toast from 'react-hot-toast';
import { showPredictionNotification, requestNotificationPermission } from '../utils/notifications';

export default function CreatePredictionModal({ isOpen, onClose, onSuccess }) {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    location_id: '',
    location_name: '',
    latitude: '',
    longitude: '',
    disaster_type: 'flood'
  });

  const predefinedLocations = [
    { id: 'MUMBAI_001', name: 'Mumbai, Maharashtra', lat: 19.0760, lng: 72.8777 },
    { id: 'DELHI_001', name: 'New Delhi', lat: 28.6139, lng: 77.2090 },
    { id: 'PATNA_001', name: 'Patna, Bihar', lat: 25.5941, lng: 85.1376 },
    { id: 'KOLKATA_001', name: 'Kolkata, West Bengal', lat: 22.5726, lng: 88.3639 },
    { id: 'CHENNAI_001', name: 'Chennai, Tamil Nadu', lat: 13.0827, lng: 80.2707 },
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await createIntelligentPrediction({
        location_id: formData.location_id,
        location_name: formData.location_name,
        latitude: parseFloat(formData.latitude),
        longitude: parseFloat(formData.longitude),
        disaster_type: formData.disaster_type
      });

      const createdPrediction = result.data; // Assuming API returns the prediction
      
      toast.success('Prediction created successfully!');
      
      // Show browser notification
      showPredictionNotification(createdPrediction);
      
      onSuccess();
      onClose();
      
      // Reset form
      setFormData({
        location_id: '',
        location_name: '',
        latitude: '',
        longitude: '',
        disaster_type: 'flood'
      });
    } catch (error) {
      console.error('Failed to create prediction:', error);
      toast.error('Failed to create prediction');
    } finally {
      setLoading(false);
    }
  };

  const handleLocationSelect = (location) => {
    setFormData({
      ...formData,
      location_id: location.id,
      location_name: location.name,
      latitude: location.lat.toString(),
      longitude: location.lng.toString()
    });
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="bg-slate-800 rounded-2xl border border-slate-700 shadow-2xl w-full max-w-2xl mx-4 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-700">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-br from-blue-500 to-cyan-500 p-2 rounded-lg">
              <AlertTriangle className="w-5 h-5 text-white" />
            </div>
            <h2 className="text-2xl font-bold text-white">Create New Prediction</h2>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white transition-colors p-2 hover:bg-slate-700 rounded-lg"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Quick Select */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-3">
              Quick Select Location
            </label>
            <div className="grid grid-cols-2 gap-3">
              {predefinedLocations.map((loc) => (
                <button
                  key={loc.id}
                  type="button"
                  onClick={() => handleLocationSelect(loc)}
                  className={`p-3 rounded-lg border transition-all text-left ${
                    formData.location_id === loc.id
                      ? 'bg-blue-500/20 border-blue-500 text-blue-300'
                      : 'bg-slate-700/50 border-slate-600 text-slate-300 hover:border-slate-500'
                  }`}
                >
                  <div className="flex items-center space-x-2">
                    <MapPin className="w-4 h-4" />
                    <span className="text-sm font-medium">{loc.name}</span>
                  </div>
                </button>
              ))}
            </div>
          </div>

          <div className="border-t border-slate-700 pt-6">
            <p className="text-sm text-slate-400 mb-4">Or enter custom location:</p>
            
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  Location ID
                </label>
                <input
                  type="text"
                  required
                  value={formData.location_id}
                  onChange={(e) => setFormData({ ...formData, location_id: e.target.value })}
                  className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., MUMBAI_001"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  Disaster Type
                </label>
                <select
                  value={formData.disaster_type}
                  onChange={(e) => setFormData({ ...formData, disaster_type: e.target.value })}
                  className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="flood">Flood</option>
                  <option value="heatwave">Heatwave</option>
                  <option value="drought">Drought</option>
                  <option value="cyclone">Cyclone</option>
                </select>
              </div>
            </div>

            <div className="mt-4">
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Location Name
              </label>
              <input
                type="text"
                required
                value={formData.location_name}
                onChange={(e) => setFormData({ ...formData, location_name: e.target.value })}
                className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="e.g., Mumbai, Maharashtra"
              />
            </div>

            <div className="grid grid-cols-2 gap-4 mt-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  Latitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  required
                  value={formData.latitude}
                  onChange={(e) => setFormData({ ...formData, latitude: e.target.value })}
                  className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 19.0760"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  Longitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  required
                  value={formData.longitude}
                  onChange={(e) => setFormData({ ...formData, longitude: e.target.value })}
                  className="w-full bg-slate-700/50 border border-slate-600 rounded-lg px-4 py-2.5 text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 72.8777"
                />
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end space-x-3 pt-4 border-t border-slate-700">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2.5 text-slate-300 hover:text-white transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white px-6 py-2.5 rounded-lg font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                  <span>Creating...</span>
                </>
              ) : (
                <>
                  <AlertTriangle className="w-4 h-4" />
                  <span>Create Prediction</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}