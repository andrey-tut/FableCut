// Text recognition with macOS Vision (no dependencies). Used by name_check.py.
//   swiftc -O promo/ocr.swift -o promo/build/ocr && promo/build/ocr a.png b.png
// Prints one JSON line per image: {"file": ..., "lines": [{"text": ..., "conf": 0.0-1.0}]}
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    var lines: [[String: Any]] = []
    if let img = NSImage(contentsOfFile: path),
       let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) {
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        req.recognitionLanguages = ["da-DK", "en-US", "uk-UA"]
        try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
        for o in req.results ?? [] {
            if let c = o.topCandidates(1).first { lines.append(["text": c.string, "conf": c.confidence]) }
        }
    }
    let out: [String: Any] = ["file": path, "lines": lines]
    let d = try! JSONSerialization.data(withJSONObject: out)
    print(String(data: d, encoding: .utf8)!)
}
