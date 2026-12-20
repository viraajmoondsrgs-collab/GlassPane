import os, shutil, subprocess, time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

APP_NAME = "GlassPane"
VERSION = "1.6"
VOL_NAME = f"{APP_NAME} {VERSION}"
BG_SOURCE = os.path.join(BASE_DIR, "glasspane_bg.png")
DMG_FINAL = os.path.join(BASE_DIR, f"{APP_NAME}-{VERSION}.dmg")
DMG_TEMP = os.path.join(BASE_DIR, "temp_rw.dmg")
STAGING = os.path.join(BASE_DIR, "dmg_staging")

APP_SRC = os.path.join(BASE_DIR, "dist", f"{APP_NAME}.app")
if not os.path.exists(APP_SRC):
    APP_SRC = f"/Applications/{APP_NAME}.app"

def build_dmg():
    if not os.path.exists(APP_SRC):
        raise FileNotFoundError(f"Could not find {APP_NAME}.app in dist/ or /Applications/")
    if not os.path.exists(BG_SOURCE):
        raise FileNotFoundError(f"Could not find {BG_SOURCE}")

    subprocess.run(["hdiutil", "detach", f"/Volumes/{VOL_NAME}"], stderr=subprocess.DEVNULL)

    for p in (STAGING, DMG_TEMP, DMG_FINAL):
        if os.path.isdir(p): shutil.rmtree(p)
        elif os.path.exists(p): os.remove(p)

    os.makedirs(os.path.join(STAGING, ".background"))
    bg_dest = os.path.join(STAGING, ".background", "bg.png")
    subprocess.run(["sips", "-z", "400", "660", BG_SOURCE, "--out", bg_dest], check=True)

    print("1. Copying GlassPane.app & creating Applications symlink...")
    shutil.copytree(APP_SRC, os.path.join(STAGING, f"{APP_NAME}.app"), symlinks=True)
    os.symlink("/Applications", os.path.join(STAGING, "Applications"))

    print("2. Creating writable disk image...")
    subprocess.run([
        "hdiutil", "create", "-srcfolder", STAGING, "-volname", VOL_NAME,
        "-fs", "HFS+", "-fsargs", "-c c=64,a=16,e=16", "-format", "UDRW", DMG_TEMP
    ], check=True)

    print("3. Applying Finder window layout & icon coordinates...")
    subprocess.run(["hdiutil", "attach", "-readwrite", "-noverify", "-noautoopen", DMG_TEMP], check=True)
    time.sleep(2)

    applescript = f'''
    tell application "Finder"
        tell disk "{VOL_NAME}"
            open
            set current view of container window to icon view
            set toolbar visible of container window to false
            set statusbar visible of container window to false
            set pathbar visible of container window to false
            set the bounds of container window to {{200, 150, 860, 578}}
            set viewOptions to the icon view options of container window
            set arrangement of viewOptions to not arranged
            set icon size of viewOptions to 104
            set text size of viewOptions to 12
            set background picture of viewOptions to file ".background:bg.png"
            set position of item "{APP_NAME}.app" of container window to {{192, 182}}
            set position of item "Applications" of container window to {{468, 182}}
            close
            open
            update without registering applications
            delay 2
            close
        end tell
    end tell
    '''
    subprocess.run(["osascript", "-e", applescript], check=True)
    time.sleep(2)

    subprocess.run(["hdiutil", "detach", f"/Volumes/{VOL_NAME}"], check=True)

    print("4. Compressing final release DMG...")
    subprocess.run([
        "hdiutil", "convert", DMG_TEMP, "-format", "UDZO",
        "-imagekey", "zlib-level=9", "-o", DMG_FINAL
    ], check=True)

    shutil.rmtree(STAGING)
    os.remove(DMG_TEMP)
    print(f"\nDone! Release installer ready at: {DMG_FINAL}")

if __name__ == "__main__":
    build_dmg()
