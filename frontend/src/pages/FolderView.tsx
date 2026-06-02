import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { MoveModal } from '@/components/MoveModal'
import { Button, Input, Modal } from '@/components/ui'
import {
  createFolder,
  createMap,
  deleteFolder,
  deleteMap,
  importMap,
  importXmind,
  listFolders,
  listMaps,
  moveFolder,
  moveMap,
  renameFolder,
} from '@/lib/dataService'
import type { FolderSummary, ImportFormat, MapSummary } from '@/lib/types'
import { useAuth } from '@/store/auth'

type MoveTarget =
  | { kind: 'folder'; id: number; name: string; parentId: number | null }
  | { kind: 'map'; id: number; name: string; folderId: number }

function descendantIds(folders: FolderSummary[], rootId: number): Set<number> {
  const childrenOf = new Map<number, number[]>()
  folders.forEach((f) => {
    if (f.parent_id != null) {
      childrenOf.set(f.parent_id, [...(childrenOf.get(f.parent_id) ?? []), f.id])
    }
  })
  const out = new Set<number>([rootId])
  const stack = [rootId]
  while (stack.length) {
    const cur = stack.pop()!
    for (const c of childrenOf.get(cur) ?? []) {
      out.add(c)
      stack.push(c)
    }
  }
  return out
}

export default function FolderView() {
  const { id } = useParams()
  const folderId = id ? Number(id) : null // null = root
  const navigate = useNavigate()
  const logout = useAuth((s) => s.logout)

  const [folders, setFolders] = useState<FolderSummary[]>([])
  const [maps, setMaps] = useState<MapSummary[]>([])

  const [newFolderOpen, setNewFolderOpen] = useState(false)
  const [folderName, setFolderName] = useState('')
  const [importOpen, setImportOpen] = useState(false)
  const [fmt, setFmt] = useState<ImportFormat>('markdown')
  const [content, setContent] = useState('')
  const [title, setTitle] = useState('')
  const [error, setError] = useState('')
  const [moveTarget, setMoveTarget] = useState<MoveTarget | null>(null)
  const xmindInput = useRef<HTMLInputElement>(null)

  async function refresh() {
    const all = await listFolders()
    setFolders(all)
    setMaps(folderId != null ? await listMaps(folderId) : [])
  }
  useEffect(() => {
    refresh()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [folderId])

  const current = folders.find((f) => f.id === folderId) ?? null
  const childFolders = useMemo(
    () => folders.filter((f) => f.parent_id === folderId),
    [folders, folderId],
  )

  // Breadcrumb: walk parent chain up to root.
  const crumbs = useMemo(() => {
    const path: FolderSummary[] = []
    let cur = current
    const byId = new Map(folders.map((f) => [f.id, f]))
    while (cur) {
      path.unshift(cur)
      cur = cur.parent_id != null ? (byId.get(cur.parent_id) ?? null) : null
    }
    return path
  }, [current, folders])

  async function addFolder() {
    setError('')
    try {
      await createFolder(folderName.trim(), folderId)
      setFolderName('')
      setNewFolderOpen(false)
      refresh()
    } catch (e) {
      setError(e instanceof Error ? e.message : '创建失败')
    }
  }

  async function renameF(f: FolderSummary) {
    const next = prompt('重命名文件夹', f.name)
    if (!next || next === f.name) return
    await renameFolder(f.id, next.trim()).catch((e) => alert(e.message))
    refresh()
  }

  async function removeF(f: FolderSummary) {
    if (!confirm(`删除「${f.name}」及其所有子文件夹和图?`)) return
    await deleteFolder(f.id)
    refresh()
  }

  async function addBlankMap() {
    if (folderId == null) return
    const t = prompt('新思维导图标题', '未命名')
    if (!t) return
    const m = await createMap(folderId, t.trim())
    navigate(`/map/${m.id}`)
  }

  async function doImport() {
    if (folderId == null) return
    setError('')
    try {
      const m = await importMap(folderId, fmt, content, title.trim() || undefined)
      setImportOpen(false)
      setContent('')
      setTitle('')
      navigate(`/map/${m.id}`)
    } catch (e) {
      setError(e instanceof Error ? e.message : '导入失败')
    }
  }

  async function onXmindPick(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    e.target.value = ''
    if (!file || folderId == null) return
    try {
      const created = await importXmind(folderId, file)
      if (created.length === 1) navigate(`/map/${created[0].id}`)
      else refresh()
    } catch (err) {
      alert(err instanceof Error ? err.message : '导入失败')
    }
  }

  async function removeMap(m: MapSummary) {
    if (!confirm(`删除「${m.title}」?`)) return
    await deleteMap(m.id)
    refresh()
  }

  async function doMove(targetId: number | null) {
    if (!moveTarget) return
    try {
      if (moveTarget.kind === 'folder') {
        await moveFolder(moveTarget.id, targetId)
      } else if (targetId != null) {
        await moveMap(moveTarget.id, targetId)
      } else {
        alert('图必须放在某个文件夹里')
        return
      }
      setMoveTarget(null)
      refresh()
    } catch (e) {
      alert(e instanceof Error ? e.message : '移动失败')
    }
  }

  return (
    <div className="mx-auto max-w-3xl p-6">
      {/* Breadcrumb + logout */}
      <header className="mb-5 flex items-center justify-between">
        <nav className="flex flex-wrap items-center gap-1 text-sm text-slate-500">
          <Link to="/" className="hover:underline">
            🏠 全部
          </Link>
          {crumbs.map((c) => (
            <span key={c.id} className="flex items-center gap-1">
              <span>/</span>
              <Link to={`/folder/${c.id}`} className="hover:underline">
                {c.name}
              </Link>
            </span>
          ))}
        </nav>
        <Button
          variant="ghost"
          onClick={() => {
            logout()
            navigate('/login')
          }}
        >
          退出
        </Button>
      </header>

      <div className="mb-4 flex flex-wrap gap-2">
        <Button onClick={() => setNewFolderOpen(true)}>+ 新建文件夹</Button>
        {folderId != null && (
          <>
            <Button onClick={addBlankMap}>+ 新建图</Button>
            <Button variant="ghost" onClick={() => setImportOpen(true)}>
              导入文本
            </Button>
            <Button variant="ghost" onClick={() => xmindInput.current?.click()}>
              导入 .xmind
            </Button>
            <input
              ref={xmindInput}
              type="file"
              accept=".xmind"
              hidden
              onChange={onXmindPick}
            />
          </>
        )}
      </div>

      {/* Sub-folders */}
      <ul className="mb-3 space-y-2">
        {childFolders.map((f) => (
          <li
            key={f.id}
            className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-3 hover:border-slate-400"
          >
            <Link to={`/folder/${f.id}`} className="flex-1">
              <span className="mr-2">📁</span>
              <span className="font-medium text-slate-900">{f.name}</span>
              <span className="ml-2 text-sm text-slate-400">
                {f.map_count} 张图
              </span>
            </Link>
            <div className="flex gap-1">
              <Button
                variant="ghost"
                onClick={() =>
                  setMoveTarget({
                    kind: 'folder',
                    id: f.id,
                    name: f.name,
                    parentId: f.parent_id,
                  })
                }
              >
                移动
              </Button>
              <Button variant="ghost" onClick={() => renameF(f)}>
                重命名
              </Button>
              <Button variant="danger" onClick={() => removeF(f)}>
                删除
              </Button>
            </div>
          </li>
        ))}
      </ul>

      {/* Maps in this folder */}
      <ul className="space-y-2">
        {maps.map((m) => (
          <li
            key={m.id}
            className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-3 hover:border-slate-400"
          >
            <Link to={`/map/${m.id}`} className="flex-1 text-slate-900">
              <span className="mr-2">🧠</span>
              <span className="font-medium">{m.title}</span>
            </Link>
            <span className="mr-3 text-xs text-slate-400">
              {new Date(m.updated_at).toLocaleDateString()}
            </span>
            <div className="flex gap-1">
              <Button
                variant="ghost"
                onClick={() =>
                  setMoveTarget({
                    kind: 'map',
                    id: m.id,
                    name: m.title,
                    folderId: m.folder_id,
                  })
                }
              >
                移动
              </Button>
              <Button variant="danger" onClick={() => removeMap(m)}>
                删除
              </Button>
            </div>
          </li>
        ))}
      </ul>

      {childFolders.length === 0 && maps.length === 0 && (
        <p className="text-sm text-slate-500">
          {folderId == null ? '还没有文件夹,点上方新建。' : '这个文件夹是空的。'}
        </p>
      )}

      {/* New folder modal */}
      <Modal
        open={newFolderOpen}
        onClose={() => setNewFolderOpen(false)}
        title={folderId == null ? '新建文件夹' : '新建子文件夹'}
      >
        <Input
          autoFocus
          placeholder="文件夹名"
          value={folderName}
          onChange={(e) => setFolderName(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && addFolder()}
          className="mb-3 w-full"
        />
        {error && <p className="mb-2 text-sm text-red-600">{error}</p>}
        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={() => setNewFolderOpen(false)}>
            取消
          </Button>
          <Button onClick={addFolder}>创建</Button>
        </div>
      </Modal>

      {/* Import text modal */}
      <Modal open={importOpen} onClose={() => setImportOpen(false)} title="导入思维导图">
        <div className="mb-3 flex gap-2 text-sm">
          {(['markdown', 'opml'] as ImportFormat[]).map((f) => (
            <button
              key={f}
              onClick={() => setFmt(f)}
              className={
                'rounded-md px-3 py-1 ' +
                (fmt === f ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700')
              }
            >
              {f === 'markdown' ? 'Markdown' : 'OPML'}
            </button>
          ))}
        </div>
        <Input
          placeholder="标题(可选)"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="mb-2 w-full"
        />
        <textarea
          className="mb-2 h-40 w-full rounded-md border border-slate-300 p-2 font-mono text-sm outline-none focus:border-slate-900"
          placeholder={
            fmt === 'markdown'
              ? '- 中心主题\n  - 分支一\n    - 子节点\n  - 分支二'
              : '<opml>…</opml>'
          }
          value={content}
          onChange={(e) => setContent(e.target.value)}
        />
        {error && <p className="mb-2 text-sm text-red-600">{error}</p>}
        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={() => setImportOpen(false)}>
            取消
          </Button>
          <Button onClick={doImport} disabled={!content.trim()}>
            导入
          </Button>
        </div>
      </Modal>

      {/* Move modal */}
      {moveTarget && (
        <MoveModal
          open
          onClose={() => setMoveTarget(null)}
          title={`移动「${moveTarget.name}」到…`}
          folders={folders}
          allowRoot={moveTarget.kind === 'folder'}
          disabledIds={
            moveTarget.kind === 'folder'
              ? descendantIds(folders, moveTarget.id)
              : undefined
          }
          currentParentId={
            moveTarget.kind === 'folder' ? moveTarget.parentId : moveTarget.folderId
          }
          onPick={doMove}
        />
      )}
    </div>
  )
}
