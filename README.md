# BurntfaceTV Controller Overlay V.1

A transparent Windows overlay for the current Steam Controller with twin thumbsticks and square trackpads. The controls follow the hardware, including while another application has focus. No game plugin or browser server is needed.

![BurntfaceTV Controller Overlay V.1 preview](preview.png)

[Download Windows x64](https://github.com/burntface/BurntfaceTV-Controller-Overlay/releases/latest/download/BurntfaceTV-Controller-Overlay-V1-Windows-x64.zip)

**Noncommercial use only.** Controller and puck artwork adapted from [Valve Steam Hardware](https://gitlab.steamos.cloud/SteamHardware/SteamController) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See [credits and changes](CAD-ART.md). Preview uses simulated input. Trigger pivots are estimated.

## Run the portable release

1. Extract the Windows x64 ZIP to a folder. Keep BurntfaceTV Controller Overlay V.1.exe and _internal together.
2. Connect the controller and start BurntfaceTV Controller Overlay V.1.exe. Run one copy. The build is unsigned.
3. Drag the body to reposition. Right-click to change size, choose a background, check inputs or run the labeled animation demo. Close from the menu or press Esc while focused.

The release uses a directory so its Qt libraries can be replaced without rebuilding. The overlay stores only a local window size preference. No account, analytics or cloud connection is required.

## Test the gyro

Right-click and enable **Request gyro from controller**. This opt-in switch is off on each launch. It requests raw accelerometer and gyro reports while running with a wireless puck or USB data connection. It leaves game bindings unchanged. When Steam already supplies motion, the app uses that stream. If the app starts a stream, it asks the controller to stop it when you turn the switch off or close normally. Extra motion reporting can use battery power. Close the overlay normally before switching controller modes.

Enable **Show motion check** to see the sensor bars while turning the controller. The left column shows acceleration, the right column angular velocity. If Steam takes over the sensor while you change layouts, toggle the request off and back on. If a disconnect or forced application exit interrupts cleanup, reconnect the controller. Bluetooth only consumes motion that is already available.

## Read the hardware

- The wireless puck appears only for a receiver carrying live controller reports. Animated arcs indicate an active link, not a Wi-Fi signal-strength measurement. USB shows a cable, Bluetooth shows its own symbol, and a stale link clears the icon. The app cannot infer a separate charging-only lead.
- The pads show one contact per side, a short trace and a ring that grows with force. A click illuminates the surface. Thumbstick contact lights the rim. Pressing the stick moves its cap down.
- The four translucent inboard switches show the rear buttons. The outer rails show grip contact. Trigger bars show travel and brighten at the full-press flag.
- The miniature formula car responds to grip orientation and rotation rate. It represents the controller, never a vehicle in a game. Select Show motion check for accelerometer and gyro bars. IMU IDLE means the pad is transmitting no fresh sensor samples. Stale data recenters the car. Select Animation demo to preview motion without a controller.
- Input check lists unseen digital flags since launch and shows a snapshot of raw axes and pad pressure. The demo does not count towards physical test coverage.

## OBS

Right-click and choose OBS window + green. Add Window Capture for BurntfaceTV Controller Overlay V.1 and enable client-area capture. Add a green chroma key and check the soft edges in preview. The capture window should stay open and unminimized. Choose Desktop overlay to return to transparent mode. A game-only capture can omit other windows.

## Build on Windows

Use x64 CPython 3.13 and a fresh virtual environment. From this directory run

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe test_reports.py
    .venv\Scripts\python.exe test_overlay.py
    .venv\Scripts\python.exe overlay.py
    .venv\Scripts\python.exe build.py

The portable directory is build/release/BurntfaceTV Controller Overlay V.1. Run overlay.py with --demo for synthetic input. The Blender artwork is already baked. For an optional rebuild use Blender 5.3 in the project folder with these commands, which regenerate the model and textures.

    python -m pip install cadquery-ocp-novtk==8.0.1.1.0
    python bake.py
    blender -b --factory-startup -P sculpt.py

Keep SC_solid_stp_20260429.stp and SC_puck_solid_stp_20260429.stp in Downloads. Only load the local pickle caches you generated yourself. Face indices depend on these specific models and importer version. The Blender scene includes hidden complete reference meshes. Frame 1 shows the supplied orientation. Frames 15 through 30 show the display travel. See CAD-ART.md for the artwork terms.


The report reader supports one active pad at a time. The wireless puck is the physically tested connection. Wired USB and Bluetooth selection are protocol-based and still need hardware verification. The older 2015 Steam Controller, Steam Deck and Xbox controllers use other layouts. See THIRD-PARTY.md for components and upstream references.

The left overlapping-squares button shows Back/View and the right three lines show Start/Menu. The 16 trigger poses are rendered from the supplied trigger surfaces. L1/R1 are the front bumpers. The controller proportions are derived from the STEP model and the triggers are deliberately tipped toward the viewer for readability.
