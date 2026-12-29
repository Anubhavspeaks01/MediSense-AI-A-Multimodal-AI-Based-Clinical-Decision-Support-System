import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { SessionActivityProvider } from './context/SessionActivityContext';
import { SystemStatusProvider } from './context/SystemStatusContext';
import { AppLayout } from './layouts/AppLayout';
import { AboutPage } from './pages/AboutPage';
import { ChatbotPage } from './pages/ChatbotPage';
import { DashboardPage } from './pages/DashboardPage';
import { LaboratoryPage } from './pages/LaboratoryPage';
import { LandingPage } from './pages/LandingPage';
import { ResearchPage } from './pages/ResearchPage';
import { SettingsPage } from './pages/SettingsPage';
import { XrayPage } from './pages/XrayPage';

export function App() {
  return (
    <SystemStatusProvider>
      <SessionActivityProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route element={<AppLayout />}>
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/xray" element={<XrayPage />} />
              <Route path="/laboratory" element={<LaboratoryPage />} />
              <Route path="/chatbot" element={<ChatbotPage />} />
              <Route path="/research" element={<ResearchPage />} />
              <Route path="/about" element={<AboutPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </SessionActivityProvider>
    </SystemStatusProvider>
  );
}

export default App;
