import { BrowserRouter, Route, Routes } from 'react-router-dom'
import './App.css'
import { AppLayout } from './layouts/AppLayout'
import { AboutPage } from './pages/AboutPage'
import { LandingPage } from './pages/LandingPage'
import { RateAnimePage } from './pages/RateAnimePage'
import { RecommendationsPage } from './pages/RecommendationsPage'
import { TasteTwinPage } from './pages/TasteTwinPage'
import { TasteUniversePage } from './pages/TasteUniversePage'
import { useRatings } from './hooks/useRatings'

function App() {
  const { ratings, rateAnime, removeRating } = useRatings()

  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<LandingPage />} />
          <Route path="rate" element={<RateAnimePage ratings={ratings} onRate={rateAnime} onRemove={removeRating} />} />
          <Route path="recommendations" element={<RecommendationsPage ratings={ratings} />} />
          <Route path="universe" element={<TasteUniversePage />} />
          <Route path="twin" element={<TasteTwinPage />} />
          <Route path="about" element={<AboutPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
