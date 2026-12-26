# ApexPad

A transparent Windows overlay for the current Steam Controller with twin thumbsticks and square trackpads. The controls follow the hardware, including while another application has focus. No game plugin or browser server is needed.

[Download for Windows x64](https://github.com/burntface/ApexPad/releases/latest/download/ApexPad-Windows-x64.zip) · [All downloads and checksums](https://github.com/burntface/ApexPad/releases/latest)

![Generic overlay](preview.png)

## BurntFaceTV CAD edition

The optional [CAD edition](https://github.com/burntface/ApexPad/releases/latest/download/ApexPad-CAD-NC-Windows-x64.zip) uses Valve's controller and puck surfaces. **Noncommercial use only.** See [artwork credits and license](CAD-ART.md). Trigger travel uses estimated pivots. Both previews use simulated inputs.

![CAD edition](cad.png)

The generic edition uses independently modeled artwork. For a source build, clone this repository or extract ApexPad-GitHub-Source.zip and open the ApexPad folder before following the build steps below.

## Run the portable release

1. Extract the Windows x64 ZIP to a folder. Keep ApexPad.exe and _internal together.
2. Connect the controller and start ApexPad.exe. Run one copy. The build is unsigned.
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

Right-click and choose OBS window + green. Add Window Capture for ApexPad and enable client-area capture. Add a green chroma key and check the soft edges in preview. The capture window should stay open and unminimized. Choose Desktop overlay to return to transparent mode. A game-only capture can omit other windows.

## Build on Windows

Use x64 CPython 3.13 and a fresh virtual environment. From this directory run

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe test_reports.py
    .venv\Scripts\python.exe test_overlay.py
    .venv\Scripts\python.exe overlay.py
    .venv\Scripts\python.exe build.py

The portable directory is build/release/ApexPad. Run overlay.py with --demo for synthetic input. The Blender artwork is already baked. For an optional rebuild use Blender 5.3 in the project folder with these commands, which regenerate the model and textures.

    blender -b --factory-startup -P sculpt.py
    blender -b ApexPad.blend -P bake.py

The report reader supports one active pad at a time. The wireless puck is the physically tested connection. Wired USB and Bluetooth selection are protocol-based and still need hardware verification. The older 2015 Steam Controller, Steam Deck and Xbox controllers use other layouts. See THIRD-PARTY.md for components and upstream references.

The left overlapping-squares button shows Back/View and the right three lines show Start/Menu. The 16 trigger poses are rendered from a pivoting concave mesh. L1/R1 are the front bumpers. The controller proportions are reference-based and the triggers are deliberately tipped toward the viewer for readability.

