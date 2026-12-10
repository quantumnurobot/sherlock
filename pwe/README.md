# PWE Search Confident: toolkit

PWE Search Confident = [Sherlock](https://github.com/sherlock-project/sherlock) (included in this repo) plus a small launcher, `pwe`, that runs three other open-source OSINT tools if you install them. Nothing else is bundled or modified.

| Need | Tool | License | How it is included |
|---|---|---|---|
| Username | Sherlock | MIT | this repo |
| Email | [holehe](https://github.com/megadose/holehe) | GPL-3.0 | not bundled; you `pip install` it |
| Phone | [PhoneInfoga](https://github.com/sundowndev/phoneinfoga) | GPL-3.0 | not bundled; you download the release |
| Names and everything else | [SpiderFoot](https://github.com/smicallef/spiderfoot) | MIT | not bundled; you `git clone` it |

Keeping the GPL tools out of the repo means they stay under their own license and this repo stays MIT. The launcher only starts them as separate programs.

## Easiest way (Windows, no typing)

1. Get this folder onto your PC (`git clone` it, or on GitHub click **Code > Download ZIP** and unzip it).
2. Open the folder and **double-click `setup-pwe-windows.cmd`**. Wait until it says "Done!".
3. A **PWE Search Confident** icon is now on your Desktop and in the Start menu. **Double-click it** to open the window.
4. Pick a tab (Username, Email, Phone), type what to look up, and click **Search**.

Username and email searches work right after setup. Phone and name searches need the extra downloads below.

---

## Manual setup (Python 3.12)

Run these in PowerShell from the repo folder. Everything uses `py -3.12`, since newer Pythons may fail to build dependencies.

```
py -3.12 -m pip install .
py -3.12 -m pip install holehe
mkdir pwe\tools
git clone https://github.com/smicallef/spiderfoot pwe\tools\spiderfoot
py -3.12 -m pip install -r pwe\tools\spiderfoot\requirements.txt
```

PhoneInfoga: download the Windows zip from https://github.com/sundowndev/phoneinfoga/releases, unzip `phoneinfoga.exe` into `pwe\tools\`.

Check what is installed: `pwe\pwe.cmd doctor`

## Use

```
pwe\pwe.cmd username someuser
pwe\pwe.cmd email someone@example.com
pwe\pwe.cmd phone +15551234567
pwe\pwe.cmd spiderfoot          (then open http://127.0.0.1:5001)
```

For a person's **name**, use the SpiderFoot web UI: create a scan, choose "Human Name" as the target type, and pick the modules you want. Name results are noisy, so treat them as leads to confirm, not facts.

## Responsible use

Search only for people and accounts you are allowed to investigate. Email, phone and name lookups touch personal data, so follow the law where you live and the terms of the services involved. Do not use these results to harass, stalk or defraud anyone.

## Private repo note

If this repo is private, `pip install git+https://github.com/...` fails without a login. Clone it with `git clone` (signed in to GitHub) and install from the folder with `py -3.12 -m pip install .`, or make the repo public in Settings.
