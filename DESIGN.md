# Design Document: Media Loop Converter

## 1. Overview
The Media Loop Converter is a Windows-based desktop application designed to combine audio files (MP3) with visual elements (Images or MP4 videos). It specializes in looping or extending visual content to match the duration of an audio track or a user-defined length.

## 2. Goals & Standards
- **Modular:** Clear separation between UI, configuration, and media processing logic.
- **Pythonic:** Adherence to PEP 8, using type hints and idiomatic Python.
- **Efficient:** Use FFmpeg for high-performance media processing, minimizing re-encoding where possible.
- **Clear:** Self-documenting code with meaningful variable names and concise comments.
- **Testable:** Decoupled business logic to allow unit testing of FFmpeg command generation and configuration management.

## 3. Tech Stack
- **Language:** Python 3.10+
- **UI Framework:** `customtkinter` (Modern Windows UI)
- **Media Processing:** `ffmpeg` (via `subprocess` for maximum control)
- **Settings Persistence:** `json` (config.json)
- **Packaging:** `PyInstaller`

## 4. Architecture
### 4.1. Core Components
- **`App` (Main UI):** Handles the main window, file selection, and primary user interactions.
- **`SettingsManager`:** Handles reading and writing user preferences to `config.json`.
- **`FFmpegEngine`:** Responsible for constructing and executing FFmpeg commands.
- **`VideoToolsDialog`:** A secondary window for advanced MP4 speed/duration adjustments.
- **`ConversionTask`:** A background thread/worker to handle the conversion process without freezing the UI.

### 4.2. Data Flow
1. User selects files.
2. `SettingsManager` saves paths.
3. User configures parameters (looping, duration, speed).
4. `FFmpegEngine` generates a command string.
5. `ConversionTask` executes the command and reports progress.

## 5. Functional Specifications
- **Persistence:** App remembers last used directories for MP3, Image, and MP4 files.
- **Image Mode:**
    - Default: Image duration = MP3 duration.
    - Custom: User sets exact duration (can be longer than MP3).
- **Video Mode:**
    - Default: Video loops to match MP3 duration.
    - Custom: Video loops to match a specific user-defined duration.
- **Speed Dialog:**
    - Manual speed multiplier (0.1x to 3.0x).
    - Auto-calculate speed based on target duration.

## 6. Error Handling
- Validation of file existence before conversion.
- Handling of FFmpeg execution errors with user feedback.
- Graceful degradation if FFmpeg is not found in the system PATH.

## 7. Future Extensibility
- Support for more audio/video formats (WAV, MKV, etc.).
- Multiple images (slideshow mode).
- Batch processing.
