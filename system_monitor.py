"""
System monitoring utilities to read CPU temperature, CPU usage, and RAM usage.
"""

import psutil
import time


def get_cpu_temperature():
    """
    Get CPU temperature in Celsius.

    Returns:
        float: CPU temperature in Celsius, or None if not available

    Note:
        - On Linux, tries to read from sensors (requires psutil with sensor support)
        - Falls back to reading from /sys/class/thermal if psutil doesn't have sensors
        - Returns None if temperature cannot be read
    """
    try:
        # Try using psutil sensors (if available)
        if hasattr(psutil, "sensors_temperatures"):
            temps = psutil.sensors_temperatures()

            # Try common sensor names
            for name in ["coretemp", "k10temp", "cpu_thermal", "bcm2835_thermal"]:
                if name in temps:
                    entries = temps[name]
                    if entries:
                        # Return the first temperature reading (usually package/core 0)
                        return entries[0].current

            # If no known sensor found, try the first available one
            for name, entries in temps.items():
                if entries:
                    return entries[0].current

        # Fallback: Try reading from thermal zone directly (Linux)
        try:
            with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
                temp_millidegrees = int(f.read().strip())
                return temp_millidegrees / 1000.0
        except (FileNotFoundError, PermissionError, ValueError):
            pass

        return None

    except Exception as e:
        print(f"Warning: Could not read CPU temperature: {e}")
        return None


def get_cpu_usage(interval=0.1):
    """
    Get current CPU usage percentage.

    Args:
        interval: Time interval in seconds to measure CPU usage (default 0.1)

    Returns:
        float: CPU usage percentage (0.0 to 100.0)
    """
    try:
        # Get CPU usage over the specified interval
        # interval=None would give instant percentage (less accurate)
        cpu_percent = psutil.cpu_percent(interval=interval)
        return cpu_percent
    except Exception as e:
        print(f"Warning: Could not read CPU usage: {e}")
        return 0.0


def get_ram_usage():
    """
    Get current RAM usage percentage.

    Returns:
        float: RAM usage percentage (0.0 to 100.0)
    """
    try:
        memory = psutil.virtual_memory()
        return memory.percent
    except Exception as e:
        print(f"Warning: Could not read RAM usage: {e}")
        return 0.0


def get_ram_usage_detailed():
    """
    Get detailed RAM usage information.

    Returns:
        dict: Dictionary containing:
            - percent: Usage percentage (0.0 to 100.0)
            - total: Total RAM in bytes
            - available: Available RAM in bytes
            - used: Used RAM in bytes
            - free: Free RAM in bytes
    """
    try:
        memory = psutil.virtual_memory()
        return {
            "percent": memory.percent,
            "total": memory.total,
            "available": memory.available,
            "used": memory.used,
            "free": memory.free,
        }
    except Exception as e:
        print(f"Warning: Could not read RAM usage: {e}")
        return {
            "percent": 0.0,
            "total": 0,
            "available": 0,
            "used": 0,
            "free": 0,
        }


def get_cpu_frequency():
    """
    Get current CPU frequency in MHz.

    Returns:
        float: CPU frequency in MHz, or None if not available
    """
    try:
        freq = psutil.cpu_freq()
        if freq:
            return freq.current  # Returns current frequency in MHz
        return None
    except Exception as e:
        print(f"Warning: Could not read CPU frequency: {e}")
        return None


def get_all_metrics(cpu_interval=0.1):
    """
    Get all system metrics at once.

    Args:
        cpu_interval: Time interval for CPU usage measurement (default 0.1)

    Returns:
        dict: Dictionary containing all metrics:
            - cpu_temp: CPU temperature in Celsius (or None)
            - cpu_usage: CPU usage percentage
            - ram_usage: RAM usage percentage
            - cpu_freq: CPU frequency in MHz (or None)
    """
    return {
        "cpu_temp": get_cpu_temperature(),
        "cpu_usage": get_cpu_usage(interval=cpu_interval),
        "ram_usage": get_ram_usage(),
        "cpu_freq": get_cpu_frequency(),
    }


# Example usage and testing
if __name__ == "__main__":
    print("System Monitor Test")
    print("=" * 60)

    # Test individual functions
    print("\n📊 Individual Metrics:")
    print(
        f"CPU Temperature: {get_cpu_temperature():.1f}°C"
        if get_cpu_temperature()
        else "CPU Temperature: Not available"
    )
    print(f"CPU Usage: {get_cpu_usage():.1f}%")
    print(f"RAM Usage: {get_ram_usage():.1f}%")
    print(
        f"CPU Frequency: {get_cpu_frequency():.0f} MHz"
        if get_cpu_frequency()
        else "CPU Frequency: Not available"
    )

    # Test detailed RAM info
    print("\n💾 Detailed RAM Info:")
    ram_info = get_ram_usage_detailed()
    print(f"  Total: {ram_info['total'] / (1024**3):.2f} GB")
    print(f"  Used: {ram_info['used'] / (1024**3):.2f} GB")
    print(f"  Available: {ram_info['available'] / (1024**3):.2f} GB")
    print(f"  Usage: {ram_info['percent']:.1f}%")

    # Test continuous monitoring
    print("\n🔄 Continuous Monitoring (5 updates, 1 second apart):")
    print("Time | CPU Temp | CPU % | RAM % | CPU MHz")
    print("-" * 60)

    for i in range(5):
        metrics = get_all_metrics()
        temp_str = f"{metrics['cpu_temp']:.1f}°C" if metrics["cpu_temp"] else "N/A"
        freq_str = f"{metrics['cpu_freq']:.0f}" if metrics["cpu_freq"] else "N/A"

        print(
            f"{i + 1:4d} | {temp_str:8s} | "
            f"{metrics['cpu_usage']:5.1f} | "
            f"{metrics['ram_usage']:5.1f} | "
            f"{freq_str:7s}"
        )

        if i < 4:  # Don't sleep after last iteration
            time.sleep(1)

    print("=" * 60)
    print("✅ System Monitor Test Complete!")
