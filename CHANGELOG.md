# LarpingBeer Changelog

## [v3.1.0] — Performance Release
Released 2027-01-01.

LarpingBeer is a fork of Suspect, rebuilt as a Windows Tauri/WebView2 game launcher
with a focus on startup and discovery performance.

### Performance improvements
- Cached CPU feature detection (CPUID x86-64-v3 + AVX) — detected once per session
  instead of on every bundled-engine check (~71% faster in the QPC timing
  microbenchmark on GitHub-hosted Windows runners).
- Cached game-candidate discovery — the candidate directory listing runs once and
  is reused, cutting repeated discovery scans.
- Engine install verified with SHA-256 before extraction; archive extraction
  guarded against path traversal, symlinks/junctions, and ZIP64 abuse.

### How to install it
Download `LarpingBeer-Windows.zip` from the Releases page and extract it anywhere.
There is no installer — this is a portable build. Run `LarpingBeer-Launcher.exe` to
start. The bundled Suspect engine is extracted and verified on first launch.

### How to run it
1. Extract `LarpingBeer-Windows.zip` to a folder of your choice.
2. Double-click `LarpingBeer-Launcher.exe` (or run it from a terminal).
3. The launcher scans your configured game folders, verifies the bundled engine,
   and lists detected games. Select a game and press Launch.

This release is unsigned unless the signed release process is configured.

Portable build: the WebView smoke run is exercised on pushes tagged `[smoke-windows]` and must pass before `publish-portable.yml` can create the v3.1.0 release.
