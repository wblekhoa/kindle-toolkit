#!/usr/bin/env python3
# MIT, see LICENSE in the kindle-toolkit repository. The Simple UI code fragments quoted below stay under GPL-3.0-or-later:
# https://github.com/doctorhetfield-cmd/simpleui.koplugin
"""Stage selected Paperwhite 3 fixes outside the device. Never install them automatically."""

import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen
import zipfile


PATCHES = {
    16567: "c72ebac114a9e616668dd683ebf4e4754c2525bf0dd1e86d63ff0f8b6effff30",
    15868: "a3c44652e8cbe7408ed7690bf47d2500c7b7805238ebc71e58aea0c7b3e24c24",
    15878: "0ce99ccb36e3ac5f47b111d14598b6d785d142af2b5d40817939b084820cc415",
    16550: "638dc7945fe620e69b93efdfb1cf2fcf40a4f91cdc459b4f7ee05322f682c7bc",
}
RELEASE = ("https://github.com/doctorhetfield-cmd/simpleui.koplugin/releases/"
           "download/3.2.0/simpleui.koplugin.zip")
SUI = "plugins/simpleui.koplugin/"
WIFI = SUI + "infra/sui_wifi.lua"
AUTO = "plugins/autosuspend.koplugin/main.lua"
SSH = "plugins/SSH.koplugin/main.lua"
FIXES = {
    AUTO: ("aa9507c532598e3463a5b07f17d0fdd43b9dd2775cd479e830610c9e8058f050",
           "6780f01e5ec96c9cf9ff4d98a8e06a32b56869915c0ea793d55db91b92efdad9", (16567,)),
    SSH: ("e3c376065620e83342828319d5178a04da5be6b03a7c91cbff171f8dd94bd8d8",
          "e7d12207e84c11548f19378e312c49c589221e4b7282defba626d5d081417b28", (15868, 15878, 16550)),
}


def digest(data):
    return sha256(data).hexdigest()


def fetch(url, expected):
    with urlopen(url, timeout=30) as response:
        data = response.read(5_000_000)
    if digest(data) != expected:
        raise ValueError("Unexpected download checksum for " + url)
    return data


def backport(name, original):
    before, after, numbers = FIXES[name]
    if digest(original) == after:
        return original
    if digest(original) != before:
        raise ValueError("Unrecognized source, review manually: " + name)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / name
        path.parent.mkdir(parents=True)
        path.write_bytes(original)
        for number in numbers:
            diff = fetch(f"https://github.com/koreader/koreader/pull/{number}.diff", PATCHES[number])
            subprocess.run(["patch", "-p1", "-F", "0"], cwd=tmp, input=diff, check=True)
        data = path.read_bytes()
        if digest(data) != after:
            raise ValueError("Unexpected patch result: " + name)
        return data


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Missing or ambiguous anchor: " + old.splitlines()[0])
    return text.replace(old, new)


def block(text, start, stop, new):
    if text.count(start) != 1 or text.count(stop) != 1 or text.index(start) >= text.index(stop):
        raise ValueError("Unexpected Simple UI layout near " + start)
    return text[:text.index(start)] + new + text[text.index(stop):]


def wifi_module():
    release = fetch(RELEASE, "65c564bcd1b0c9014ff32da12dc890b0099c4bc73ee487452a43ce96cd5fc065")
    with zipfile.ZipFile(io.BytesIO(release)) as archive:
        s = archive.read("simpleui.koplugin/infra/sui_wifi.lua").decode()
    s = replace(s, 'local M = {}', '''local M = {}
local time = require("ui/time")
local toggle_after = 0''')
    s = replace(s, '    if not ok_state then wifi_on = false end', '''    if not ok_state then
        UI.Notify.toast(_("Network manager unavailable."), 2)
        return
    end
    -- Kindle finishes switching the radio asynchronously. Ignore duplicate taps.
    if time.now() < toggle_after then return end
    toggle_after = time.now() + time.s(2.25)''')
    s = replace(s, '''        pcall(function() NetworkMgr:disableWifi(nil, true) end)
        UI.Notify.toast(_("Wi-Fi off"), 1)''', '''        local ok_off, result = pcall(function() return NetworkMgr:disableWifi(nil, true) end)
        if ok_off and result ~= false then
            UI.Notify.toast(_("Wi-Fi off"), 1)
        else
            _hint = nil
            logger.warn("simpleui: Wi-Fi turn-off failed")
            UI.Notify.toast(_("Network manager unavailable."), 2)
        end''')
    s = replace(s, '    -- An event during the call has already refreshed the indicators.', '''    toggle_after = time.now() + time.s(2.25)
    -- An event during the call has already refreshed the indicators.''')
    if digest(s.encode()) != "ea5732310d61b35506ff2eeb4502ed2ee8dbc55be688f3045cc912f72740766c":
        raise ValueError("Unexpected Wi-Fi module")
    return s.encode()


def wifi_files(ko, originals):
    root = ko / SUI
    if 'version     = "3.1.0"' not in (root / "_meta.lua").read_text(encoding="utf-8"):
        raise ValueError("Expected Simple UI 3.1.0")
    if (ko / WIFI).exists():
        raise ValueError("Wi-Fi module already present, skip --wifi or review manually")
    main = originals[SUI + "main.lua"]
    allowed = {"784011bc0282a7f1730bd7e85f7c3e84ffb38ec0e2db9024e26c52f03b598963",
               "99f08e215f2363962640fe69ceaa2a706b1e4f13378d1f58d813e6adc4f7bd5f"}
    config = originals[SUI + "infra/sui_config.lua"]
    actions = originals[SUI + "features/sui_quickactions.lua"]
    if (digest(main) not in allowed
            or digest(config) != "a48c17a5c809232f05d70ed5931f51d204ede50de7ac8948ddf699081f881f3f"
            or digest(actions) != "f7a7c3179bfc0cef60468899383709d6f58a5363919765bcb1869d5db9f8910e"):
        raise ValueError("Unrecognized Simple UI edits, review manually")
    actions = block(actions.decode(), "-- doWifiToggle: toggle Wi-Fi", "-- showFrontlightDialog: open", '''-- Delegate radio handling and state to the same module as the navbar.
local function _doWifiToggle(plugin)
    require("infra/sui_wifi").toggle(plugin)
end

local function _refreshWifiIcon(plugin)
    require("infra/sui_wifi").onNetworkEvent(plugin)
end

''')
    main = block(main.decode(), "function SimpleUIPlugin:onNetworkConnected()",
                 "function SimpleUIPlugin:onSuspend()", '''function SimpleUIPlugin:onNetworkConnected()
    require("infra/sui_wifi").onNetworkEvent(self)
end

function SimpleUIPlugin:onNetworkDisconnected()
    require("infra/sui_wifi").onNetworkEvent(self)
end

''')
    config = block(config.decode(), "function M.wifiOn()", "function M.getActionById(id)", '''function M.wifiOn()
    return require("infra/sui_wifi").isOn()
end

''')
    config = replace(config, "M.wifi_optimistic    = nil\nM.wifi_broadcast_self = nil\n", "")
    config = replace(config, "_tabs_cache, _navbar_mode_cache, M.wifi_optimistic = nil, nil, nil",
                     "_tabs_cache, _navbar_mode_cache = nil, nil")
    return {WIFI: wifi_module(), SUI + "main.lua": main.encode(),
            SUI + "features/sui_quickactions.lua": actions.encode(),
            SUI + "infra/sui_config.lua": config.encode()}


def quickmenus(text):
    menus = {
        "Library Menu": [("show_network_info", "Wi-Fi Info"), ("battery_statistics", "Battery Stats")],
        "Reading Menu": [("flush_settings", "Save Reading Progress"), ("full_refresh", "Refresh Screen")],
    }
    for label, actions in menus.items():
        marker = f'["name"] = "{label}"'
        if text.count(marker) != 1:
            raise ValueError("Expected one existing custom menu: " + label)
        index = text.index(marker)
        start = text.rindex('            ["settings"] = {', 0, index)
        corner_start = text.rindex("\n        [", 0, start)
        if any(f'["{key}"]' in text[corner_start:start] for key, _ in actions):
            raise ValueError("Action already bound in " + label)
        end = text.index("\n        },", index)
        menu = text[start:end]
        if '["show_as_quickmenu"] = true' not in menu or any(f'"{k}"' in menu for k, _ in actions):
            raise ValueError("Menu disabled or actions already present: " + label)
        pos = menu.index("                },", menu.index('["order"]'))
        names = menu.index("                },", menu.index('["quickmenu_action_names"]'))
        if pos >= names:
            raise ValueError("Unexpected menu order")
        additions = "".join(f'            ["{k}"] = true,\n' for k, _ in actions)
        order = "                    " + ", ".join(f'"{k}"' for k, _ in actions) + ",\n"
        titles = "".join(f'                    ["{k}"] = "{v}",\n' for k, v in actions)
        text = text[:start] + additions + menu[:pos] + order + menu[pos:names] + titles + menu[names:] + text[end:]
    return text.encode()


def prepare(ko, output, *, autosuspend=False, ssh=False, wifi=False, menus=False):
    ko = ko.resolve()
    output = output.resolve()
    if any((parent / ".git").exists() for parent in output.parents):
        raise ValueError("Keep the private repair bundle outside version control")
    if output == ko.parent or ko.parent in output.parents or output.exists():
        raise ValueError("Choose a new private output directory outside the Kindle volume")
    if not any((autosuspend, ssh, wifi, menus)):
        raise ValueError("Select --autosuspend, --ssh, --wifi or --menus")
    if ((ko / "git-rev").read_text().strip() != "v2026.07.1"
            or (ko / "version.log").read_text().rsplit(",", 1)[-1].strip() != "KindlePaperWhite3"
            or (ko.parent / "system/version.txt").read_text().strip() != "Kindle 5.16.2.1.1 (409747 002)"):
        raise ValueError("Unsupported KOReader version, model or firmware")
    names = []
    if autosuspend:
        names.append(AUTO)
    if ssh:
        names.append(SSH)
    if wifi:
        names.extend([SUI + "main.lua", SUI + "infra/sui_config.lua", SUI + "features/sui_quickactions.lua"])
    if menus:
        names.append("settings/gestures.lua")
    originals = {name: (ko / name).read_bytes() for name in names}
    changes = {}
    for name, enabled in ((AUTO, autosuspend), (SSH, ssh)):
        if enabled:
            changes[name] = backport(name, originals[name])
    if wifi:
        changes.update(wifi_files(ko, originals))
    if menus:
        changes["settings/gestures.lua"] = quickmenus(originals["settings/gestures.lua"].decode())
    # Keep original files in the private bundle so a reviewer can diff and roll back.
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        bundle = Path(temp) / "bundle"
        bundle.mkdir(mode=0o700)
        manifest = {}
        for name, data in changes.items():
            path = ko / name
            old = originals.get(name)
            if (path.read_bytes() if path.exists() else None) != old:
                raise ValueError("Source changed while preparing: " + name)
            if old == data:
                continue
            for folder, payload in (("before", old), ("after", data)):
                if payload is None:
                    continue
                dest = bundle / folder / "koreader" / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(payload)
                if dest.read_bytes() != payload:
                    raise OSError("Staging verification failed")
            manifest["koreader/" + name] = {"before": digest(old) if old is not None else None, "after": digest(data)}
        if manifest:
            (bundle / "manifest.json").write_text(json.dumps(manifest, indent=2))
            bundle.rename(output)
        return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("koreader", type=Path)
    parser.add_argument("output", type=Path, help="New private directory on the computer")
    parser.add_argument("--autosuspend", action="store_true", help="Stage the overdue timer fix")
    parser.add_argument("--ssh", action="store_true", help="Stage the Dropbear shutdown fixes")
    parser.add_argument("--wifi", action="store_true", help="Stage the Simple UI 3.1.0 Wi-Fi backport")
    parser.add_argument("--menus", action="store_true", help="Extend existing Library and Reading quick menus")
    args = parser.parse_args()
    try:
        result = prepare(args.koreader, args.output, autosuspend=args.autosuspend, ssh=args.ssh,
                         wifi=args.wifi, menus=args.menus)
        print(f"{len(result)} files staged. Kindle unchanged.")
    except (ValueError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile, KeyError) as error:
        parser.error(str(error))
