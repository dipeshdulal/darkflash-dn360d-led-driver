import usb.core
import usb.util
import time
from protocol_utils import create_all_displays
from system_monitor import get_all_metrics

# --- DEVICE IDENTIFIERS & PACKET DATA ---
# MSR-101U (ID 5131:2007)
VENDOR_ID = 0x5131
PRODUCT_ID = 0x2007

# The target interface number (typically 0 for single-interface HID devices)
INTERFACE_NUMBER = 0

# The Interrupt OUT endpoint address (Check device descriptor if necessary, but 0x01 is common)
# NOTE: The host sends this packet (OUT), so the endpoint address must be an OUT endpoint.
OUT_ENDPOINT = 0x02  # Common Interrupt OUT endpoint for devices
IN_ENDPOINT = 0x82  # Interrupt IN endpoint for receiving acknowledgments


def send_interrupt_out_and_wait(dev, packet_data: list, timeout=1000):
    """
    Sends the specified packet_data to the Interrupt OUT endpoint and waits
    for device acknowledgment via Interrupt IN endpoint.

    Args:
        dev: USB device object
        packet_data: Data to send
        timeout: Timeout in milliseconds for waiting for response (default 1000ms)

    Returns:
        bool: True if send and receive successful, False otherwise
    """

    # Send the Interrupt OUT transfer
    try:
        print(f"📤 Sending {len(packet_data)} bytes to endpoint {hex(OUT_ENDPOINT)}...")

        # Use dev.write() for Interrupt OUT transfers
        bytes_sent = dev.write(OUT_ENDPOINT, packet_data, timeout=timeout)

        if bytes_sent == len(packet_data):
            print(f"✅ Sent {bytes_sent} bytes successfully.")
        else:
            print(
                f"⚠️ WARNING: Sent {bytes_sent} bytes, but expected {len(packet_data)}."
            )
            return False

    except usb.core.USBError as e:
        print(f"❌ SEND FAILED: {e}")
        return False

    # Wait for acknowledgment from device via Interrupt IN
    try:
        print(f"📥 Waiting for acknowledgment from endpoint {hex(IN_ENDPOINT)}...")

        # Read from Interrupt IN endpoint
        response = dev.read(
            IN_ENDPOINT,
            64,  # Read up to 64 bytes
            timeout=timeout,
        )

        # Convert array to hex string for display
        hex_str = "".join(f"{b:02x}" for b in response[:8])
        print(f"✅ Received {len(response)} bytes acknowledgment: {hex_str}...")
        return True

    except usb.core.USBError as e:
        if e.errno == 110:  # Timeout
            print(f"⏱️ TIMEOUT: No acknowledgment received within {timeout}ms")
        else:
            print(f"❌ READ FAILED: {e}")
        return False


def main():
    # 1. Find the device
    dev = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)

    if dev is None:
        print(
            f"❌ Device not found (VID: {hex(VENDOR_ID)}, PID: {hex(PRODUCT_ID)}). Check connection."
        )
        return

    if type(dev) is not usb.core.Device:
        print("❌ Unexpected device type found.")
        return

    print(f"Device found: {dev.product} by {dev.manufacturer}")

    # 1. Detach Kernel Driver (Fix for Resource Busy)
    if dev.is_kernel_driver_active(INTERFACE_NUMBER):
        try:
            print(f"Kernel driver active on interface {INTERFACE_NUMBER}. Detaching...")
            dev.detach_kernel_driver(INTERFACE_NUMBER)
        except usb.core.USBError as e:
            print(f"FATAL: Could not detach kernel driver: {e}")
            return

    # 2. Configure and Claim Interface
    try:
        if dev.get_active_configuration() is None:
            dev.set_configuration()
        usb.util.claim_interface(dev, INTERFACE_NUMBER)
        print(f"Interface {INTERFACE_NUMBER} claimed.")

    except usb.core.USBError as e:
        print(f"FATAL: Failed to configure or claim interface: {e}")
        return

    # Create all display controllers
    packet_data, freq_display, ram_display, cpu_display, temp_display = (
        create_all_displays()
    )

    current_sequence = 0

    print("\n🚀 Starting live system monitoring...")
    print("=" * 60)
    print("Press Ctrl+C to stop")
    print("=" * 60)

    try:
        while True:
            # Clear packet data
            packet_data[:] = bytearray(64)

            # Set front bytes (sequence, 0x00, 0x01)
            packet_data[0] = current_sequence
            packet_data[1] = 0x00
            packet_data[2] = 0x01

            # Get real system metrics
            metrics = get_all_metrics(cpu_interval=0.1)

            # Extract values with fallbacks
            cpu_freq = metrics["cpu_freq"] if metrics["cpu_freq"] else 0
            ram_percent = int(metrics["ram_usage"])
            cpu_percent = int(metrics["cpu_usage"])
            cpu_temp = metrics["cpu_temp"] if metrics["cpu_temp"] else 0

            # Split temperature into whole and decimal parts
            temp_celsius = int(cpu_temp)
            temp_decimal = int((cpu_temp - temp_celsius) * 10)

            # Clamp values to display ranges
            freq_mhz = int(min(cpu_freq, 9999))
            ram_percent = max(0, min(100, ram_percent))
            cpu_percent = max(0, min(100, cpu_percent))
            temp_celsius = max(0, min(99, temp_celsius))
            temp_decimal = max(0, min(9, temp_decimal))

            # Update displays
            freq_display.set_frequency(freq_mhz)
            ram_display.set_ram_percentage(ram_percent)
            cpu_display.set_cpu_percentage(cpu_percent)
            temp_display.set_temperature(temp_celsius, decimal=temp_decimal)

            # Display current values
            print(
                f"Seq: {current_sequence:3d} | "
                f"Freq: {freq_mhz:4d} MHz | "
                f"RAM: {ram_percent:3d}% | "
                f"CPU: {cpu_percent:3d}% | "
                f"Temp: {temp_celsius:2d}.{temp_decimal}°C"
            )

            # Send to device and wait for acknowledgment
            success = send_interrupt_out_and_wait(dev, list(packet_data), timeout=1000)

            if not success:
                print("⚠️ Failed to receive acknowledgment, continuing anyway...")

            current_sequence = (current_sequence + 1) % 256

            # Small delay before next update (if needed)
            time.sleep(5)

    except KeyboardInterrupt:
        print("\n\n🛑 Monitoring stopped by user")

    print("=" * 60)
    print("✅ System monitoring complete!")

    # 4. Cleanup and Reattach Driver
    usb.util.release_interface(dev, INTERFACE_NUMBER)
    try:
        dev.attach_kernel_driver(INTERFACE_NUMBER)
        print("Kernel driver reattached.")
    except:
        pass


if __name__ == "__main__":
    main()
