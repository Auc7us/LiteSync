# LiteSync
## Ambient RGB Light Control with Screen Mirroring

This repository contains Python scripts that control cheap Bluetooth RGB light strips (tested on **Keepsmile 100ft LED Strip Lights from Amazon**) and extend them with **PC screen mirroring for ambient lighting**.  
Instead of relying on the limited vendor mobile app, these scripts provide direct Bluetooth Low Energy (BLE) control and real-time color synchronization with your screen.

<img src="demo.gif" width="500"> 

---

## Features

- **Direct BLE Light Control**
  - Turn lights on/off  
  - Set custom RGB colors  
  - Adjust brightness and speed  
  - Trigger built-in light effects and mic-based modes  

- **Screen Mirroring Modes**
  - Capture screen regions and send the **dominant color** to lights in real-time  
  - Updated versions improve capture efficiency, color accuracy, and performance (up to ~30 FPS)  

- **Cheap DIY Ambilight Setup**
  - Works with common chinese Bluetooth LED strips on Amazon  
  - Verified working on **Keepsmile 100ft LED Strip Lights (Amazon)**  
  - Avoids the need for expensive proprietary ambilight kits  

---

## Repository Structure

- **`hackRGB.py`** – Base script for exploring services and characteristics of the light device over BLE. Useful for debugging and device-specific tweaks.  
- **`lightControlTest_v0.1.py`** – Minimal demo script to toggle lights on and set solid colors.  
- **`screenMirroring_v1.0.py`** – First working screen mirroring implementation using `PIL.ImageGrab`.  
- **`screenMirroring_v2.0.py`** – Optimized mirroring with more efficient color sampling.  
- **`screenMirroring_v2.1.py`** – Latest version with `mss` for fast screen capture, brightness scaling, and stable ~30 FPS operation.  

---

## Requirements

- Python 3.9+  
- Bluetooth Low Energy (BLE) adapter on your PC (Most laptops and PC have it)
- Tested on Windows, may require adaptation on Linux/Mac  

### Python Dependencies
Install required libraries:

```bash
pip install bleak pillow colorthief mss
```

---

## Setup

1. **Find your device address**  
   - Replace `address = "23:01:02:1D:58:1C"` in scripts with your light’s Bluetooth MAC address.  
   - You can scan using `bluetoothctl` (Linux) or a BLE scanner app.  

2. **Update UUID if needed**  
   - Most Keepsmile lights use:  
     `0000afd1-0000-1000-8000-00805f9b34fb`  
   - Confirm with `hackRGB.py` if your model differs.  
   - ChatGPT is your friend, use it to figure out the UUID changes if needed. :")

3. **Run a test**  
   ```bash
   python lightControlTest_v0.1.py
   ```
   You should see your light turn on and set to red.  

4. **Enable screen mirroring**  
   Run the latest version:  
   ```bash
   python screenMirroring_v2.1.py
   ```

---

## Notes

- Adjust **capture region** size in the script for better performance vs. accuracy.  
- Brightness is auto-scaled based on perceived luminance in `v2.1`.  
- For multi-monitor setups, update the `REGION` logic accordingly.  

---

## Troubleshooting

- If connection fails, verify the MAC address and ensure the device is not paired in another app.
- If colors or brightness do not change, confirm the characteristic UUID and that your model accepts the same packet format.
- On Linux or macOS, you might need additional BLE permissions or to run with sudo depending on your setup.

---

## Disclaimer

These scripts were tested specifically on the **Keepsmile 100ft LED Strip Lights (Amazon)**.  
Other BLE-based lights may work with minor adjustments, but packet formats may differ.