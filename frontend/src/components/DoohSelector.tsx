import { Select } from '@mantine/core';
import { useEffect, useState } from 'react';
import { fetchDoohs } from '../services/api';
import type { Dooh } from '../types/api';

interface DoohSelectorProps {
  onDoohSelect: (doohId: number | null) => void;
  selectedDoohId: number | null;
}

export function DoohSelector({ onDoohSelect, selectedDoohId }: DoohSelectorProps) {
  const [doohs, setDoohs] = useState<Dooh[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadDoohs = async () => {
      try {
        setLoading(true);
        const data = await fetchDoohs();
        setDoohs(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load DOOHs');
      } finally {
        setLoading(false);
      }
    };

    loadDoohs();
  }, []);

  const doohOptions = doohs.map((dooh) => ({
    value: dooh.id.toString(),
    label: dooh.name,
  }));

  return (
    <Select
      label="Select DOOH Display"
      placeholder={loading ? 'Loading...' : 'Choose a DOOH display'}
      data={doohOptions}
      value={selectedDoohId?.toString() || null}
      onChange={(value) => onDoohSelect(value ? parseInt(value, 10) : null)}
      disabled={loading}
      error={error}
      searchable
      clearable
      size="md"
    />
  );
}
