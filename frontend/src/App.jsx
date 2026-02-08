import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import Communities from './components/Communities';
import Predictions from './components/Predictions';
import './App.css';

function App() {
  return (
    <BrowserRouter>
      <Toaster position="top-right" />
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="communities" element={<Communities />} />
          <Route path="predictions" element={<Predictions />} />
          <Route path="reports" element={<ComingSoon page="Reports" />} />
          <Route path="settings" element={<ComingSoon page="Settings" />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

function ComingSoon({ page }) {
  return (
    <div className="text-center py-32">
      <h1 className="text-4xl font-bold text-white mb-4">{page}</h1>
      <p className="text-slate-400 text-lg">Coming soon...</p>
    </div>
  );
}

export default App;