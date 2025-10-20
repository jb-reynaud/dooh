import type { Dooh, Campaign } from '../types/api';

const API_BASE_URL = '/api/v1';

export const fetchDoohs = async (): Promise<Dooh[]> => {
  const response = await fetch(`${API_BASE_URL}/doohs`);
  if (!response.ok) {
    throw new Error('Failed to fetch DOOHs');
  }
  return response.json();
};

export const fetchDoohCampaigns = async (doohId: number): Promise<Campaign[]> => {
  const response = await fetch(`${API_BASE_URL}/doohs/${doohId}/campaigns`);
  if (!response.ok) {
    throw new Error(`Failed to fetch campaigns for DOOH ${doohId}`);
  }
  return response.json();
};
