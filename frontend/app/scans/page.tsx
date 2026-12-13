'use client';
import { PageHeader } from '../../components/ui';
import { ScanRunner } from '../../components/forms/scan-runner';

export default function ScansPage() {
  return (
    <div>
      <PageHeader eyebrow="Queue and worker visibility" title="Scans">
        <a className="btn" href="#scan-runner">Configure scan</a>
      </PageHeader>
      <section id="scan-runner" aria-label="Run an authorized security scan">
        <ScanRunner />
      </section>
    </div>
  );
}
