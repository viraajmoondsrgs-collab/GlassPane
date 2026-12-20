import json, os, uuid, objc
from Cocoa import (
    NSApplication, NSApp, NSWindow, NSWindowController, NSVisualEffectView,
    NSVisualEffectMaterialHUDWindow, NSVisualEffectMaterialUnderWindowBackground,
    NSVisualEffectMaterialSidebar, NSVisualEffectMaterialPopover,
    NSVisualEffectMaterialMenu, NSVisualEffectBlendingModeBehindWindow,
    NSVisualEffectStateActive, NSWindowStyleMaskBorderless,
    NSWindowStyleMaskResizable, NSBackingStoreBuffered, NSMakeRect, NSColor,
    NSFloatingWindowLevel, NSNormalWindowLevel, NSStatusWindowLevel,
    NSScreenSaverWindowLevel, NSApplicationActivationPolicyRegular,
    NSApplicationActivationPolicyAccessory, NSMenu, NSMenuItem, NSBundle,
    NSObject, NSAlert, NSScreen, NSWindowCollectionBehaviorCanJoinAllSpaces,
    NSWindowCollectionBehaviorDefault, NSWindowCollectionBehaviorFullScreenAuxiliary,
    NSControlStateValueOn, NSControlStateValueOff, NSView, NSStatusBar,
    NSVariableStatusItemLength
)

APP_NAME, APP_VERSION = "GlassPane", "1.6"
CFG_PATH = os.path.expanduser("~/.glasspane.json")

TINTS = {
    "None": (0, 0, 0, 0.0), "Neon Cyan": (0.0, 0.9, 1.0, 0.14),
    "Neon Magenta": (1.0, 0.1, 0.65, 0.14), "Neon Green": (0.1, 1.0, 0.4, 0.14),
    "Deep Midnight": (0.05, 0.08, 0.2, 0.25), "Warm Amber": (1.0, 0.65, 0.1, 0.14),
}
MATERIALS = {
    "Dark HUD": NSVisualEffectMaterialHUDWindow, "Sidebar": NSVisualEffectMaterialSidebar,
    "Popover": NSVisualEffectMaterialPopover, "Menu": NSVisualEffectMaterialMenu,
    "Under-Window": NSVisualEffectMaterialUnderWindowBackground,
}
LEVELS = {
    "Normal": NSNormalWindowLevel,
    "Floating": NSFloatingWindowLevel,
    "Highest": NSStatusWindowLevel,
    "Fullscreen Overlay": NSScreenSaverWindowLevel,
}

def default_pane(offset=0):
    return {
        "id": str(uuid.uuid4())[:8], "x": 500 + offset, "y": 400 - offset,
        "w": 320, "h": 320, "opacity": 1.0, "material": "Dark HUD",
        "tint": "None", "priority": "Fullscreen Overlay", "radius": 18.0,
        "shadow": True, "locked": False, "spaces": True
    }

def load_all():
    if os.path.exists(CFG_PATH):
        try:
            with open(CFG_PATH, "r") as f:
                data = json.load(f)
                if isinstance(data, dict) and "panes" in data:
                    return [{**default_pane(), **p} for p in data["panes"]]
        except Exception: pass
    return [default_pane()]

class DraggableBlurView(NSVisualEffectView):
    def mouseDownCanMoveWindow(self): return True

class PaneInstance(NSObject):
    def initWithCfg_manager_(self, cfg, mgr):
        self = objc.super(PaneInstance, self).init()
        if not self: return None
        self.cfg, self.mgr, self.ghost = cfg, mgr, False
        self.win = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(cfg["x"], cfg["y"], cfg["w"], cfg["h"]),
            NSWindowStyleMaskBorderless | NSWindowStyleMaskResizable, NSBackingStoreBuffered, False
        )
        self.win.setOpaque_(False); self.win.setBackgroundColor_(NSColor.clearColor())
        self.win.setReleasedWhenClosed_(False); self.win.setDelegate_(self)

        self.blur = DraggableBlurView.alloc().initWithFrame_(self.win.contentView().bounds())
        self.blur.setAutoresizingMask_(18); self.blur.setBlendingMode_(NSVisualEffectBlendingModeBehindWindow)
        self.blur.setState_(NSVisualEffectStateActive); self.blur.setWantsLayer_(True)
        self.blur.layer().setMasksToBounds_(True)

        self.tint = NSView.alloc().initWithFrame_(self.blur.bounds())
        self.tint.setAutoresizingMask_(18); self.tint.setWantsLayer_(True)
        self.blur.addSubview_(self.tint); self.win.setContentView_(self.blur)

        self.wc = NSWindowController.alloc().initWithWindow_(self.win)
        self.apply(); self.wc.showWindow_(None)
        return self

    def windowDidBecomeKey_(self, n): self.mgr.setActive_(self)
    def windowDidMove_(self, n): self.mgr.saveAll()
    def windowDidResize_(self, n): self.mgr.saveAll()

    @objc.python_method
    def apply(self):
        c = self.cfg
        self.win.setAlphaValue_(c["opacity"])
        self.blur.setMaterial_(MATERIALS.get(c["material"], NSVisualEffectMaterialHUDWindow))
        r, g, b, a = TINTS.get(c["tint"], (0, 0, 0, 0.0))
        self.tint.layer().setBackgroundColor_(NSColor.colorWithCalibratedRed_green_blue_alpha_(r, g, b, a).CGColor())
        self.win.setLevel_(LEVELS.get(c["priority"], NSScreenSaverWindowLevel))
        self.blur.layer().setCornerRadius_(c["radius"])
        self.win.setHasShadow_(c["shadow"])
        self.win.setMovableByWindowBackground_(not c["locked"])
        base = NSWindowCollectionBehaviorCanJoinAllSpaces if c["spaces"] else NSWindowCollectionBehaviorDefault
        self.win.setCollectionBehavior_(base | NSWindowCollectionBehaviorFullScreenAuxiliary)
        self.win.setIgnoresMouseEvents_(self.ghost)
class AppController(NSObject):
    def init(self):
        self = objc.super(AppController, self).init()
        if not self: return None
        self.panes, self.active, self.menus, self.status_item = [], None, [], None
        return self

    @objc.python_method
    def saveAll(self):
        out = []
        for p in self.panes:
            f = p.win.frame()
            p.cfg.update({"x": f.origin.x, "y": f.origin.y, "w": f.size.width, "h": f.size.height})
            out.append(p.cfg)
        try:
            with open(CFG_PATH, "w") as fp: json.dump({"panes": out}, fp)
        except Exception: pass

    @objc.python_method
    def updateAppPolicy(self):
        NSApp.setActivationPolicy_(NSApplicationActivationPolicyRegular if self.panes else NSApplicationActivationPolicyAccessory)

    def setActive_(self, pane):
        self.active = pane; self.updateAppPolicy(); self.syncMenus()

    def spawnPane_(self, cfg):
        p = PaneInstance.alloc().initWithCfg_manager_(cfg, self)
        self.panes.append(p); self.active = p
        self.updateAppPolicy(); NSApp.activateIgnoringOtherApps_(True)
        p.win.makeKeyAndOrderFront_(None); self.syncMenus(); self.saveAll()

    def newPane_(self, s): self.spawnPane_(default_pane(offset=(len(self.panes) % 6) * 35))

    def dupPane_(self, s):
        if not self.active: return
        c = dict(self.active.cfg); c["id"] = str(uuid.uuid4())[:8]; c["x"] += 35; c["y"] -= 35
        self.spawnPane_(c)

    def closePane_(self, s):
        if not self.active: return
        p = self.active; self.panes.remove(p); p.win.close()
        if self.panes:
            self.active = self.panes[-1]; self.active.win.makeKeyAndOrderFront_(None)
        else:
            self.active = None; self.updateAppPolicy()
        self.syncMenus(); self.saveAll()

    def closeAllPanes_(self, s):
        for p in list(self.panes): p.win.close()
        self.panes.clear(); self.active = None
        self.updateAppPolicy(); self.syncMenus(); self.saveAll()

    def focusAllPanes_(self, s):
        if not self.panes: return
        self.updateAppPolicy(); NSApp.activateIgnoringOtherApps_(True)
        for p in self.panes: p.win.orderFront_(None)
        target = self.active or self.panes[-1]; target.win.makeKeyAndOrderFront_(None)
        self.setActive_(target)

    @objc.python_method
    def syncMenus(self):
        has = self.active is not None
        c = self.active.cfg if has else default_pane()
        g = self.active.ghost if has else False
        for m in self.menus:
            for item in m.itemArray():
                t, obj = item.tag(), item.representedObject()
                if t in (1,2,3,4,5,6,7,8,9,10,12): item.setEnabled_(has)
                if t == 1: item.setState_(NSControlStateValueOn if (has and obj == c["opacity"]) else NSControlStateValueOff)
                elif t == 2: item.setState_(NSControlStateValueOn if (has and obj == c["material"]) else NSControlStateValueOff)
                elif t == 3: item.setState_(NSControlStateValueOn if (has and obj == c["tint"]) else NSControlStateValueOff)
                elif t == 4: item.setState_(NSControlStateValueOn if (has and obj == c["priority"]) else NSControlStateValueOff)
                elif t == 5: item.setState_(NSControlStateValueOn if (has and obj == c["radius"]) else NSControlStateValueOff)
                elif t == 6: item.setState_(NSControlStateValueOn if (has and c["shadow"]) else NSControlStateValueOff)
                elif t == 7: item.setState_(NSControlStateValueOn if (has and c["locked"]) else NSControlStateValueOff)
                elif t == 8: item.setState_(NSControlStateValueOn if (has and c["spaces"]) else NSControlStateValueOff)
                elif t == 9: item.setState_(NSControlStateValueOn if (has and g) else NSControlStateValueOff)
                elif t == 11: item.setTitle_(f"Open Panes: {len(self.panes)}")
                elif t == 13: item.setEnabled_(len(self.panes) > 0)

    @objc.python_method
    def upd(self, key, val):
        if not self.active: return
        self.active.cfg[key] = val; self.active.apply(); self.syncMenus(); self.saveAll()

    def showAbout_(self, s):
        NSApp.activateIgnoringOtherApps_(True)
        a = NSAlert.alloc().init()
        a.setMessageText_(f"{APP_NAME} — Status Bar Glass Overlay")
        a.setInformativeText_(f"Version {APP_VERSION}\nOpen Panes: {len(self.panes)}")
        a.runModal()

    def resetPane_(self, s):
        if not self.active: return
        oid = self.active.cfg["id"]
        self.active.cfg = {**default_pane(), "id": oid}; self.active.ghost = False
        self.active.win.setFrame_display_animate_(NSMakeRect(500, 400, 320, 320), True, True)
        self.active.apply(); self.syncMenus(); self.saveAll()

    def setOpacity_(self, s): self.upd("opacity", s.representedObject())
    def setMaterial_(self, s): self.upd("material", s.representedObject())
    def setTint_(self, s): self.upd("tint", s.representedObject())
    def setPriority_(self, s): self.upd("priority", s.representedObject())
    def setRadius_(self, s): self.upd("radius", s.representedObject())
    def toggleShadow_(self, s): self.upd("shadow", not self.active.cfg["shadow"])
    def toggleLock_(self, s): self.upd("locked", not self.active.cfg["locked"])
    def toggleSpaces_(self, s): self.upd("spaces", not self.active.cfg["spaces"])
    def toggleGhost_(self, s):
        if not self.active: return
        self.active.ghost = not self.active.ghost; self.active.apply(); self.syncMenus()

    def disableAllGhosts_(self, s):
        for p in self.panes: p.ghost = False; p.apply()
        self.syncMenus()

    def setSize_(self, s):
        if not self.active: return
        w, h = s.representedObject(); f = self.active.win.frame()
        self.active.win.setFrame_display_animate_(NSMakeRect(f.origin.x, f.origin.y, w, h), True, True)
        self.saveAll()

    def centerWin_(self, s):
        if self.active: self.active.win.center(); self.saveAll()

    def fillScreen_(self, s):
        if self.active:
            self.active.win.setFrame_display_animate_(NSScreen.mainScreen().visibleFrame(), True, True)
            self.saveAll()
def add_item(menu, title, action, target, key="", tag=0, obj=None):
    item = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title, action, key)
    item.setTarget_(target); item.setTag_(tag)
    if obj is not None: item.setRepresentedObject_(obj)
    menu.addItem_(item)

def populate_menus(root_menu, ctrl, is_tray=False):
    def sub(title):
        mi = NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(title, None, "") if is_tray else NSMenuItem.alloc().init()
        root_menu.addItem_(mi)
        m = NSMenu.alloc().initWithTitle_(title)
        m.setAutoenablesItems_(False)
        mi.setSubmenu_(m); ctrl.menus.append(m)
        return m

    if not is_tray:
        m_app = sub("")
        add_item(m_app, f"About {APP_NAME}", "showAbout:", ctrl)
        m_app.addItem_(NSMenuItem.separatorItem())
        add_item(m_app, "Reset Active Pane", "resetPane:", ctrl, "r", 12)
        m_app.addItem_(NSMenuItem.separatorItem())
        add_item(m_app, f"Quit {APP_NAME} Completely", "terminate:", "q")

    m_panes = sub("Panes")
    add_item(m_panes, "Open Panes: 0", None, ctrl, tag=11)
    m_panes.addItem_(NSMenuItem.separatorItem())
    add_item(m_panes, "New Glass Pane", "newPane:", ctrl, "n")
    add_item(m_panes, "Duplicate Active Pane", "dupPane:", ctrl, "d", 10)
    add_item(m_panes, "Bring All Panes to Front", "focusAllPanes:", ctrl, "", 13)
    m_panes.addItem_(NSMenuItem.separatorItem())
    add_item(m_panes, "Close Active Pane", "closePane:", ctrl, "w", 10)
    add_item(m_panes, "Close All Panes (Stay in Bar)", "closeAllPanes:", ctrl, "", 13)
    add_item(m_panes, "Exit Click-Through on All", "disableAllGhosts:", ctrl, "", 13)

    m_blur = sub("Blur & Tint")
    for t, k, v in [("100% Opacity","1",1.0), ("85% Opacity","2",0.85), ("65% Opacity","3",0.65), ("40% Opacity","4",0.40), ("20% Opacity","5",0.20)]:
        add_item(m_blur, t, "setOpacity:", ctrl, k, 1, v)
    m_blur.addItem_(NSMenuItem.separatorItem())
    for name in MATERIALS: add_item(m_blur, f"Style: {name}", "setMaterial:", ctrl, "", 2, name)
    m_blur.addItem_(NSMenuItem.separatorItem())
    for name in TINTS: add_item(m_blur, f"Tint: {name}", "setTint:", ctrl, "", 3, name)

    m_prio = sub("Priority")
    for name in LEVELS: add_item(m_prio, name, "setPriority:", ctrl, "", 4, name)

    m_shape = sub("Shape")
    for t, rad in [("Sharp (0 px)",0.0), ("Subtle (8 px)",8.0), ("Monterey HUD (18 px)",18.0), ("Pill (40 px)",40.0)]:
        add_item(m_shape, t, "setRadius:", ctrl, "", 5, rad)
    m_shape.addItem_(NSMenuItem.separatorItem())
    add_item(m_shape, "Drop Shadow", "toggleShadow:", ctrl, "", 6)

    m_win = sub("Window")
    for t, dim in [("Small (200x200)",(200,200)), ("Medium (320x320)",(320,320)), ("Banner (600x160)",(600,160)), ("Sidebar (260x650)",(260,650))]:
        add_item(m_win, t, "setSize:", ctrl, tag=12, obj=dim)
    m_win.addItem_(NSMenuItem.separatorItem())
    add_item(m_win, "Center on Screen", "centerWin:", ctrl, "c", 12)
    add_item(m_win, "Fill Desktop Area", "fillScreen:", ctrl, "f", 12)

    m_beh = sub("Behavior")
    add_item(m_beh, "Lock Position", "toggleLock:", ctrl, "l", 7)
    add_item(m_beh, "Pin to All Desktops", "toggleSpaces:", ctrl, "", 8)
    add_item(m_beh, "Click-Through Mode", "toggleGhost:", ctrl, "t", 9)

    if is_tray:
        root_menu.addItem_(NSMenuItem.separatorItem())
        add_item(root_menu, "New Glass Pane", "newPane:", ctrl)
        add_item(root_menu, "Close All Panes (Stay in Bar)", "closeAllPanes:", ctrl, "", 13)
        root_menu.addItem_(NSMenuItem.separatorItem())
        add_item(root_menu, f"About {APP_NAME}", "showAbout:", ctrl)
        root_menu.addItem_(NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(f"Quit {APP_NAME} Completely", "terminate:", "q"))

def main():
    bundle = NSBundle.mainBundle()
    if bundle:
        info = bundle.localizedInfoDictionary() or bundle.infoDictionary()
        if info: info["CFBundleName"], info["CFBundleShortVersionString"] = APP_NAME, APP_VERSION

    app = NSApplication.sharedApplication()
    ctrl = AppController.alloc().init()

    main_bar = NSMenu.alloc().init()
    populate_menus(main_bar, ctrl, is_tray=False)
    NSApp.setMainMenu_(main_bar)

    status_item = NSStatusBar.systemStatusBar().statusItemWithLength_(NSVariableStatusItemLength)
    ctrl.status_item = status_item
    status_item.button().setTitle_("❖")
    tray_menu = NSMenu.alloc().init()
    tray_menu.setAutoenablesItems_(False)
    ctrl.menus.append(tray_menu)
    populate_menus(tray_menu, ctrl, is_tray=True)
    status_item.setMenu_(tray_menu)

    saved = load_all()
    if saved:
        for cfg in saved: ctrl.spawnPane_(cfg)
    else:
        ctrl.updateAppPolicy(); ctrl.syncMenus()

    app.run()

if __name__ == "__main__":
    main()
