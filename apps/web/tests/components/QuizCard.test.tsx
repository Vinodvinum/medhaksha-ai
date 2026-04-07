import React from 'react';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

import { QuizCard } from '@/components/quiz/QuizCard';

describe('QuizCard', () => {
  it('shows validation message when submit is clicked without selecting an option', async () => {
    const user = userEvent.setup();

    render(
      <QuizCard
        quiz={{
          id: 1,
          question_text: 'What does SQL stand for?',
          options: ['Structured Query Language', 'Simple Question Language'],
          explanation: 'Pick the standard expansion.',
        }}
        onSubmit={async () => 'Correct answer.'}
      />,
    );

    await user.click(screen.getByRole('button', { name: 'Submit' }));

    expect(screen.getByText('Please choose an option first.')).toBeInTheDocument();
  });

  it('submits selected answer and shows API feedback', async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn().mockResolvedValue('Correct answer.');

    render(
      <QuizCard
        quiz={{
          id: 1,
          question_text: 'What does SQL stand for?',
          options: ['Structured Query Language', 'Simple Question Language'],
          explanation: 'Pick the standard expansion.',
        }}
        onSubmit={onSubmit}
      />,
    );

    await user.click(screen.getByRole('button', { name: 'Structured Query Language' }));
    await user.click(screen.getByRole('button', { name: 'Submit' }));

    expect(onSubmit).toHaveBeenCalledWith('Structured Query Language');
    expect(await screen.findByText('Correct answer.')).toBeInTheDocument();
  });
});
