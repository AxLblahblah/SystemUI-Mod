#!/usr/bin/env python3
"""Applies the A17 status bar mod patches to decompiled framework-res and SystemUI."""
import glob
import os
import sys

A17 = os.environ.get('A17', 'aosp17')

# ---------------------------------------------------------------- level-list
LEVEL_LIST = '''<?xml version="1.0" encoding="utf-8"?>
<level-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:minLevel="0" android:maxLevel="0" android:drawable="@drawable/ic_mobile_0_4_bar" />
    <item android:minLevel="1" android:maxLevel="1" android:drawable="@drawable/ic_mobile_1_4_bar" />
    <item android:minLevel="2" android:maxLevel="2" android:drawable="@drawable/ic_mobile_2_4_bar" />
    <item android:minLevel="3" android:maxLevel="3" android:drawable="@drawable/ic_mobile_3_4_bar" />
    <item android:minLevel="4" android:maxLevel="4" android:drawable="@drawable/ic_mobile_4_4_bar" />
    <item android:minLevel="10" android:maxLevel="10" android:drawable="@drawable/ic_mobile_0_5_bar" />
    <item android:minLevel="11" android:maxLevel="11" android:drawable="@drawable/ic_mobile_1_5_bar" />
    <item android:minLevel="12" android:maxLevel="12" android:drawable="@drawable/ic_mobile_2_5_bar" />
    <item android:minLevel="13" android:maxLevel="13" android:drawable="@drawable/ic_mobile_3_5_bar" />
    <item android:minLevel="14" android:maxLevel="14" android:drawable="@drawable/ic_mobile_4_5_bar" />
    <item android:minLevel="15" android:maxLevel="15" android:drawable="@drawable/ic_mobile_5_5_bar" />
    <item android:minLevel="20" android:maxLevel="20" android:drawable="@drawable/ic_mobile_0_4_bar_error" />
    <item android:minLevel="21" android:maxLevel="21" android:drawable="@drawable/ic_mobile_1_4_bar_error" />
    <item android:minLevel="22" android:maxLevel="22" android:drawable="@drawable/ic_mobile_2_4_bar_error" />
    <item android:minLevel="23" android:maxLevel="23" android:drawable="@drawable/ic_mobile_3_4_bar_error" />
    <item android:minLevel="24" android:maxLevel="24" android:drawable="@drawable/ic_mobile_4_4_bar_error" />
    <item android:minLevel="30" android:maxLevel="30" android:drawable="@drawable/ic_mobile_0_5_bar_error" />
    <item android:minLevel="31" android:maxLevel="31" android:drawable="@drawable/ic_mobile_1_5_bar_error" />
    <item android:minLevel="32" android:maxLevel="32" android:drawable="@drawable/ic_mobile_2_5_bar_error" />
    <item android:minLevel="33" android:maxLevel="33" android:drawable="@drawable/ic_mobile_3_5_bar_error" />
    <item android:minLevel="34" android:maxLevel="34" android:drawable="@drawable/ic_mobile_4_5_bar_error" />
    <item android:minLevel="35" android:maxLevel="35" android:drawable="@drawable/ic_mobile_5_5_bar_error" />
</level-list>
'''

# ------------------------------------------------- framework-res icon order swap
ARR_OLD = """        <item>@string/status_bar_oem_satellite</item>
        <item>@string/status_bar_wifi</item>
        <item>@string/status_bar_hotspot</item>
        <item>@string/status_bar_mobile</item>"""
ARR_NEW = """        <item>@string/status_bar_oem_satellite</item>
        <item>@string/status_bar_hotspot</item>
        <item>@string/status_bar_mobile</item>
        <item>@string/status_bar_wifi</item>"""

# --------------------------------------------------------- smali patch snippets
SMALI_1_OLD = """    .line 20
    .line 21
    add-int/2addr p1, v0

    .line 22
    invoke-super {p0, p1}, Landroid/graphics/drawable/DrawableWrapper;->onLevelChange(I)Z"""
SMALI_1_NEW = """    .line 20
    .line 21
    add-int/2addr p1, v0

    const/4 v1, 0x2

    invoke-virtual {p0, v1}, Lcom/android/settingslib/graph/SignalDrawable;->isInState(I)Z

    move-result v1

    if-eqz v1, :cond_cut

    const/16 v1, 0x14

    add-int/2addr p1, v1

    :cond_cut
    invoke-super {p0, p1}, Landroid/graphics/drawable/DrawableWrapper;->onLevelChange(I)Z"""
SMALI_2_OLD = """    .line 139
    .line 140
    .line 141
    move-result p0

    .line 142
    if-eqz p0, :cond_3"""
SMALI_2_NEW = """    .line 139
    .line 140
    .line 141
    const/4 p0, 0x0

    .line 142
    if-eqz p0, :cond_3"""


def main() -> int:
    # framework-res: A17 wifi icons
    for i in range(5):
        src = f'{A17}/core/res/res/drawable/ic_wifi_signal_{i}.xml'
        print('cp', src)
        os.system(f'cp "{src}" work/framework-res/res/drawable/')

    # SystemUI: 25 static icons
    static_icons = [
        'stat_sys_airplane_mode.xml', 'stat_sys_alarm_dim.xml', 'stat_sys_alarm.xml',
        'stat_sys_branded_vpn.xml', 'stat_sys_cast.xml', 'stat_sys_connected_display.xml',
        'stat_sys_data_bluetooth_connected.xml', 'stat_sys_data_saver.xml', 'stat_sys_dnd.xml',
        'stat_sys_ethernet_fully.xml', 'stat_sys_ethernet.xml', 'stat_sys_headset_mic.xml',
        'stat_sys_headset.xml', 'stat_sys_hotspot.xml', 'stat_sys_no_internet_branded_vpn.xml',
        'stat_sys_no_internet_vpn_ic.xml', 'stat_sys_ringer_silent.xml', 'stat_sys_ringer_vibrate.xml',
        'stat_sys_roaming.xml', 'stat_sys_rotate_landscape.xml', 'stat_sys_rotate_portrait.xml',
        'stat_sys_screen_record.xml', 'stat_sys_sensors_off.xml', 'stat_sys_tty_mode.xml',
        'stat_sys_vpn_ic.xml',
    ]
    for f in static_icons:
        src = f'{A17}/packages/SystemUI/res/drawable/{f}'
        assert os.path.exists(src), f'missing A17 source icon: {src}'
        os.system(f'cp "{src}" work/SystemUI/res/drawable/')

    # SystemUI: A17 mobile bar icons
    mobile_icons = sorted(glob.glob(f'{A17}/packages/SettingsLib/res/drawable/ic_mobile_*_bar*.xml'))
    assert len(mobile_icons) == 22, f'expected 22 ic_mobile bar icons, got {len(mobile_icons)}'
    for src in mobile_icons:
        os.system(f'cp "{src}" work/SystemUI/res/drawable/')

    # level-list
    with open('work/SystemUI/res/drawable/ic_mobile_level_list.xml', 'w') as f:
        f.write(LEVEL_LIST)

    # framework-res: Android 16 icon order
    p = 'work/framework-res/res/values/arrays.xml'
    t = open(p).read()
    assert ARR_OLD in t, 'framework arrays.xml pattern not found'
    open(p, 'w').write(t.replace(ARR_OLD, ARR_NEW, 1))

    # SignalDrawable smali patches
    p = 'work/SystemUI/smali/com/android/settingslib/graph/SignalDrawable.smali'
    t = open(p).read()
    assert SMALI_1_OLD in t, 'onLevelChange pattern not found'
    t = t.replace(SMALI_1_OLD, SMALI_1_NEW, 1)
    assert SMALI_2_OLD in t, 'draw() STATE_CUT pattern not found'
    t = t.replace(SMALI_2_OLD, SMALI_2_NEW, 1)
    open(p, 'w').write(t)

    print('patches applied OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
