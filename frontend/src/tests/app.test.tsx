import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { LandingPage } from '../pages/LandingPage';
import { StatusBadge } from '../components/common/StatusBadge';
import { DisclaimerBanner } from '../components/common/DisclaimerBanner';
import { formatFileSize, formatPercent } from '../utils/format';

vi.mock('../services/systemService', () => ({
  fetchSystemStatus: vi.fn(),
  fetchHealth: vi.fn(),
}));

describe('MediSense AI UI components', () => {
  it('renders LandingPage with core modules and disclaimer', () => {
    render(
      <MemoryRouter>
        <LandingPage />
      </MemoryRouter>,
    );
    expect(screen.getByText('Chest X-ray Analysis')).toBeInTheDocument();
    expect(screen.getByText('Laboratory Report Intelligence')).toBeInTheDocument();
    expect(screen.getByText('Bilingual Medical RAG Chatbot')).toBeInTheDocument();
    expect(screen.getByRole('note', { name: /medical safety disclaimer/i })).toBeInTheDocument();
  });

  it('renders StatusBadge variants accurately', () => {
    const { rerender } = render(<StatusBadge variant="not_configured" />);
    expect(screen.getByText('Setup Required')).toBeInTheDocument();

    rerender(<StatusBadge variant="high" />);
    expect(screen.getByText('High')).toBeInTheDocument();

    rerender(<StatusBadge variant="ready" />);
    expect(screen.getByText('Ready')).toBeInTheDocument();
  });

  it('renders DisclaimerBanner text', () => {
    render(<DisclaimerBanner compact />);
    expect(screen.getByText(/NOT a certified medical device/i)).toBeInTheDocument();
  });

  it('formats sizes and probabilities cleanly', () => {
    expect(formatFileSize(512)).toBe('512 B');
    expect(formatFileSize(2048)).toBe('2.0 KB');
    expect(formatPercent(0.842)).toBe('84.2%');
  });
});
