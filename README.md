# Darkflash DN360 AIO Cooler Display Monitor

A Python program to display real-time system metrics (CPU usage, RAM usage, CPU temperature, and CPU frequency) on the Darkflash DN360 AIO Cooler LED display (MSR-101U USB device).

## Features

- **Real-time monitoring**: CPU usage, RAM usage, CPU temperature, and CPU frequency
- **USB communication**: Sends data via USB Interrupt OUT endpoint and waits for device acknowledgment
- **Smart display**: Automatically hides leading zeros for cleaner display
- **Systemd integration**: Can run as a background service on Linux

## Requirements

- Python 3.13+
- USB device: MSR-101U (VID: 0x5131, PID: 0x2007)
- Linux system with systemd (for service mode)

## Installation

1. Install dependencies:
```bash
uv sync
```

2. Ensure your user has access to USB devices (add to plugdev group):
```bash
sudo usermod -a -G plugdev $USER
```

3. Log out and log back in for group changes to take effect.

## Usage

### Manual Mode

Run the program directly:
```bash
python main.py
```

Press `Ctrl+C` to stop.

### Systemd Service Mode

To run the monitor as a background service that starts automatically:

#### 1. Install the service file:
```bash
sudo cp darkflash-dn360-monitor.service /etc/systemd/system/
```

#### 2. Reload systemd to recognize the new service:
```bash
sudo systemctl daemon-reload
```

#### 3. Enable the service to start on boot:
```bash
sudo systemctl enable darkflash-dn360-monitor.service
```

#### 4. Start the service immediately:
```bash
sudo systemctl start darkflash-dn360-monitor.service
```

#### 5. Check service status:
```bash
sudo systemctl status darkflash-dn360-monitor.service
```

#### 6. View service logs:
```bash
# View recent logs
sudo journalctl -u darkflash-dn360-monitor.service

# Follow logs in real-time
sudo journalctl -u darkflash-dn360-monitor.service -f

# View logs since last boot
sudo journalctl -u darkflash-dn360-monitor.service -b
```

#### 7. Stop the service:
```bash
sudo systemctl stop darkflash-dn360-monitor.service
```

#### 8. Disable the service from starting on boot:
```bash
sudo systemctl disable darkflash-dn360-monitor.service
```

#### 9. Restart the service (after making code changes):
```bash
sudo systemctl restart darkflash-dn360-monitor.service
```

## Project Structure

- `main.py` - Main program that reads system metrics and sends to USB device
- `protocol.py` - USB packet protocol definition for the display
- `protocol_utils.py` - Display control utilities and helper functions
- `system_monitor.py` - System metrics reading functions (CPU, RAM, temperature)
- `darkflash-dn360-monitor.service` - Systemd service configuration file
- `PROTOCOL.md` - Documentation of the USB protocol

## Display Layout

- **Frequency Display**: Shows CPU frequency in MHz (4 digits)
- **RAM Display**: Shows RAM usage percentage (1-3 digits + %)
- **CPU Display**: Shows CPU usage percentage (1-3 digits + %)
- **Temperature Display**: Shows CPU temperature in Celsius with decimal (X.Y°C format)

## Troubleshooting

### Permission Denied Errors
If you get USB permission errors:
```bash
# Check if device is detected
lsusb | grep 5131

# Add udev rule for the device
sudo bash -c 'echo "SUBSYSTEM==\"usb\", ATTR{idVendor}==\"5131\", ATTR{idProduct}==\"2007\", MODE=\"0666\", GROUP=\"plugdev\"" > /etc/udev/rules.d/99-darkflash-dn360.rules'

# Reload udev rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# Replug the USB device
```

### Service Fails to Start
```bash
# Check detailed error messages
sudo journalctl -u darkflash-dn360-monitor.service -n 50 --no-pager

# Verify Python path and working directory in service file
cat /etc/systemd/system/darkflash-dn360-monitor.service

# Test the program manually first
python main.py
```

### Temperature Not Showing
Some systems require additional sensor packages:
```bash
# Install lm-sensors (Debian/Ubuntu)
sudo apt-get install lm-sensors

# Detect sensors
sudo sensors-detect

# Test reading
sensors
```

## License

MIT License - Feel free to modify and distribute.
