import {useState} from 'react'

export const useBoxWidth = () => {
  const [width, setWidth] = useState(0)
  const ref = (node: HTMLDivElement | null) => {
    if (node === null) return
    const observer = new ResizeObserver((entries) => {
      const box = entries[0]
      if (box !== undefined) setWidth(Math.floor(box.contentRect.width))
    })
    observer.observe(node)
    return () => {
      observer.disconnect()
    }
  }
  return {ref, width}
}
