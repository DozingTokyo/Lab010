import asyncio
import shelve
from time import gmtime, strftime, sleep
from bleak import BleakScanner


KNOWN_DEVICES = {
    "Echo Dot-0X7": "4B:82:C6:CA:86:F8",
    "iHome iBT77v2": "35:9C:B1:5F:1A:3D"
}


# ---------------------------------------------
# ASYNC — SCAN FOR BLUETOOTH DEVICES
# ---------------------------------------------
async def scan_for_devices():
    print("Scanning for Bluetooth devices...")
    devices = await BleakScanner.discover()
    for device in devices:
        print(f"Device Name: {device.name}, Address: {device.address}")
    return devices


# ---------------------------------------------
# CHECK IF KNOWN DEVICES ARE NEARBY
# ---------------------------------------------
async def check_for_known_devices():
    devices = await BleakScanner.discover()
    nearby = {}

    for device in devices:
        if device.address in KNOWN_DEVICES.values():
            # Look up the device name from the dictionary
            device_name = [
                name for name, addr in KNOWN_DEVICES.items()
                if addr == device.address
            ][0]

            print(f"✓ {device_name} is nearby!")
            nearby[device_name] = device.address

    return nearby


# ---------------------------------------------
# LOG DEVICES TO A SHELVE DATABASE
# ---------------------------------------------
def log_devices(devices):
    with shelve.open("device_log") as db:
        for name, address in devices.items():
            key = f"{name}_{address}"
            timestamp = strftime("%Y-%m-%d %H:%M:%S", gmtime())

            if key in db:
                db[key].append(timestamp)
            else:
                db[key] = [timestamp]

    print("✓ Logged devices to device_log")


# ---------------------------------------------
# ASYNC SCAN WRAPPER
# ---------------------------------------------
async def scan():
    nearby = await check_for_known_devices()

    if nearby:
        log_devices(nearby)
    else:
        print("No known devices detected.")


# ---------------------------------------------
# MAIN LOOP
# ---------------------------------------------
def main():
    while True:
        print("\n==============================")
        print("Starting scan...")
        asyncio.run(scan())
        print("Sleeping for 15 seconds...")
        sleep(15)

        # Verify log contents
        print("\nVerifying log:")
        with shelve.open("device_log") as db:
            if len(db) == 0:
                print("(empty)")
            else:
                for key, timestamps in db.items():
                    print(f"{key}: {timestamps}")


# ---------------------------------------------
# RUN SCRIPT
# ---------------------------------------------
if __name__ == '__main__':
    main()
