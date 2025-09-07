import asyncio
import mss
import time
from PIL import Image, ImageStat
from bleak import BleakClient

# %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%% Update with your values you decided on from hackRGB.py %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
ADDRESS   = "23:01:02:1D:58:1C"
UUID_CHAR = "0000afd1-0000-1000-8000-00805f9b34fb"
ON_CMD    = bytes.fromhex("5bf000b5")
OFF_CMD   = bytes.fromhex("5b0f00b5")
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

# compute capture region once
with mss.mss() as sct:
    mon = sct.monitors[1]
    W, H = 640, 480
    L = mon["left"] + (mon["width"]  - W)//2
    T = mon["top"]  + (mon["height"] - H)//2
    REGION = {"left": L, "top": T, "width": W, "height": H}

async def main():
    print(f"[{time.strftime('%H:%M:%S')}] Connecting to {ADDRESS}")
    async with BleakClient(ADDRESS, timeout=10.0) as client:
        print(f"[{time.strftime('%H:%M:%S')}] Connected: {client.is_connected}")
        print(f"[{time.strftime('%H:%M:%S')}] Turning on")
        await client.write_gatt_char(UUID_CHAR, ON_CMD, response=False)
        await asyncio.sleep(0.3)

        frame = 0
        try:
            with mss.mss() as sct:
                while True:
                    start = time.time()
                    shot = sct.grab(REGION)
                    img   = Image.frombytes("RGB",
                                             (REGION["width"], REGION["height"]),
                                             shot.rgb)
                    small = img.reduce(20)    # 640→32, 480→24
                    stat  = ImageStat.Stat(small)
                    r, g, b = map(int, stat.mean[:3])
                    frame += 1

                    # compute perceived luminance
                    lum = 0.2126*r + 0.7152*g + 0.0722*b
                    # scale 0–255 to 0–240 then round to nearest 16
                    level = int(lum/255*240)
                    level = (level + 8)//16*16
                    level = max(0, min(240, level))
                    dim_hex = f"{level:02x}"

                    payload = bytes.fromhex(
                        f"5a0001{r:02x}{g:02x}{b:02x}00{dim_hex}00a5"
                    )
                    try:
                        await client.write_gatt_char(UUID_CHAR,
                                                    payload,
                                                    response=False)
                        # minimal debug:
                        # print(f"F{frame:03d}: RGB=({r:3d},{g:3d},{b:3d}) "
                        #       f"lum={int(lum):3d} dim=0x{dim_hex}")
                    except Exception as e:
                        print(f"[{time.strftime('%H:%M:%S')}] Write error: {e}")

                    # cap to ~30 FPS
                    elapsed = time.time() - start
                    await asyncio.sleep(max(0, 1/30 - elapsed))
        except asyncio.CancelledError:
            print(f"[{time.strftime('%H:%M:%S')}] Loop cancelled")
        finally:
            print(f"[{time.strftime('%H:%M:%S')}] Turning off")
            await client.write_gatt_char(UUID_CHAR, OFF_CMD, response=False)
            print(f"[{time.strftime('%H:%M:%S')}] Disconnected")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"[{time.strftime('%H:%M:%S')}] Stopped by user")
