import { useEffect, useRef } from 'react'
import * as echarts from 'echarts/core'
import { LineChart, ScatterChart, CustomChart } from 'echarts/charts'
import {
  GridComponent, TooltipComponent, DataZoomComponent, MarkAreaComponent, MarkLineComponent,
  AxisPointerComponent, LegendComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

echarts.use([LineChart, ScatterChart, CustomChart, GridComponent, TooltipComponent, DataZoomComponent,
  MarkAreaComponent, MarkLineComponent, AxisPointerComponent, LegendComponent, CanvasRenderer])

export type EChartsOption = echarts.EChartsCoreOption

type Props = {
  option: EChartsOption
  height: number
  onZoom?: (range: [number, number] | null) => void
  onClick?: (params: { seriesId?: string; data?: unknown; value?: unknown }) => void
}

export function EChart({ option, height, onZoom, onClick }: Props) {
  const ref = useRef<HTMLDivElement>(null)
  const chart = useRef<echarts.ECharts | null>(null)
  const handlers = useRef({ onZoom, onClick })
  handlers.current = { onZoom, onClick }

  useEffect(() => {
    const instance = echarts.init(ref.current!, undefined, { renderer: 'canvas' })
    chart.current = instance
    let timer: number | undefined
    instance.on('datazoom', () => {
      window.clearTimeout(timer)
      timer = window.setTimeout(() => {
        const zoom = (instance.getOption() as { dataZoom?: { start: number; end: number; startValue: number; endValue: number }[] }).dataZoom?.[0]
        if (!zoom) return
        handlers.current.onZoom?.(zoom.start <= 0.01 && zoom.end >= 99.99 ? null : [zoom.startValue, zoom.endValue])
      }, 250)
    })
    instance.on('click', (p) => handlers.current.onClick?.(p as never))
    const observer = new ResizeObserver(() => instance.resize())
    observer.observe(ref.current!)
    return () => { observer.disconnect(); window.clearTimeout(timer); instance.dispose() }
  }, [])

  useEffect(() => { chart.current?.setOption(option, { notMerge: true, lazyUpdate: true }) }, [option])

  return <div ref={ref} style={{ height }} className="w-full" />
}
