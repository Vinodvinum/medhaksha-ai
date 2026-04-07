import { PageShell } from '@/components/layout/PageShell';

import { DashboardClient } from './DashboardClient';

export default function DashboardPage() {
  return (
    <PageShell
      title="Learning Dashboard"
      subtitle="Monitor your lesson completion, quiz readiness, and project momentum across the learning journey."
    >
      <DashboardClient />
    </PageShell>
  );
}
