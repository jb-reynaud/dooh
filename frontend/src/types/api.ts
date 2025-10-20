export interface Dooh {
  id: number;
  name: string;
  creator_id: number;
  created_at: string;
  updated_at: string;
}

export interface Campaign {
  id: number;
  asset_url: string;
  duration: number;
  order: number;
  creator_id: number;
  created_at: string;
  updated_at: string;
}
