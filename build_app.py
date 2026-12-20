import os, shutil, subprocess, sys
from Cocoa import (
    NSImage, NSMakeSize, NSMakeRect, NSColor, NSBezierPath,
    NSFont, NSAttributedString, NSForegroundColorAttributeName,
    NSFontAttributeName, NSBitmapImageRep, NSPNGFileType
)

SCRIPT_NAME = "/Users/suhani/blur_window.py"
APP_NAME = "GlassPane"
BUNDLE_ID = "com.trio.windowmanager.glasspane"
VERSION = "1.6"

def render_png(size, path):
    img = NSImage.alloc().initWithSize_(NSMakeSize(size, size))
    img.lockFocus()

    pad = size * 0.08
    box = NSMakeRect(pad, pad, size - pad * 2, size - pad * 2)
    radius = size * 0.22
    bg = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(box, radius, radius)

    NSColor.colorWithCalibratedRed_green_blue_alpha_(0.11, 0.13, 0.18, 1.0).setFill()
    bg.fill()

    NSColor.colorWithCalibratedRed_green_blue_alpha_(0.35, 0.85, 1.0, 0.45).setStroke()
    bg.setLineWidth_(max(1.5, size * 0.015))
    bg.stroke()

    font = NSFont.systemFontOfSize_(size * 0.56)
    attrs = {
        NSFontAttributeName: font,
        NSForegroundColorAttributeName: NSColor.whiteColor()
    }
    symbol = NSAttributedString.alloc().initWithString_attributes_("❖", attrs)
    txt_size = symbol.size()
    x = (size - txt_size.width) / 2.0
    y = (size - txt_size.height) / 2.0
    symbol.drawAtPoint_((x, y))

    rep = NSBitmapImageRep.alloc().initWithFocusedViewRect_(NSMakeRect(0, 0, size, size))
    img.unlockFocus()
    png_data = rep.representationUsingType_properties_(NSPNGFileType, {})
    png_data.writeToFile_atomically_(path, True)

def create_icns(icns_path):
    iconset = "GlassPane.iconset"
    if os.path.exists(iconset):
        shutil.rmtree(iconset)
    os.makedirs(iconset)

    specs = [
        ("icon_16x16.png", 16), ("icon_16x16@2x.png", 32),
        ("icon_32x32.png", 32), ("icon_32x32@2x.png", 64),
        ("icon_128x128.png", 128), ("icon_128x128@2x.png", 256),
        ("icon_256x256.png", 256), ("icon_256x256@2x.png", 512),
        ("icon_512x512.png", 512), ("icon_512x512@2x.png", 1024),
    ]
    for name, px in specs:
        render_png(px, os.path.join(iconset, name))

    subprocess.run(["iconutil", "-c", "icns", iconset, "-o", icns_path], check=True)
    shutil.rmtree(iconset)

def build():
    if not os.path.exists(SCRIPT_NAME):
        print(f"Error: Could not find {SCRIPT_NAME} in {os.getcwd()}")
        sys.exit(1)

    icns_file = "GlassPane.icns"
    print("1. Generating native ❖ macOS .icns icon...")
    create_icns(icns_file)

    print("2. Building GlassPane.app with PyInstaller...")
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--windowed",
        "--onedir",
        "--noconfirm",
        "--clean",
        "--name", APP_NAME,
        "--icon", icns_file,
        "--osx-bundle-identifier", BUNDLE_ID,
        SCRIPT_NAME
    ]
    subprocess.run(cmd, check=True)

    plist_path = os.path.join("dist", f"{APP_NAME}.app", "Contents", "Info.plist")
    subprocess.run(["/usr/libexec/PlistBuddy", "-c", f"Set :CFBundleShortVersionString {VERSION}", plist_path])
    subprocess.run(["/usr/libexec/PlistBuddy", "-c", f"Set :CFBundleVersion {VERSION}", plist_path])

    print(f"\nDone! Your standalone app is ready at: dist/{APP_NAME}.app")

if __name__ == "__main__":
    build()
