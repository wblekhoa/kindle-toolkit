# Kindle Toolkit

[Tiếng Việt](README.vi.md)

A set of skills for AI agents with access to a local terminal. Describe what you want to do, and the agent will choose the appropriate skill for your stock Kindle or KOReader setup.

| What you want to do | Skill |
| --- | --- |
| Set up a Kindle from scratch for reading and transferring books over Wi-Fi. | [kindle-toolkit](kindle-toolkit/SKILL.md) |
| Check the firmware version and see whether the Kindle already has a launcher. | [kindle-device-readiness](kindle-device-readiness/SKILL.md) |
| Install or update Simple UI on a Kindle that already runs KOReader. | [kindle-koreader-setup](kindle-koreader-setup/SKILL.md) |
| Match the Frontlight slider background to the menu in Night Mode. | [kindle-ui-customization](kindle-ui-customization/SKILL.md) |
| Deliver an EPUB to a stock Kindle using Send to Kindle. | [kindle-library](kindle-library/SKILL.md) |
| Pair a new computer and transfer EPUBs to KOReader over SFTP. | [kindle-epub-wifi](kindle-epub-wifi/SKILL.md) |
| Diagnose a Kindle that stops responding after waking up. | [Read-only checks](kindle-device-readiness/references/wake.md) |
| Prepare Paperwhite 3 fixes while keeping custom menus. | [KOReader maintenance](kindle-koreader-setup/references/pw3.md) |

Jailbreak readiness covers checking the device's current state and preparing a backup. App installation starts once the Kindle has a compatible environment.

## Install on a new computer

Clone the repository and install the skills. Python 3.9 or later is required.

```sh
git clone https://github.com/wblekhoa/kindle-toolkit.git
cd kindle-toolkit
python3 install.py
```

On Windows, use `py -3 install.py` if the Python Launcher is available. The installer uses the `skills` directory under `CODEX_HOME`, or `~/.codex/skills` if `CODEX_HOME` is unset. Pass `--dest` to use another agent's skills directory. If a skill with the same name has local changes, the installer reports its path so you can review it before replacing it.

In a new agent session, describe your goal or invoke a skill from the table directly. If SFTP is already configured, select **`$kindle-epub-wifi`** and attach your books. If your agent does not support installed skills, share this repository and ask it to read the appropriate `SKILL.md` for your goal. For tasks that need several steps, start with [kindle-toolkit](kindle-toolkit/SKILL.md).

For example, say “This is a new computer. I want to send EPUBs to KOReader over Wi-Fi, and I don't have a cable.” The agent will check the computer's connection, ask about your old computer if needed, and guide you through SFTP or Calibre, depending on what's available.
