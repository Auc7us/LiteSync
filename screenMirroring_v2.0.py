import asyncio
from bleak import BleakClient
from colorthief import ColorThief
import io
from PIL import ImageGrab, Image

# %%%%%%%%%%%%%%%%%%%%%%%%%%% Update with your values you decided on from hackRGB.py %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
address   = "23:01:02:1D:58:1C"
uuid_char = "0000afd1-0000-1000-8000-00805f9b34fb"
ON_HEX    = "5bf000b5"
OFF_HEX   = "5b0f00b5"
#%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

# compute screen region once
screen_w, screen_h = ImageGrab.grab().size
W, H = 640, 480
L = (screen_w - W)//2
T = (screen_h - H)//2
REGION = (L, T, L+W, T+H)

buf = io.BytesIO()

def get_dominant_colour() -> str:
    img = ImageGrab.grab(REGION).resize((64,48), Image.NEAREST)
    buf.seek(0); buf.truncate()
    img.save(buf, format="PNG"); buf.seek(0)
    ct = ColorThief(buf)
    r, g, b = ct.get_color(quality=10)
    return f"{r:02x}{g:02x}{b:02x}"

async def send_command(client: BleakClient, hex_rgb="ffffff", dim="64", speed="00"):
    hdr = bytes.fromhex("5a0001")
    ftr = bytes.fromhex("00a5")
    payload = hdr + bytes.fromhex(hex_rgb) + bytes.fromhex(speed+dim) + ftr
    try:
        await client.write_gatt_char(uuid_char, payload)
    except Exception as e:
        print("write failed, retrying next frame:", e)

async def toggle_on(client: BleakClient):
    await client.write_gatt_char(uuid_char, bytes.fromhex(ON_HEX))
    print("Turned on")

async def toggle_off(client: BleakClient):
    await client.write_gatt_char(uuid_char, bytes.fromhex(OFF_HEX))
    print("Turned off")

async def init_client(address: str) -> BleakClient:
    client = BleakClient(address)
    print("Connecting")
    await client.connect()
    print(f"Connected to {address}")
    return client

async def disconnect_client(client: BleakClient):
    await client.disconnect()
    print("Disconnected")

async def loop_dominant_color(client: BleakClient, gap=0.12):
    while True:
        col = get_dominant_colour()
        await send_command(client, col, "f0", "00")
        await asyncio.sleep(gap)

async def main(address):
    client = await init_client(address)
    task = None
    try:
        await toggle_on(client)
        await asyncio.sleep(0.5)  # give Windows time to finish discovery
        task = asyncio.create_task(loop_dominant_color(client))
        await task
    except KeyboardInterrupt:
        print("User interrupted")
    except Exception as e:
        print("Error in main:", e)
    finally:
        if task:
            task.cancel()
            # allow loop to exit
            await asyncio.sleep(0)
        await toggle_off(client)
        await disconnect_client(client)

if __name__ == "__main__":
    try:
        asyncio.run(main(address))
    except KeyboardInterrupt:
        print("Stopped by user")
