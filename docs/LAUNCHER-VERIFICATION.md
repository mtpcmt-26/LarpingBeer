# Launcher verification

## Interface and ownership

The LarpingBeer-owned launcher lives in `launcher/`. Its instrument geometry,
lighting and fallback illustration are generated locally. The scene redraws on
resize and pointer movement, then becomes idle. Reduced motion and light
quality disable pointer animation. The inherited workspace remains accessible
for advanced operations.

The launcher uses the pinned upstream Tauri commands for persistence, launch
checks, engine selection and file operations. Changes to game settings require
confirmation. Save listings are read-only. The backup action creates a copy
through the upstream storage command. Existing restoration tools remain in the
detailed workspace.

## Automated checks

The Check and build workflow runs the Python preparation tests, JavaScript
syntax checks, pure launcher model tests and a Chromium browser check. The
browser check uses a deterministic Tauri fixture and exercises navigation,
settings persistence, mod state, storage measurement and responsive layouts.
It captures screenshots at 2560×1440, 1920×1080, 1024×700 and 760×650.

The browser check compares 120 status updates with the original launcher at
commit `cb940f4`. It records elapsed time and the number of DOM elements
created. The current implementation must create zero elements for status-only
updates. The workflow uploads screenshots and raw measurements as
`launcher-browser-evidence`.

## Limits

The browser fixture does not initialize the Windows runtime or the game.
The Windows build and WebView smoke workflows provide separate coverage.
Gameplay FPS, GPU utilization, frame pacing and compatibility require repeated
tests on supported physical hardware. No gameplay improvement is claimed from
the launcher benchmark.

The Classic engine remains based on the pinned upstream implementation.
LarpingBeer owns the launcher and its presentation rules. Further independent
engine work should begin at narrow, tested interfaces and retain the existing
runtime as a compatibility fallback until measured replacements exist.

## Hosted measurement

[Browser verification](https://github.com/mtpcmt-26/LarpingBeer/actions/runs/52442564830)
on Ubuntu 24.04 measured 120 synchronous status updates in headless Chromium.
The median of seven batches was 7.3 ms for the original launcher and 0.6 ms
for the new launcher. The original created 5,760 DOM elements per batch.
The new launcher created zero. These are fixture measurements of status
updates and exclude gameplay, GPU utilization and frame pacing.

The desktop screenshots revealed that the navigation overflowed at smaller
window widths. The responsive navigation was subsequently tightened and wraps
below 900 pixels. The updated layout is covered by the same browser check.

## Game folder inspection

Folder selection performs a bounded, read-only inspection of the selected
directory or one direct child. The launcher reports the executable format,
manifest version and missing required files before asking to save the folder
in launcher settings. Ambiguous selections require the exact folder. The
inspection does not write to game files or saves.
