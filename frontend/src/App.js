import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import './App.css';
import ExperimentList from './components/ExperimentList';
import ExperimentDetail from './components/ExperimentDetail';
import MapComparison from './components/MapComparison';

function App() {
  return (
    <Router>
      <div className="App">
        <header className="App-header">
          <h1>Map Fusion Explorer</h1>
          <nav>
            <Link to="/">Experiments</Link>
          </nav>
        </header>
        <main className="App-main">
          <Routes>
            <Route path="/" element={<ExperimentList />} />
            <Route path="/experiment/:id" element={<ExperimentDetail />} />
            <Route path="/comparison/:id" element={<MapComparison />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
