// All API calls funnel through here (mirrors dashboard convention).

import { apiFetch, getToken, setToken } from './apiClient'
import type { FolderSummary, ImportFormat, MapDetail, MapSummary } from './types'

// ---- auth ----
export async function login(password: string): Promise<void> {
  const { token } = await apiFetch<{ token: string }>('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify({ password }),
  })
  setToken(token)
}

export function isLoggedIn(): boolean {
  return !!getToken()
}

// ---- folders ----
export function listFolders(): Promise<FolderSummary[]> {
  return apiFetch('/api/folders')
}

export function createFolder(
  name: string,
  parentId: number | null = null,
): Promise<FolderSummary> {
  return apiFetch('/api/folders', {
    method: 'POST',
    body: JSON.stringify({ name, parent_id: parentId }),
  })
}

export function renameFolder(id: number, name: string): Promise<FolderSummary> {
  return apiFetch(`/api/folders/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ name }),
  })
}

// Re-parent a folder. parentId null = move to top level.
export function moveFolder(
  id: number,
  parentId: number | null,
): Promise<FolderSummary> {
  return apiFetch(`/api/folders/${id}`, {
    method: 'PATCH',
    body: JSON.stringify({ parent_id: parentId, move_parent: true }),
  })
}

// Move a map into another folder.
export function moveMap(id: number, folderId: number): Promise<MapDetail> {
  return apiFetch(`/api/maps/${id}`, {
    method: 'PUT',
    body: JSON.stringify({ folder_id: folderId }),
  })
}

export function deleteFolder(id: number): Promise<void> {
  return apiFetch(`/api/folders/${id}`, { method: 'DELETE' })
}

// ---- maps ----
export function listMaps(folderId: number): Promise<MapSummary[]> {
  return apiFetch(`/api/folders/${folderId}/maps`)
}

export function getMap(id: number): Promise<MapDetail> {
  return apiFetch(`/api/maps/${id}`)
}

export function createMap(
  folderId: number,
  title: string,
  data = '',
): Promise<MapDetail> {
  return apiFetch(`/api/folders/${folderId}/maps`, {
    method: 'POST',
    body: JSON.stringify({ title, data }),
  })
}

export function saveMap(
  id: number,
  patch: { title?: string; data?: string },
): Promise<MapDetail> {
  return apiFetch(`/api/maps/${id}`, {
    method: 'PUT',
    body: JSON.stringify(patch),
  })
}

export function deleteMap(id: number): Promise<void> {
  return apiFetch(`/api/maps/${id}`, { method: 'DELETE' })
}

// ---- import / export ----
export function importMap(
  folderId: number,
  format: ImportFormat,
  content: string,
  title?: string,
): Promise<MapDetail> {
  return apiFetch(`/api/folders/${folderId}/maps/import`, {
    method: 'POST',
    body: JSON.stringify({ format, content, title }),
  })
}

// .xmind import: upload the file, backend creates one map per sheet.
export function importXmind(folderId: number, file: File): Promise<MapDetail[]> {
  const form = new FormData()
  form.append('file', file)
  return apiFetch(`/api/folders/${folderId}/maps/import-xmind`, {
    method: 'POST',
    body: form,
  })
}

// OPML export returns a file; trigger a browser download.
export async function exportOpml(id: number, filename: string): Promise<void> {
  const xml = await apiFetch<string>(`/api/maps/${id}/export/opml`, {
    method: 'POST',
  })
  const blob = new Blob([xml], { type: 'text/x-opml' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename.endsWith('.opml') ? filename : `${filename}.opml`
  a.click()
  URL.revokeObjectURL(url)
}
