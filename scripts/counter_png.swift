// 產生影片計數器的透明 PNG（每一聲一張），之後用 ffmpeg 疊到畫面上。
// 用法：swift scripts/counter_png.swift STYLE FIRST LAST OUTDIR
//   STYLE a：下方置中「n / 1000」；b：右上角小字「n」；c：右下角「n / 1000」；d：左下角只有「n」（影片用）
import AppKit

let a = CommandLine.arguments
let style = a[1], first = Int(a[2])!, last = Int(a[3])!, out = a[4]
let W = 1920, H = 1080
try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)

let font = NSFont(name: "Songti TC", size: style == "a" ? 46 : (style == "c" || style == "d" ? 36 : 34))!
let shadow = NSShadow()
shadow.shadowColor = NSColor(white: 0, alpha: 0.6)
shadow.shadowBlurRadius = 8
shadow.shadowOffset = .zero
let attrs: [NSAttributedString.Key: Any] = [
  .font: font,
  .foregroundColor: NSColor(red: 0.93, green: 0.80, blue: 0.56, alpha: 0.85),
  .shadow: shadow,
  .kern: 2,
]

for n in first...last {
  let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H,
    bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
    colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
  NSGraphicsContext.saveGraphicsState()
  NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
  let s = NSAttributedString(string: (style == "a" || style == "c") ? "\(n) / 1000" : "\(n)", attributes: attrs)
  let sz = s.size()
  // AppKit 原點在左下
  let p: NSPoint
  switch style {
  case "a": p = NSPoint(x: (CGFloat(W) - sz.width) / 2, y: 70)
  case "c": p = NSPoint(x: CGFloat(W) - sz.width - 80, y: 60)
  case "d": p = NSPoint(x: 80, y: 60)
  default:  p = NSPoint(x: CGFloat(W) - sz.width - 80, y: CGFloat(H) - sz.height - 60)
  }
  if style == "d" {
    // 數字後面一層淡暗光暈，亮的背景上也看得清楚
    let c = NSPoint(x: p.x + sz.width / 2, y: p.y + sz.height / 2)
    let r = max(sz.width, sz.height) * 0.5 + 45
    // 多段漸層、半徑處透明度剛好為 0，看不出邊緣
    let g = NSGradient(colors: [NSColor(white: 0, alpha: 0.5), NSColor(white: 0, alpha: 0.3),
                                NSColor(white: 0, alpha: 0.1), NSColor(white: 0, alpha: 0)],
                       atLocations: [0, 0.35, 0.7, 1], colorSpace: .deviceRGB)!
    g.draw(fromCenter: c, radius: 0, toCenter: c, radius: r, options: [])
  }
  s.draw(at: p)
  NSGraphicsContext.restoreGraphicsState()
  let png = rep.representation(using: .png, properties: [:])!
  try! png.write(to: URL(fileURLWithPath: String(format: "%@/%04d.png", out, n)))
}
