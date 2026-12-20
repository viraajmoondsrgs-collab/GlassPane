import os
from Cocoa import (
    NSImage, NSMakeSize, NSMakeRect, NSColor, NSBezierPath,
    NSFont, NSAttributedString, NSForegroundColorAttributeName,
    NSFontAttributeName, NSBitmapImageRep, NSPNGFileType,
    NSAffineTransform, NSShadow
)
from Quartz import CIImage, CIFilter, kCIInputImageKey, kCIInputRadiusKey, CIContext

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(BASE_DIR, "glasspane_bg.png")

def draw_diamond(cx, cy, size, angle_deg, color):
    t = NSAffineTransform.transform()
    t.translateXBy_yBy_(cx, cy)
    t.rotateByDegrees_(angle_deg)
    t.concat()
    color.setFill()
    path = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(
        NSMakeRect(-size / 2.0, -size / 2.0, size, size), size * 0.18, size * 0.18
    )
    path.fill()
    t.invert()
    t.concat()

def build_clean_bg(w=660, h=400):
    # 1. Render glowing orbs & floating glass shards onto a base layer
    raw = NSImage.alloc().initWithSize_(NSMakeSize(w, h))
    raw.lockFocus()

    NSColor.colorWithCalibratedRed_green_blue_alpha_(0.05, 0.07, 0.11, 1.0).setFill()
    NSBezierPath.fillRect_(NSMakeRect(0, 0, w, h))

    # Glowing color orbs
    orbs = [
        (170, 220, 210, (0.0, 0.85, 1.0, 0.48)),   # Neon Cyan behind left box
        (485, 195, 220, (0.25, 0.45, 1.0, 0.45)),  # Electric Blue behind right box
        (330, 140, 180, (0.65, 0.25, 0.95, 0.35)), # Soft Violet center glow
    ]
    for ox, oy, r, (cr, cg, cb, ca) in orbs:
        NSColor.colorWithCalibratedRed_green_blue_alpha_(cr, cg, cb, ca).setFill()
        NSBezierPath.bezierPathWithOvalInRect_(NSMakeRect(ox - r / 2, oy - r / 2, r, r)).fill()

    # Floating geometric shards (matching the ❖ motif)
    draw_diamond(125, 115, 78, 28, NSColor.colorWithCalibratedRed_green_blue_alpha_(0.35, 0.85, 1.0, 0.32))
    draw_diamond(545, 290, 86, 22, NSColor.colorWithCalibratedRed_green_blue_alpha_(0.72, 0.35, 1.0, 0.34))
    draw_diamond(195, 185, 95, 18, NSColor.colorWithCalibratedRed_green_blue_alpha_(0.55, 0.45, 0.95, 0.25))
    draw_diamond(465, 200, 90, -16, NSColor.colorWithCalibratedRed_green_blue_alpha_(0.20, 0.75, 1.0, 0.25))

    raw_rep = NSBitmapImageRep.alloc().initWithFocusedViewRect_(NSMakeRect(0, 0, w, h))
    raw.unlockFocus()

    # 2. Apply real GPU CoreImage Gaussian Blur
    ci_in = CIImage.alloc().initWithBitmapImageRep_(raw_rep)
    blur = CIFilter.filterWithName_("CIGaussianBlur")
    blur.setValue_forKey_(ci_in, kCIInputImageKey)
    blur.setValue_forKey_(28.0, kCIInputRadiusKey)
    ci_out = blur.outputImage()

    ctx = CIContext.contextWithOptions_(None)
    cg_blurred = ctx.createCGImage_fromRect_(ci_out, NSMakeRect(0, 0, w, h))
    blurred_img = NSImage.alloc().initWithCGImage_size_(cg_blurred, NSMakeSize(w, h))

    # 3. Composite crisp frosted glass UI & vector text on top
    final = NSImage.alloc().initWithSize_(NSMakeSize(w, h))
    final.lockFocus()

    blurred_img.drawInRect_(NSMakeRect(0, 0, w, h))

    # Full-frame frosted glass overlay tint + specular border
    outer = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(NSMakeRect(12, 12, w - 24, h - 24), 22, 22)
    NSColor.colorWithCalibratedRed_green_blue_alpha_(0.12, 0.15, 0.21, 0.38).setFill()
    outer.fill()
    NSColor.colorWithCalibratedRed_green_blue_alpha_(1.0, 1.0, 1.0, 0.16).setStroke()
    outer.setLineWidth_(1.2)
    outer.stroke()

    # Left & Right frosted drop-zone squircles (aligned with {175, 195} & {485, 195})
    for cx in (175, 485):
        box = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(NSMakeRect(cx - 72, 130, 144, 144), 28, 28)
        NSColor.colorWithCalibratedRed_green_blue_alpha_(1.0, 1.0, 1.0, 0.08).setFill()
        box.fill()
        NSColor.colorWithCalibratedRed_green_blue_alpha_(1.0, 1.0, 1.0, 0.24).setStroke()
        box.setLineWidth_(1.2)
        box.stroke()

    # Glowing cyan chevron arrow in the center
    glow = NSShadow.alloc().init()
    glow.setShadowColor_(NSColor.colorWithCalibratedRed_green_blue_alpha_(0.0, 0.9, 1.0, 0.85))
    glow.setShadowBlurRadius_(12.0)
    glow.set()

    chev = NSBezierPath.bezierPath()
    chev.setLineWidth_(5.5)
    chev.setLineCapStyle_(1) # Round cap
    chev.setLineJoinStyle_(1) # Round join
    chev.moveToPoint_((318, 222))
    chev.lineToPoint_((342, 202))
    chev.lineToPoint_((318, 182))
    NSColor.colorWithCalibratedRed_green_blue_alpha_(0.15, 0.92, 1.0, 1.0).setStroke()
    chev.stroke()

    NSShadow.alloc().init().set() # Reset shadow

    # Title: "GlassPane"
    t_attrs = {
        NSFontAttributeName: NSFont.boldSystemFontOfSize_(34),
        NSForegroundColorAttributeName: NSColor.whiteColor()
    }
    title = NSAttributedString.alloc().initWithString_attributes_("GlassPane", t_attrs)
    title.drawAtPoint_(((w - title.size().width) / 2.0, h - 76))

    # Subtitle: "Drag the app into your Applications"
    s_attrs = {
        NSFontAttributeName: NSFont.systemFontOfSize_(14.5),
        NSForegroundColorAttributeName: NSColor.colorWithCalibratedRed_green_blue_alpha_(0.78, 0.84, 0.92, 0.85)
    }
    sub = NSAttributedString.alloc().initWithString_attributes_("Drag the app into your Applications", s_attrs)
    sub.drawAtPoint_(((w - sub.size().width) / 2.0, 42))

    rep = NSBitmapImageRep.alloc().initWithFocusedViewRect_(NSMakeRect(0, 0, w, h))
    final.unlockFocus()
    rep.representationUsingType_properties_(NSPNGFileType, {}).writeToFile_atomically_(OUT_PATH, True)
    print(f"Saved clean watermark-free background to: {OUT_PATH}")

if __name__ == "__main__":
    build_clean_bg()
