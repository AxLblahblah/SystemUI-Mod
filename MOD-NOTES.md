## SystemUI-Mod v1 — Android 17 style status bar for crDroid 15 (Redmi A1/A1+ "ice")

### What changed

**framework-res-mod.apk**
- `config_statusBarIcons` reordered to the Android 16 layout: `... hotspot → mobile → wifi ...` (mobile signal now sits left of Wi-Fi)
- Wi-Fi signal icons `ic_wifi_signal_0..4` replaced with Android 17 (`android-17.0.0_r2`) artwork

**SystemUI-mod.apk**
- 25 status bar icons replaced with Android 17 vectors (airplane, alarm, cast, VPN, DND, hotspot, roaming, ethernet, headset, data saver, etc.)
- Mobile signal bars: added the Android 17 `ic_mobile_0..5_4_bar` / `ic_mobile_0..5_5_bar` + `_error` icon set and `ic_mobile_level_list`
- `SignalDrawable` patched (3 surgical smali edits) to always use the resource-based icon pipeline: level-list init, `STATE_CUT` level offset (+20), legacy canvas cut-out disabled
- Resource IDs are stable; `ic_mobile_level_list` = `0x7f080528`

### Before flashing — SIGN FIRST
These APKs are **unsigned**. SystemUI and framework-res must be signed with your ROM's **platform key** or they will not load.

```bash
zipalign -f 4 SystemUI-mod.apk SystemUI-mod-aligned.apk
zipalign -f 4 framework-res-mod.apk framework-res-mod-aligned.apk
apksigner sign --key platform.pk8 --cert platform.x509.pem --out SystemUI-signed.apk SystemUI-mod-aligned.apk
apksigner sign --key platform.pk8 --cert platform.x509.pem --out framework-res-signed.apk framework-res-mod-aligned.apk
```

Use the same keys you sign your crDroid builds with.

### Flash (rooted, Magisk)
1. Back up the originals: `/system/framework/framework-res.apk` and your SystemUI path (`pm path com.android.systemui`)
2. Magisk module structure:
```
module/
  system/framework/framework-res.apk        <- framework-res-signed.apk
  system_ext/priv-app/SystemUI/SystemUI.apk <- SystemUI-signed.apk  (match YOUR path exactly)
```
3. Reboot. If SystemUI crashes or bootloops: power on → Magisk safe mode (hold volume-down during boot with Magisk) or remove the module via recovery/adb.

### Rollback
Delete the module (or restore the backed-up APKs) and reboot.
