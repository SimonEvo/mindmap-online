import MindElixir from 'mind-elixir'
import type { MindElixirData, MindElixirInstance } from 'mind-elixir'
import 'mind-elixir/style.css' // required — mind-elixir ships styles separately
import '@/mindmap.css' // our overrides (scroll + per-level boxes), loaded after
import { useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { Button } from '@/components/ui'
import { exportOpml, getMap, saveMap } from '@/lib/dataService'
import type { MapDetail } from '@/lib/types'

function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

// Drag empty canvas area with the left button to pan the view. mind-elixir pans
// via CSS transform, so we use its move(dx,dy) API (not scroll). Ignores drags
// that start on a node/control so node-dragging still works.
function attachPan(el: HTMLElement, me: MindElixirInstance): () => void {
  let panning = false

  const onDown = (e: MouseEvent) => {
    if (e.button !== 0) return
    const t = e.target as HTMLElement
    if (t.closest('me-tpc, me-epd, .mind-elixir-toolbar, .circle')) return
    panning = true
    el.classList.add('panning')
  }
  const onMove = (e: MouseEvent) => {
    if (!panning) return
    me.move(e.movementX, e.movementY)
  }
  const onUp = () => {
    panning = false
    el.classList.remove('panning')
  }

  el.addEventListener('mousedown', onDown)
  window.addEventListener('mousemove', onMove)
  window.addEventListener('mouseup', onUp)
  return () => {
    el.removeEventListener('mousedown', onDown)
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
  }
}

export default function MapEditor() {
  const { id } = useParams()
  const mapId = Number(id)
  const containerRef = useRef<HTMLDivElement>(null)
  const meRef = useRef<MindElixirInstance | null>(null)
  const [meta, setMeta] = useState<MapDetail | null>(null)
  const [status, setStatus] = useState('')

  useEffect(() => {
    let cancelled = false
    let detachPan: (() => void) | undefined
    async function boot() {
      const m = await getMap(mapId)
      if (cancelled || !containerRef.current) return
      setMeta(m)

      const me = new MindElixir({
        el: containerRef.current,
        direction: MindElixir.SIDE,
        draggable: true, // drag nodes across levels (the core requirement)
        mouseSelectionButton: 2, // right-button selection → frees left-drag for pan
        // Wheel/trackpad pan both axes; Shift+wheel scrolls horizontally.
        handleWheel: (e: WheelEvent) => {
          e.preventDefault()
          const dx = e.deltaX + (e.shiftKey ? e.deltaY : 0)
          const dy = e.shiftKey ? 0 : e.deltaY
          meRef.current?.move(-dx, -dy)
        },
      })
      let data: MindElixirData
      try {
        data = m.data ? (JSON.parse(m.data) as MindElixirData) : MindElixir.new(m.title)
      } catch {
        data = MindElixir.new(m.title)
      }
      me.init(data)
      meRef.current = me

      detachPan = attachPan(containerRef.current, me)
    }
    boot()
    return () => {
      cancelled = true
      detachPan?.()
      meRef.current?.destroy?.()
      meRef.current = null
    }
  }, [mapId])

  async function save() {
    if (!meRef.current) return
    setStatus('保存中…')
    const data = JSON.stringify(meRef.current.getData())
    await saveMap(mapId, { data })
    setStatus('已保存 ' + new Date().toLocaleTimeString())
  }

  async function pngExport() {
    const blob = await meRef.current?.exportPng()
    if (blob) downloadBlob(blob, `${meta?.title ?? 'mindmap'}.png`)
  }

  function svgExport() {
    const blob = meRef.current?.exportSvg()
    if (blob) downloadBlob(blob, `${meta?.title ?? 'mindmap'}.svg`)
  }

  function fullscreen() {
    containerRef.current?.requestFullscreen?.()
  }

  return (
    <div className="flex h-full flex-col">
      <header className="flex items-center gap-2 border-b border-slate-200 bg-white px-4 py-2">
        <Link
          to={meta ? `/folder/${meta.folder_id}` : '/'}
          className="text-sm text-slate-500 hover:underline"
        >
          ← 返回
        </Link>
        <h1 className="ml-2 flex-1 truncate font-medium text-slate-900">
          {meta?.title ?? '…'}
        </h1>
        <span className="mr-2 text-xs text-slate-400">{status}</span>
        <Button onClick={save}>保存</Button>
        <Button variant="ghost" onClick={fullscreen}>
          全屏
        </Button>
        <Button variant="ghost" onClick={pngExport}>
          PNG
        </Button>
        <Button variant="ghost" onClick={svgExport}>
          SVG
        </Button>
        <Button
          variant="ghost"
          onClick={() => meta && exportOpml(mapId, meta.title)}
        >
          OPML
        </Button>
      </header>
      <div ref={containerRef} className="min-h-0 flex-1 bg-slate-50" />
    </div>
  )
}
