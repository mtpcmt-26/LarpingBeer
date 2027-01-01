Suspect is a launcher for Windows with two engines that run your own copy of the game. You choose the engine in the launcher, without installing anything again. It is free and open source. No game files are included. Up to version 2.4.0 the project was called VIctory Suspect.

SUSPECT CLASSIC â€” The engine of the versions before 3.0.0. It runs on NVIDIA cards only, and it is always there as the safe option.
SUSPECT NATIVE â€” A modified version of another free project (GPL-3.0-or-later), with Suspect's name, icon, look and texts. The credits name that project and its authors. It has code for NVIDIA, AMD and Intel cards.
Each engine keeps its own files, caches, settings and saved games.

| | Suspect Classic | Suspect Native |
|---|---|---|
| PC | 64-bit Windows 10 or 11, and a CPU with AVX2 (x86-64-v3) | 64-bit Windows. We have tried it on Windows 11 only |
| Graphics card | NVIDIA GTX 16, RTX 20 or newer. On a GTX 16 the light indoors comes out wrong: use Native | NVIDIA GTX 16, RTX 20 or newer; AMD RX 6000 or newer; Intel Arc. These do not work: GTX 10 and older, RX 5000, RX 500 and older. What it asks of the card: Direct3D 12 feature level 12_0, Shader Model 6.6, resource binding tier 3, tiled resources tier 2, mesh shaders and enhanced barriers (a recent driver) |
| Ray tracing | Off, lite or full | Optional. It needs DXR 1.1 |
| Game | Your own copy. The launcher warns you if its version is not the supported one | The same |
| Disk | About 10 GB free for the cache. The engine's download is about 380 MB | Room for its own caches. It is one file, which the launcher downloads |

You do not have to look your card up: the launcher asks it, and says for each engine whether it can run and, if not, why. Native does not require Resizable BAR: without it you get a warning only.

## Get started

Download the launcher and open it. None of our programs is signed, so SmartScreen or your antivirus may warn about them. You can check the file first.

Choose Settings â†’ Game folder and select the folder that has `game_scarlett_master.exe`.

Open Library â†’ Versions and install your engine. For Suspect Native, press Install on SUSPECT NATIVE. For Suspect Classic, choose Download engine and check that 3.2.1 says In use. You can have both.

Choose SUSPECT NATIVE or SUSPECT CLASSIC on the first page. The launcher remembers the last one you used.

Press Play. With Classic, review your profile in Graphics first: its first launch prepares the shaders and can take 30 minutes or more. With Native, the first launch makes the game's programs from your own game files. That preparation is long, and it may go on in the second start. In the only series we have measured (Ryzen 5 5600X, RTX 3070), the first start took about 12.5 minutes and the second about 13 more, after we had stopped the background compiling. With nothing left to do, the next ones took 7 to 9 seconds. Your PC may take more or less.

## Upgrading from v1.2.0 or newer

Update the launcher first: it updates itself as before. After it restarts, open Library â†’ Versions, install the Classic engine and check that v3.2.1 says In use, or install Suspect Native, or both. Everything of Classic stays: its versions, settings, saved games, your own mods, caches and session history, and the earlier engine if you want to go back. The mods that the 2.x launcher put in, like the menu on Insert, do not come with the 3.0.0 engine.

## New names

The data folder is now called `%LOCALAPPDATA%\Suspect`: the launcher renames `%LOCALAPPDATA%\VIctorySuspect` by itself, without copying anything. In a new installation you can choose another folder on the first page.

The game's files are now `suspect-classic.exe` and `suspect-native.exe`.

With an NVIDIA card, accept Set the profile when the launcher asks: the driver's profile for Classic has to be set again once, and Windows asks for administrator permission.

A launcher that updates itself keeps its file name, `VIctory-Suspect-Launcher.exe`. To update by hand, replace that file with the file of that same name: `Suspect-Launcher.exe` is for new installations.

## Installing Classic by hand

Put the engine ZIP next to the launcher without extracting it, and choose Add local ZIP in Versions.

## Linux with a Radeon

The Linux launcher installs Suspect Native and starts it with Proton, on Radeon and Intel cards too. It is experimental, and we have not tried it on Linux ourselves. Steps and known issues

Installation guide Â· Troubleshooting Â· Linux (experimental)

## Saved games

Each engine has its own saved games. Library â†’ Saved games shows those of the engine in use. There you can bring those of the other engine, or take these to it, and it warns you if the ones that would be replaced are newer. The ones replaced are copied first, and the ones they are taken from are only read.

## DLSS, FSR and DLSS 5

**Suspect Native** â€” On NVIDIA RTX cards: DLSS Super Resolution, DLAA, Ray Reconstruction and Reflex, and DLSS frame generation on RTX 40 and 50. On any card: FSR upscaling, and frame generation with FSR (2x, experimental), Intel XeSS (2x, and up to 4x on Intel's) or MVFG, which is built in (2x to 6x, experimental). XeSS as an upscaler is not in Native. NVIDIA's, AMD's and Intel's files are not part of Native. On an NVIDIA card, once a version of Classic is installed, the launcher gives it that version's files: DLSS, Ray Reconstruction, frame generation, Streamline and, from Classic 3.0.0 on, the DLSS 5 file for your card. Native keeps them if you delete Classic. Without Classic, and for AMD's and Intel's files, the Graphics page has DLSS and FSR files while Native is in use: Native then fetches them from the GitHub of NVIDIA, AMD or Intel and checks them.

| Your card | Upscaling in Native | Frame generation in Native |
|---|---|---|
| RTX 50 | DLSS or FSR | DLSS, FSR, XeSS or MVFG |
| RTX 40 | DLSS or FSR | DLSS, FSR, XeSS or MVFG. DLSS at 3x or more, with VSync off, uses the unlock built into Suspect Native, which comes from Darner and is not NVIDIA's official way |
| RTX 20 and 30 | DLSS or FSR | FSR, XeSS or MVFG. DLSS only with your own MFG Unlocker, which Suspect neither includes nor downloads |
| Other cards that can run Native | FSR | FSR, XeSS or MVFG |

We have only an RTX 3070: we have not tried the other rows ourselves, and the results say what was tried on ours.

**Suspect Classic** â€” DLSS, Ray Reconstruction, Frame Generation, Reflex and Streamline come with the engine, and so does NVIDIA's DLSS 5 model for RTX 50. There is nothing to download or import. They are 13 files from NVIDIA, counting its licences, unmodified and under NVIDIA's own licence.

| Your card, in Classic | Upscaling | Frame generation | DLSS 5 (experimental) |
|---|---|---|---|
| RTX 50 | DLSS | NVIDIA | Included. We have no RTX 50, so we have not seen it run |
| RTX 40 | DLSS | NVIDIA | With the openNR build, which the launcher prepares |
| RTX 20 and 30 | DLSS | MVFG, built in | With the openNR build, which the launcher prepares |
| GTX 16 | FSR | No documented mode | Not available |

In Suspect Classic, Ray Reconstruction is on from the start in a new installation with an RTX card. DLSS 5 stays off until you turn it on in Graphics in the launcher, or in F10 â†’ NVIDIA and upscaling. The openNR build is NVIDIA's model changed with openNR (MIT), which is not part of this project. The engine's package brings only what the build has different, and the launcher makes it on your PC. It needs the NVIDIA driver 610.88 or newer. We have not tried DLSS 5 in the game with it in this version. More about each card
