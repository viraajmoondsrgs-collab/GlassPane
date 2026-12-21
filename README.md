# ❖ GlassPane

**A native, GPU-accelerated frosted-glass overlay utility for macOS.**

**GlassPane** brings Apple’s real-time `NSVisualEffectView` Gaussian blur to floating, resizable, customizable glass panes that stay on your screen—even on top of native fullscreen videos and apps. Unlike tools that take slow screenshots behind a window, GlassPane hooks directly into macOS’s WindowServer compositor (`CABackdropLayer`) for smooth, 60fps real-time diffusion blur with near-zero CPU overhead.

---

## 🧭 Complete Menu & Sub-Menu Reference

Every option below is available both in the **top-left macOS Menu Bar** (when a pane is focused) and inside the **top-right Status Bar Tray Icon (`❖`)** at all times.

### 1. `GlassPane` (App Menu)
* **About GlassPane** — Displays version information (`v1.6`) and the live count of currently open panes.
* **Reset Active Pane (`Cmd + R`)** — Resets the selected pane back to default settings (`320 × 320`, `100%` opacity, *Dark HUD* style, *None* tint, *Fullscreen Overlay* priority, `18 px` corners, drop shadow enabled, unlocked, and exits Click-Through mode).
* **Quit GlassPane Completely (`Cmd + Q`)** — Saves all pane states and exits the application (removing the `❖` status bar icon).

### 2. `Panes`
* **Open Panes: X** — Live status indicator showing the total number of active panes.
* **New Glass Pane (`Cmd + N`)** — Spawns a new independent glass pane slightly offset from existing panes.
* **Duplicate Active Pane (`Cmd + D`)** — Clones the currently focused pane along with its exact size, blur style, color tint, opacity, corner radius, and behavior settings.
* **Bring All Panes to Front** — Unhides and brings every open glass pane to the front of your screen.
* **Close Active Pane (`Cmd + W`)** — Closes only the currently focused pane. If it was the last open pane, GlassPane hides its Dock icon and stays quietly running in the `❖` status bar.
* **Close All Panes (Stay in Bar)** — Closes every open pane at once while keeping GlassPane active in your top-right `❖` status bar.
* **Exit Click-Through on All** — Immediately restores mouse interaction across all panes that have Click-Through (Ghost) Mode enabled.

### 3. `Blur & Tint`
* **Opacity Levels (with live checkmarks):**
  * **100% Opacity (`Cmd + 1`)** — Full, solid frosted blur.
  * **85% Opacity (`Cmd + 2`)** — Slightly translucent blur.
  * **65% Opacity (`Cmd + 3`)** — Medium translucent blur.
  * **40% Opacity (`Cmd + 4`)** — Light translucent frost.
  * **20% Opacity (`Cmd + 5`)** — Subtle, barely-there veil.
* **Native macOS Blur Materials (with live checkmarks):**
  * **Style: Dark HUD** — Matches the native macOS Volume & Brightness overlay.
  * **Style: Sidebar** — Adaptive frosted glass matching Finder sidebars.
  * **Style: Popover** — Crisp translucent frost used in macOS popovers.
  * **Style: Menu** — High-contrast frosted glass matching native macOS dropdown menus.
  * **Style: Under-Window** — Subtle, deep desktop wallpaper diffusion.
* **Color Tint Overlays (with live checkmarks):**
  * **Tint: None** — Pure uncolored macOS frost.
  * **Tint: Neon Cyan** — Translucent electric cyan glow (`RGBA: 0.0, 0.9, 1.0, 0.14`).
  * **Tint: Neon Magenta** — Translucent vibrant pink/magenta glow (`RGBA: 1.0, 0.1, 0.65, 0.14`).
  * **Tint: Neon Green** — Translucent neon emerald glow (`RGBA: 0.1, 1.0, 0.4, 0.14`).
  * **Tint: Deep Midnight** — Dark navy dimming filter (`RGBA: 0.05, 0.08, 0.2, 0.25`).
  * **Tint: Warm Amber** — Warm golden-amber tint (`RGBA: 1.0, 0.65, 0.1, 0.14`).

### 4. `Priority` (Window Layer Level)
* **Normal** — Standard application window layer; goes behind other apps when unfocused.
* **Floating** — Floats permanently above all standard desktop windows.
* **Highest** — Floats above system UI elements, menus, and the Dock.
* **Fullscreen Overlay** *(Default)* — Uses `NSScreenSaverWindowLevel` + `FullScreenAuxiliary` so panes float directly over native macOS fullscreen apps and fullscreen YouTube videos.

### 5. `Shape`
* **Sharp (0 px)** — Hard 90-degree square corners.
* **Subtle (8 px)** — Lightly rounded corners.
* **Monterey HUD (18 px)** *(Default)* — Native macOS Monterey HUD corner curvature.
* **Pill (40 px)** — Ultra-rounded pill/capsule corners.
* **Drop Shadow** — Toggles macOS's native window drop shadow on or off.

### 6. `Window`
* **Small (200x200)** — Resizes active pane to a compact `200 × 200 px` square.
* **Medium (320x320)** — Resizes active pane to a standard `320 × 320 px` square.
* **Banner (600x160)** — Resizes active pane to a wide `600 × 160 px` horizontal bar (ideal for blocking video subtitles or lower-thirds).
* **Sidebar (260x650)** — Resizes active pane to a tall `260 × 650 px` vertical column (ideal for masking live chat or webpage sidebars).
* **Center on Screen (`Cmd + C`)** — Centers the active pane on your primary display.
* **Fill Desktop Area (`Cmd + F`)** — Expands the active pane to cover your entire visible desktop area.
* *(Note: All panes are also freely resizable by dragging any edge or corner with your mouse.)*

### 7. `Behavior`
* **Lock Position (`Cmd + L`)** — Disables background dragging so the pane stays frozen in its exact spot.
* **Pin to All Desktops** *(Enabled by default)* — Uses `NSWindowCollectionBehaviorCanJoinAllSpaces` so the pane follows you across every macOS Space/desktop.
* **Click-Through Mode (`Cmd + T`)** — Enables `ignoresMouseEvents`, allowing clicks and scrolling to pass straight through the blurred glass to the apps underneath. *(Use the `❖` status bar menu to turn Click-Through back off.)*

---

## 💾 Automatic State Persistence

GlassPane automatically saves every change (window coordinates, dimensions, blur style, color tint, opacity, corner radius, shadow state, lock state, and Spaces behavior) to **`~/.glasspane.json`**. When you reopen GlassPane, all of your panes restore in their exact positions and styles. *(Click-Through Mode automatically resets to `Off` on launch so you never get locked out of dragging your panes.)*

---

## 📦 Installation

1. Visit the [**Releases**](../../releases) page and download **`GlassPane-xxx(xxx).dmg`**.
2. Open the `.dmg` installer and drag **`GlassPane.app`** into your **Applications** folder.
3. Launch **GlassPane** from Applications or Spotlight (`Cmd + Space`).
   > **First-Launch Note:** Because this open-source release is not signed with a paid Apple Developer certificate, if macOS displays a security warning on first launch, **Right-click (or Control-click) `GlassPane.app` → Open → Open**.

*(Tip: To start GlassPane automatically on login, add `GlassPane.app` under **System Preferences / System Settings → Users & Groups → Login Items**.)*

---

## 🛠️ Project Structure & Building from Source

* **`blur_window.py`** — Main application source code (AppKit / PyObjC UI, multi-pane manager, status bar controller, and JSON persistence).
* **`build_app.py`** — Renders the native multi-resolution `.icns` icon (`❖`) using CoreGraphics/AppKit and builds `GlassPane.app` via PyInstaller (`Bundle ID: com.trio.windowmanager.glasspane`).
* **`make_dmg.py`** — Generates the stylized `GlassPane-1.6.dmg` release installer with custom Finder window bounds and icon coordinates.
* **`glasspane_bg.png`** — Custom frosted-glass installer background image.

### Build Commands
```bash
# 1. Install dependencies (macOS 12 Monterey or newer, Python 3.9+)
pip install pyobjc-framework-Cocoa pyinstaller

# 2. Run directly from Python
python3 blur_window.py

# 3. Compile standalone GlassPane.app -> dist/GlassPane.app
python3 build_app.py

# 4. Package compressed release installer -> GlassPane-1.6.dmg
python3 make_dmg.py
```

---

## 📄 License

This project is open-source. See the [`LICENSE`](LICENSE) file in this repository for full details.
