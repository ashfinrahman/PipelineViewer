import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Search, Building2, GraduationCap, ArrowRight, TrendingUp } from 'lucide-react';

// API Configuration
const API_BASE_URL = 'http://localhost:8000';

const TechPipelineExplorer = () => {
  const [mode, setMode] = useState('university');
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedEntity, setSelectedEntity] = useState(null);
  const [selectedYear, setSelectedYear] = useState(2024);
  const [availableYears] = useState([2024, 2023, 2022, 2021, 2020]);

  const [showDropdown, setShowDropdown] = useState(false);
  const [universities, setUniversities] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [currentData, setCurrentData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch universities on mount
  useEffect(() => {
    fetchUniversities();
    fetchCompanies();
  }, []);

  // Fetch entity data when selection or year changes
  useEffect(() => {
    if (selectedEntity) {
      fetchEntityData();
    }
  }, [selectedEntity, selectedYear, mode]);

  const fetchUniversities = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/universities`);
      const data = await response.json();
      setUniversities(data);
    } catch (err) {
      console.error('Error fetching universities:', err);
    }
  };

  const fetchCompanies = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/companies`);
      const data = await response.json();
      setCompanies(data);
    } catch (err) {
      console.error('Error fetching companies:', err);
    }
  };

  const fetchEntityData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      if (mode === 'university') {
        // Fetch university placements
        const response = await fetch(
          `${API_BASE_URL}/universities/${selectedEntity.id}/placements?year=${selectedYear}&limit=10`
        );
        const placements = await response.json();
        
        setCurrentData({
          name: selectedEntity.name,
          companies: placements
        });
      } else {
        // Fetch company placements
        const response = await fetch(
          `${API_BASE_URL}/companies/${selectedEntity.id}/placements?year=${selectedYear}&limit=10`
        );
        const placements = await response.json();
        
        setCurrentData({
          name: selectedEntity.name,
          universities: placements
        });
      }
    } catch (err) {
      setError('Failed to load placement data');
      console.error('Error fetching entity data:', err);
    } finally {
      setLoading(false);
    }
  };

  const searchEntity = (term) => {
    if (!term) {
      return mode === 'university' ? universities : companies;
    }
    
    if (mode === 'university') {
      return universities.filter(u => 
        u.name.toLowerCase().includes(term.toLowerCase()) ||
        u.short_name.toLowerCase().includes(term.toLowerCase())
      );
    } else {
      return companies.filter(c => 
        c.name.toLowerCase().includes(term.toLowerCase())
      );
    }
  };

  const filteredOptions = searchEntity(searchTerm);

  const handleSelect = (entity) => {
    setSelectedEntity(entity);
    setSearchTerm('');
  };

  const chartData = currentData 
    ? (mode === 'university' ? currentData.companies : currentData.universities)
    : [];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Background decorative elements */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-0 right-0 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl"></div>
        <div className="absolute bottom-0 left-0 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl"></div>
      </div>

      {/* Header */}
      <header className="relative border-b border-slate-700/50 bg-slate-900/50 backdrop-blur-sm">
        <div className="max-w-7xl mx-auto px-6 py-8">
          <div className="flex items-start justify-between mb-3">
            <div>
              <div className="flex items-center gap-3 mb-3">
                <TrendingUp className="w-8 h-8 text-cyan-400" />
                <h1 className="text-4xl font-bold text-white tracking-tight" style={{ fontFamily: 'Georgia, serif' }}>
                  Tech Pipeline Explorer
                </h1>
              </div>
              <p className="text-slate-400 text-lg">
                Discover which universities feed talent to tech companies, and which companies recruit from specific schools
              </p>
            </div>
            
            {/* Year Selector */}
            <div className="flex flex-col items-end gap-2">
              <label className="text-sm text-slate-500 font-semibold uppercase tracking-wider">
                Recruiting Year
              </label>
              <select
                value={selectedYear}
                onChange={(e) => setSelectedYear(Number(e.target.value))}
                className="px-6 py-3 bg-slate-800 border border-slate-700 rounded-lg text-white text-lg font-semibold cursor-pointer hover:bg-slate-700 transition-all focus:outline-none focus:ring-2 focus:ring-cyan-500/50"
              >
                {availableYears.map(year => (
                  <option key={year} value={year}>
                    {year}
                  </option>
                ))}
              </select>
              <span className="text-xs text-slate-500">
                New grad & intern placements
              </span>
            </div>
          </div>
        </div>
      </header>

      <main className="relative max-w-7xl mx-auto px-6 py-12">
        {/* Mode Toggle */}
        <div className="mb-12">
          <div className="inline-flex rounded-xl bg-slate-800/50 p-1.5 border border-slate-700/50 backdrop-blur-sm">
            <button
              onClick={() => { setMode('university'); setSelectedEntity(null); }}
              className={`px-8 py-4 rounded-lg font-semibold transition-all duration-300 flex items-center gap-3 ${
                mode === 'university'
                  ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-lg shadow-cyan-500/20'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <GraduationCap className="w-5 h-5" />
              University → Companies
            </button>
            <button
              onClick={() => { setMode('company'); setSelectedEntity(null); }}
              className={`px-8 py-4 rounded-lg font-semibold transition-all duration-300 flex items-center gap-3 ${
                mode === 'company'
                  ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-lg shadow-cyan-500/20'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Building2 className="w-5 h-5" />
              Company → Universities
            </button>
          </div>
        </div>

        {/* Search Section */}
        <div className="mb-12">
          <div className="relative max-w-2xl">
            <Search className="absolute left-5 top-1/2 -translate-y-1/2 text-slate-400 w-6 h-6" />
            <input
              type="text"
              value={searchTerm}
              onFocus={() => setShowDropdown(true)}
              onBlur={() => setTimeout(() => setShowDropdown(false), 200)}
              placeholder={mode === 'university' ? 'Search universities...' : 'Search companies...'}
              className="w-full pl-14 pr-6 py-5 bg-slate-800/50 border border-slate-700/50 rounded-xl text-white text-lg placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 transition-all backdrop-blur-sm"
            />
          </div>

          {/* Search Results Dropdown */}
          {showDropdown && filteredOptions.length > 0 && (
            <div className="max-w-2xl mt-3 bg-slate-800/95 border border-slate-700/50 rounded-xl shadow-2xl backdrop-blur-md overflow-hidden">
              {filteredOptions.slice(0, 8).map((option) => (
                <button
                  key={option.id}
                  onClick={() => handleSelect(option)}
                  className="w-full px-6 py-4 text-left hover:bg-slate-700/50 text-white transition-colors border-b border-slate-700/30 last:border-b-0 flex items-center justify-between group"
                >
                  <span className="text-lg">
                    {mode === 'university' ? `${option.name} (${option.short_name})` : option.name}
                  </span>
                  <ArrowRight className="w-5 h-5 text-slate-500 group-hover:text-cyan-400 group-hover:translate-x-1 transition-all" />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-8 p-4 bg-red-500/10 border border-red-500/50 rounded-xl text-red-300">
            {error}
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-20">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-400"></div>
            <p className="text-slate-400 mt-4">Loading placement data...</p>
          </div>
        )}

        {/* Results Section */}
        {!loading && selectedEntity && currentData && chartData.length > 0 && (
          <div className="space-y-8">
            {/* Entity Header */}
            <div className="bg-gradient-to-r from-slate-800/80 to-slate-800/40 border border-slate-700/50 rounded-2xl p-8 backdrop-blur-sm">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-3 mb-2">
                    {mode === 'university' ? (
                      <GraduationCap className="w-8 h-8 text-cyan-400" />
                    ) : (
                      <Building2 className="w-8 h-8 text-cyan-400" />
                    )}
                    <h2 className="text-3xl font-bold text-white" style={{ fontFamily: 'Georgia, serif' }}>
                      {currentData.name}
                    </h2>
                  </div>
                  <p className="text-slate-400 text-lg">
                    {mode === 'university' 
                      ? `Top companies hiring software engineers from ${currentData.name} in ${selectedYear}`
                      : `Top universities feeding software engineers to ${currentData.name} in ${selectedYear}`
                    }
                  </p>
                </div>
                <button
                  onClick={() => setSelectedEntity(null)}
                  className="px-6 py-3 bg-slate-700/50 hover:bg-slate-600/50 text-white rounded-lg transition-all"
                >
                  Clear
                </button>
              </div>
            </div>

            {/* Chart and Table components remain the same as before */}
            {/* ... (include the chart and table JSX from the original component) ... */}
          </div>
        )}

        {/* Empty State */}
        {!loading && !selectedEntity && (
          <div className="text-center py-20">
            <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-slate-800/50 border border-slate-700/50 mb-6">
              {mode === 'university' ? (
                <GraduationCap className="w-10 h-10 text-cyan-400" />
              ) : (
                <Building2 className="w-10 h-10 text-cyan-400" />
              )}
            </div>
            <h3 className="text-2xl font-semibold text-white mb-3" style={{ fontFamily: 'Georgia, serif' }}>
              Select a {mode === 'university' ? 'university' : 'company'} to explore
            </h3>
            <p className="text-slate-400 text-lg max-w-md mx-auto">
              Use the search bar above to find placement data
            </p>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="relative border-t border-slate-700/50 bg-slate-900/50 backdrop-blur-sm mt-20">
        <div className="max-w-7xl mx-auto px-6 py-8">
          <p className="text-slate-500 text-center">
            Data shows annual software engineering placements separated by internships and new grad full-time hires
          </p>
        </div>
      </footer>

      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
        
        * {
          font-family: 'DM Sans', system-ui, -apple-system, sans-serif;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .animate-spin {
          animation: spin 1s linear infinite;
        }
      `}</style>
    </div>
  );
};

export default TechPipelineExplorer;
