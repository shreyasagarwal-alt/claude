import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Landing from './pages/Landing'
import Intake from './pages/Intake'
import Generating from './pages/Generating'
import ScorecardPage from './pages/ScorecardPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/intake" element={<Intake />} />
        <Route path="/generating" element={<Generating />} />
        <Route path="/scorecard/:id" element={<ScorecardPage />} />
      </Routes>
    </BrowserRouter>
  )
}
