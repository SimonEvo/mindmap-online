import { useMemo, useState } from 'react'

import { Button, Modal } from '@/components/ui'
import type { FolderSummary } from '@/lib/types'

interface Props {
  open: boolean
  onClose: () => void
  title: string
  folders: FolderSummary[]
  /** Folder ids that can't be chosen (e.g. the moved folder + its descendants). */
  disabledIds?: Set<number>
  /** Whether "顶层 (root)" is a valid destination. */
  allowRoot?: boolean
  currentParentId?: number | null
  onPick: (targetId: number | null) => void
}

interface TreeNode extends FolderSummary {
  children: TreeNode[]
}

function buildTree(folders: FolderSummary[]): TreeNode[] {
  const byId = new Map<number, TreeNode>()
  folders.forEach((f) => byId.set(f.id, { ...f, children: [] }))
  const roots: TreeNode[] = []
  byId.forEach((node) => {
    if (node.parent_id != null && byId.has(node.parent_id)) {
      byId.get(node.parent_id)!.children.push(node)
    } else {
      roots.push(node)
    }
  })
  return roots
}

export function MoveModal({
  open,
  onClose,
  title,
  folders,
  disabledIds,
  allowRoot = true,
  currentParentId,
  onPick,
}: Props) {
  const tree = useMemo(() => buildTree(folders), [folders])
  const [selected, setSelected] = useState<number | null>(null)

  function row(node: TreeNode, depth: number) {
    const disabled = disabledIds?.has(node.id)
    const isCurrent = node.id === currentParentId
    return (
      <div key={node.id}>
        <button
          disabled={disabled}
          onClick={() => setSelected(node.id)}
          className={
            'flex w-full items-center rounded px-2 py-1 text-left text-sm ' +
            (disabled
              ? 'cursor-not-allowed text-slate-300'
              : selected === node.id
                ? 'bg-slate-900 text-white'
                : 'text-slate-700 hover:bg-slate-100')
          }
          style={{ paddingLeft: 8 + depth * 16 }}
        >
          📁 {node.name}
          {isCurrent && <span className="ml-2 text-xs opacity-60">(当前)</span>}
        </button>
        {node.children.map((c) => row(c, depth + 1))}
      </div>
    )
  }

  return (
    <Modal open={open} onClose={onClose} title={title}>
      <div className="mb-3 max-h-72 overflow-auto rounded border border-slate-200 p-1">
        {allowRoot && (
          <button
            onClick={() => setSelected(null)}
            className={
              'flex w-full items-center rounded px-2 py-1 text-left text-sm ' +
              (selected === null
                ? 'bg-slate-900 text-white'
                : 'text-slate-700 hover:bg-slate-100')
            }
          >
            🏠 顶层
            {currentParentId == null && (
              <span className="ml-2 text-xs opacity-60">(当前)</span>
            )}
          </button>
        )}
        {tree.map((n) => row(n, 0))}
      </div>
      <div className="flex justify-end gap-2">
        <Button variant="ghost" onClick={onClose}>
          取消
        </Button>
        <Button onClick={() => onPick(selected)}>移动到这里</Button>
      </div>
    </Modal>
  )
}
