import React from 'react';
import { render, screen } from '@testing-library/react';

import { ProgressTracker } from '@/components/progress/ProgressTracker';

describe('ProgressTracker', () => {
  it('renders all progress items and percentages', () => {
    render(
      <ProgressTracker
        items={[
          { label: 'Lesson completion', value: 75 },
          { label: 'Quiz readiness', value: 40 },
        ]}
      />,
    );

    expect(screen.getByText('Lesson completion')).toBeInTheDocument();
    expect(screen.getByText('Quiz readiness')).toBeInTheDocument();
    expect(screen.getByText('75%')).toBeInTheDocument();
    expect(screen.getByText('40%')).toBeInTheDocument();
  });
});
