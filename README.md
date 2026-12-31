<img src="assets/cover.png" alt="Illustration: a chat request to change the home screen layout on a Kindle, beside a drawn e-reader showing the first page of Moby-Dick" width="100%">

# Kindle Toolkit

**English** · [Tiếng Việt](README.vi.md)

Say what you want in plain words, and your AI agent sets up your Kindle, customizes its reading interface, finds out why it stopped responding or sends books to it over Wi-Fi. Setup and customization work through [KOReader](https://github.com/koreader/koreader), a free reading app. On a stock Kindle, it can check the device and send books.

## Try asking

- "KOReader is running. Install Simple UI for me."
- "Change the icons and layout on my home screen."
- "Does my Kindle already have a launcher?"
- "My Kindle wakes up but ignores touch. What's wrong?"
- "Send this EPUB to my Kindle."

You need an AI agent that can run commands on your computer, such as Codex or Claude Code.

## What it can do

| What you want to do | Skill |
| --- | --- |
| Set up a Kindle from scratch for reading and transferring books over Wi-Fi. | [kindle-toolkit](kindle-toolkit/SKILL.md) |
| Check the firmware version and see whether the Kindle already has a launcher. | [kindle-device-readiness](kindle-device-readiness/SKILL.md) |
| Install or update Simple UI on a Kindle that already runs KOReader. | [kindle-koreader-setup](kindle-koreader-setup/SKILL.md) |
| Customize layout, tabs, icons, reading presets, Frontlight, Night Mode and the sleep screen in KOReader or Simple UI. | [kindle-ui-customization](kindle-ui-customization/SKILL.md) |
| Deliver an EPUB to a stock Kindle using Send to Kindle. | [kindle-library](kindle-library/SKILL.md) |
| Pair a new computer and transfer EPUBs to KOReader over SFTP. | [kindle-epub-wifi](kindle-epub-wifi/SKILL.md) |
| Diagnose a Kindle that stops responding after waking up. | [Read-only checks](kindle-device-readiness/references/wake.md) |
| Prepare Paperwhite 3 fixes while keeping custom menus. | [KOReader maintenance](kindle-koreader-setup/references/pw3.md) |

### What it does not do

It does not jailbreak your Kindle. It can check the device's current state and prepare a backup; installing KOReader and its extras starts once the Kindle already has a compatible environment. On a stock Kindle, you can still send books with Send to Kindle.

## Install

Clone the repository and install the skills. Python 3.9 or later is required.

```sh
git clone https://github.com/wblekhoa/kindle-toolkit.git
cd kindle-toolkit
python3 install.py
```

This installs for Codex (`~/.codex/skills`, or `skills` under `CODEX_HOME`). For Claude Code, pass its folder:

```sh
python3 install.py --dest ~/.claude/skills
```

Other agents work the same way with their own skills folder. On Windows, use `py -3 install.py` if the Python Launcher is available. If a skill with the same name has local changes, the installer reports its path so you can review it before replacing it.

### Update

From the `kindle-toolkit` folder:

```sh
git pull
python3 install.py --update
```

For Claude Code, add `--dest ~/.claude/skills`. Skills that differ are moved to `kindle-toolkit-backups`, next to the skills folder, before the new version is installed. Your Kindle pairing stays in place.

## Use it

In a new agent session, describe your goal or invoke a skill from the table directly. If SFTP is already configured, select **`$kindle-epub-wifi`** and attach your books. If your agent does not support installed skills, share this repository and ask it to read the appropriate `SKILL.md` for your goal. For tasks that need several steps, start with [kindle-toolkit](kindle-toolkit/SKILL.md).

For example, say “This is a new computer. I want to send EPUBs to KOReader over Wi-Fi, and I don't have a cable.” The agent will check the computer's connection, ask about your old computer if needed, and guide you through SFTP or Calibre, depending on what's available.

## License

[MIT](LICENSE), with one exception: the Simple UI code fragments quoted in [prepare_pw3.py](kindle-koreader-setup/scripts/prepare_pw3.py) stay under that project's GPL-3.0-or-later. KOReader (AGPL-3.0) and Simple UI (GPL-3.0-or-later) are separate projects and are not bundled here. The Paperwhite 3 tool downloads their fixes when you run it, and the KOReader and Simple UI files it produces keep their original licenses.

<sub>Not affiliated with Amazon. Kindle is a trademark of Amazon.com, Inc. or its affiliates. The device on the cover is a drawing.</sub>
