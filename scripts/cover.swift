// YouTube 封面：靜止圖裁成 1280×720，疊暗漸層和標題字。
// 用法：swift scripts/cover.swift LAYOUT BG.png OUT.jpg
//   LAYOUT a：右側直書；d：右側橫書兩行；e：下方橫書置中（a／d／e 用畫面 2 佛像近景）
//          b：下方置中（畫面 3 蓮花池）；c：上方置中（畫面 1 大殿）
import AppKit

let a = CommandLine.arguments
let layout = a[1], bgPath = a[2], out = a[3]
let W: CGFloat = 1280, H: CGFloat = 720

// 系統下載的字型（魏碑、楷體）不一定已啟用，直接註冊檔案
for dir in ["/System/Library/AssetsV2/com_apple_MobileAsset_Font8", "/System/Library/AssetsV2/com_apple_MobileAsset_Font7"] {
  if let e = FileManager.default.enumerator(atPath: dir) {
    for case let p as String in e where p.hasSuffix("WeibeiTC-Bold.otf") || p.hasSuffix("Kaiti.ttc") {
      CTFontManagerRegisterFontsForURL(URL(fileURLWithPath: dir + "/" + p) as CFURL, .process, nil)
    }
  }
}
func font(_ size: CGFloat) -> NSFont {
  NSFont(name: "WeibeiTC-Bold", size: size) ?? NSFont(name: "STKaiti", size: size) ?? NSFont(name: "Songti TC", size: size)!
}

let gold = NSColor(red: 0.98, green: 0.86, blue: 0.58, alpha: 1)
func attrs(_ size: CGFloat, kern: CGFloat, glow: CGFloat) -> [NSAttributedString.Key: Any] {
  let sh = NSShadow()
  sh.shadowColor = NSColor(red: 0.12, green: 0.05, blue: 0, alpha: 0.95)
  sh.shadowBlurRadius = glow
  sh.shadowOffset = .zero
  return [.font: font(size), .foregroundColor: gold, .shadow: sh, .kern: kern]
}

let bg = NSImage(contentsOfFile: bgPath)!
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: Int(W), pixelsHigh: Int(H),
  bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
  colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
NSGraphicsContext.current!.imageInterpolation = .high

// 等比縮放裁滿 16:9
let s = max(W / bg.size.width, H / bg.size.height)
let dw = bg.size.width * s, dh = bg.size.height * s
bg.draw(in: NSRect(x: (W - dw) / 2, y: (H - dh) / 2, width: dw, height: dh))

func shade(_ from: NSPoint, _ to: NSPoint, _ alpha: CGFloat) {
  NSGradient(colors: [NSColor(white: 0, alpha: alpha), NSColor(white: 0, alpha: 0)])!
    .draw(from: from, to: to, options: [])
}
func draw(_ t: String, _ at: NSPoint, _ at2: [NSAttributedString.Key: Any]) {
  let str = NSAttributedString(string: t, attributes: at2)
  str.draw(at: at)  // 第二次疊一層加深光暈，讓字在亮處也站得住
  str.draw(at: at)
}
func centered(_ t: String, y: CGFloat, _ at2: [NSAttributedString.Key: Any]) {
  let w = NSAttributedString(string: t, attributes: at2).size().width
  draw(t, NSPoint(x: (W - w) / 2, y: y), at2)
}
// 直書：一字一行，x 為欄中心，top 為第一字頂端
func vertical(_ t: String, x: CGFloat, top: CGFloat, _ at2: [NSAttributedString.Key: Any], gap: CGFloat = 0) {
  var y = top
  for ch in t {
    let str = NSAttributedString(string: String(ch), attributes: at2)
    let sz = str.size()
    y -= sz.height + gap
    draw(String(ch), NSPoint(x: x - sz.width / 2, y: y), at2)
  }
}

switch layout {
case "a":
  shade(NSPoint(x: W, y: 0), NSPoint(x: W * 0.68, y: 0), 0.75)
  vertical("地藏菩薩", x: 1150, top: 690, attrs(132, kern: 0, glow: 18), gap: -14)
  vertical("聖號一千聲", x: 1022, top: 640, attrs(58, kern: 0, glow: 12), gap: -4)
case "b":
  shade(NSPoint(x: 0, y: 0), NSPoint(x: 0, y: H * 0.5), 0.8)
  centered("地藏菩薩聖號", y: 120, attrs(124, kern: 10, glow: 20))
  centered("一千聲・共修", y: 50, attrs(56, kern: 8, glow: 12))
case "d":  // 橫書，右側兩行靠右（畫面 2）
  shade(NSPoint(x: W, y: 0), NSPoint(x: W * 0.66, y: 0), 0.8)
  let t1 = attrs(96, kern: 4, glow: 18), t2 = attrs(50, kern: 6, glow: 12)
  let w1 = NSAttributedString(string: "地藏菩薩", attributes: t1).size().width
  let w2 = NSAttributedString(string: "聖號一千聲", attributes: t2).size().width
  draw("地藏菩薩", NSPoint(x: W - 40 - w1, y: H - 250), t1)
  draw("聖號一千聲", NSPoint(x: W - 44 - w2, y: H - 330), t2)
case "e":  // 橫書，下方置中（畫面 2，壓在供桌上）
  shade(NSPoint(x: 0, y: 0), NSPoint(x: 0, y: H * 0.4), 0.85)
  centered("地藏菩薩聖號", y: 85, attrs(112, kern: 10, glow: 20))
  centered("一千聲", y: 25, attrs(52, kern: 14, glow: 12))
default:
  shade(NSPoint(x: 0, y: H), NSPoint(x: 0, y: H * 0.5), 0.8)
  centered("地藏菩薩聖號", y: H - 190, attrs(124, kern: 10, glow: 20))
  centered("一千聲・共修", y: H - 262, attrs(56, kern: 8, glow: 12))
}

NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .jpeg, properties: [.compressionFactor: 0.92])!.write(to: URL(fileURLWithPath: out))
