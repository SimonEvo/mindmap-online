export interface FolderSummary {
  id: number
  name: string
  parent_id: number | null
  map_count: number
  created_at: string
  updated_at: string
}

export interface MapSummary {
  id: number
  folder_id: number
  title: string
  created_at: string
  updated_at: string
}

export interface MapDetail extends MapSummary {
  data: string // opaque mind-elixir getData() JSON string
}

export type ImportFormat = 'opml' | 'markdown'
