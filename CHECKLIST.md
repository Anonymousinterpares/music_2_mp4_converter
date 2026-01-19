# Project Checklist: Media Loop Converter

## Phase 1: Environment & Scaffolding
- [x] Initialize Python environment.
- [x] Install dependencies (`customtkinter`, `pyinstaller`).
- [x] Verify `ffmpeg` availability on the system.
- [x] Create project structure:
    - `main.py` (Entry point)
    - `core/ffmpeg_engine.py`
    - `core/settings.py`
    - `ui/main_window.py`
    - `ui/tools_dialog.py`

## Phase 2: Persistence & Settings
- [x] Implement `SettingsManager` to handle `config.json`.
- [x] Implement logic to save/load last used paths.
- [x] Create basic UI layout with file selection buttons.

## Phase 3: FFmpeg Logic (The Engine)
- [x] Implement Image-to-Video command generation.
- [x] Implement MP4-Looping command generation.
- [x] Implement Speed/PTS adjustment logic.
- [x] Write unit tests for command string generation.

## Phase 4: Main UI Implementation
- [x] Build the main `customtkinter` interface.
- [x] Implement toggling between Image and MP4 modes.
- [x] Add input fields for duration and validation logic.
- [x] Implement the "CONVERT" button with background threading.
- [x] Add progress/log feedback in the UI.

## Phase 5: Advanced MP4 Tools
- [x] Create the `VideoToolsDialog` for speed/duration adjustment.
- [x] Implement "Match Duration" calculation logic.
- [x] Integrate tool output back into the main conversion flow.

## Phase 6: UI/UX Modernization
- [x] Implement Drag & Drop support for files.
- [x] Add a graphical Live Progress Bar (parsing FFmpeg output).
- [x] Display Preview Thumbnails for selected visuals.
- [x] Implement Estimated File Size calculation.

## Phase 7: Visual & Media Polish
- [x] Add Fade In/Out options for video and audio.
- [x] Implement Resolution & Aspect Ratio management (Letterboxing).
- [x] Add Audio Normalization feature.

## Phase 8: Performance & Efficiency
- [x] Implement Hardware Acceleration (NVENC/VAAPI/AMF) detection and usage.
- [x] Add "Instant Loop" logic using stream copying (when no re-encoding is needed).

## Phase 9: Workflow Features
- [x] Implement Batch Processing queue.
- [x] Add Output Profiles (e.g., Discord, Instagram, High-Quality).

## Phase 10: Stability & Safety
- [x] Implement Automatic FFmpeg downloader/checker.
- [x] Add robust Temporary File Management and cleanup logic.

## Phase 11: Polishing & Packaging
- [ ] Conduct final integration testing.
- [ ] Refine UI styling (colors, padding, icons).
- [ ] Create build script for `PyInstaller`.
- [ ] Generate `.exe` and verify on a clean Windows environment.
