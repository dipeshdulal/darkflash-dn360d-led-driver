from protocol import PROTOCOL

# Seven-segment digit patterns (a-g segments)
DIGIT_PATTERNS = {
    0: ["a", "b", "c", "d", "e", "f"],
    1: ["b", "c"],
    2: ["a", "b", "g", "e", "d"],
    3: ["a", "b", "g", "c", "d"],
    4: ["f", "g", "b", "c"],
    5: ["a", "f", "g", "c", "d"],
    6: ["a", "f", "e", "d", "c", "g"],
    7: ["a", "b", "c"],
    8: ["a", "b", "c", "d", "e", "f", "g"],
    9: ["a", "b", "c", "d", "f", "g"],
}


class DisplayController:
    """Base class for controlling individual displays"""

    def __init__(self, packet_data):
        """
        Initialize with packet data array

        Args:
            packet_data: bytearray or list of 64 bytes
        """
        self.packet_data = packet_data

    def set_bit(self, packet, bit, value=True):
        """Set or clear a specific bit in a packet"""
        if value:
            self.packet_data[packet] |= 1 << bit
        else:
            self.packet_data[packet] &= ~(1 << bit)

    def get_bit(self, packet, bit):
        """Get the value of a specific bit in a packet"""
        return bool(self.packet_data[packet] & (1 << bit))

    def set_segment(self, segment_info, value=True):
        """Set a segment using protocol info dict"""
        self.set_bit(segment_info["packet"], segment_info["bit"], value)

    def clear_all_segments(self, display_type):
        """Clear all segments for a specific display type"""
        config = PROTOCOL[display_type]

        # Clear always_on segments
        for segment_name in config["always_on"]:
            self.set_segment(config[segment_name], False)

        # Clear digit segments
        for key in config:
            if key.startswith("d") and isinstance(config[key], dict):
                for segment in config[key].values():
                    self.set_segment(segment, False)
            elif key == "most_significant_1_digit":
                self.set_segment(config[key], False)
            elif key == "point_d0":
                for segment in config[key].values():
                    self.set_segment(segment, False)


class FrequencyDisplay(DisplayController):
    """Control the frequency display (4 digits + MHz indicator)"""

    def __init__(self, packet_data):
        super().__init__(packet_data)
        self.display_type = "FREQUENCY"
        self.config = PROTOCOL[self.display_type]

    def set_frequency(self, freq_mhz):
        """
        Set frequency display (0-9999 MHz)

        Args:
            freq_mhz: Frequency value in MHz (0-9999)
        """
        # Enable always_on segments
        for segment_name in self.config["always_on"]:
            self.set_segment(self.config[segment_name], True)

        # Convert to 4 digits
        digits = [
            (freq_mhz // 1000) % 10,
            (freq_mhz // 100) % 10,
            (freq_mhz // 10) % 10,
            freq_mhz % 10,
        ]

        # Set each digit
        for i, digit in enumerate(digits):
            self.set_digit(f"d{i}", digit)

    def set_digit(self, digit_name, value):
        """Set a specific digit (d0, d1, point_d0) to a value (0-9)"""
        digit_config = self.config[digit_name]

        # Clear all segments first
        for segment in digit_config.values():
            self.set_segment(segment, False)

        # Set segments for the digit
        if value in DIGIT_PATTERNS:
            for segment_name in DIGIT_PATTERNS[value]:
                if segment_name in digit_config:
                    self.set_segment(digit_config[segment_name], True)

    def clear(self):
        """Clear the frequency display"""
        self.clear_all_segments(self.display_type)


class RAMDisplay(DisplayController):
    """Control the RAM display (2 digits + % symbol)"""

    def __init__(self, packet_data):
        super().__init__(packet_data)
        self.display_type = "RAM"
        self.config = PROTOCOL[self.display_type]

    def set_ram_percentage(self, percentage):
        """
        Set RAM percentage (0-100%)

        Args:
            percentage: RAM usage percentage (0-100)
        """
        percentage = max(0, min(100, percentage))

        # Enable always_on segments
        for segment_name in self.config["always_on"]:
            self.set_segment(self.config[segment_name], True)

        # Handle 100% case
        if percentage == 100:
            self.set_segment(self.config["most_significant_1_digit"], True)
            self.set_digit("d1", 0)
            self.set_digit("d0", 0)
        else:
            self.set_segment(self.config["most_significant_1_digit"], False)
            tens = (percentage // 10) % 10
            ones = percentage % 10

            # Only display tens digit if it's not zero
            if tens > 0:
                self.set_digit("d1", tens)
            else:
                # Clear the tens digit
                for segment in self.config["d1"].values():
                    self.set_segment(segment, False)

            self.set_digit("d0", ones)

    def set_digit(self, digit_name, value):
        """Set a specific digit (d0, d1) to a value (0-9)"""
        digit_config = self.config[digit_name]

        # Clear all segments first
        for segment in digit_config.values():
            self.set_segment(segment, False)

        # Set segments for the digit
        if value in DIGIT_PATTERNS:
            for segment_name in DIGIT_PATTERNS[value]:
                if segment_name in digit_config:
                    self.set_segment(digit_config[segment_name], True)

    def clear(self):
        """Clear the RAM display"""
        self.clear_all_segments(self.display_type)


class CPUDisplay(DisplayController):
    """Control the CPU display (2 digits + % symbol)"""

    def __init__(self, packet_data):
        super().__init__(packet_data)
        self.display_type = "CPU"
        self.config = PROTOCOL[self.display_type]

    def set_cpu_percentage(self, percentage):
        """
        Set CPU percentage (0-100%)

        Args:
            percentage: CPU usage percentage (0-100)
        """
        percentage = max(0, min(100, percentage))

        # Enable always_on segments
        for segment_name in self.config["always_on"]:
            self.set_segment(self.config[segment_name], True)

        # Handle 100% case
        if percentage == 100:
            self.set_segment(self.config["most_significant_1_digit"], True)
            self.set_digit("d1", 0)
            self.set_digit("d0", 0)
        else:
            self.set_segment(self.config["most_significant_1_digit"], False)
            tens = (percentage // 10) % 10
            ones = percentage % 10

            # Only display tens digit if it's not zero
            if tens > 0:
                self.set_digit("d1", tens)
            else:
                # Clear the tens digit
                for segment in self.config["d1"].values():
                    self.set_segment(segment, False)

            self.set_digit("d0", ones)

    def set_digit(self, digit_name, value):
        """Set a specific digit (d0, d1) to a value (0-9)"""
        digit_config = self.config[digit_name]

        # Clear all segments first
        for segment in digit_config.values():
            self.set_segment(segment, False)

        # Set segments for the digit
        if value in DIGIT_PATTERNS:
            for segment_name in DIGIT_PATTERNS[value]:
                if segment_name in digit_config:
                    self.set_segment(digit_config[segment_name], True)

    def clear(self):
        """Clear the CPU display"""
        self.clear_all_segments(self.display_type)


class TemperatureDisplay(DisplayController):
    """Control the temperature display (2 digits + °C symbol)"""

    def __init__(self, packet_data):
        super().__init__(packet_data)
        self.display_type = "TEMPERATURE_DISPLAY"
        self.config = PROTOCOL[self.display_type]

    def set_temperature(self, temp_celsius, decimal=None):
        """
        Set temperature display (0-99°C with optional decimal)

        Args:
            temp_celsius: Temperature value in Celsius (0-99)
            decimal: Optional decimal digit (0-9), displays as X.Y
        """
        temp_celsius = max(0, min(99, temp_celsius))

        # Enable always_on segments
        for segment_name in self.config["always_on"]:
            self.set_segment(self.config[segment_name], True)

        # Set decimal point digit if decimal provided
        if decimal is not None and "point_d0" in self.config:
            self.set_digit("point_d0", decimal)
        else:
            # Clear the decimal digit if not provided
            if "point_d0" in self.config:
                for segment in self.config["point_d0"].values():
                    self.set_segment(segment, False)

        # Convert to 2 digits
        tens = (temp_celsius // 10) % 10
        ones = temp_celsius % 10

        # Only display tens digit if it's not zero
        if tens > 0:
            self.set_digit("d1", tens)
        else:
            # Clear the tens digit
            for segment in self.config["d1"].values():
                self.set_segment(segment, False)

        self.set_digit("d0", ones)

    def set_digit(self, digit_name, value):
        """Set a specific digit (d0, d1) to a value (0-9)"""
        digit_config = self.config[digit_name]

        # Clear all segments first
        for segment in digit_config.values():
            self.set_segment(segment, False)

        # Set segments for the digit
        if value in DIGIT_PATTERNS:
            for segment_name in DIGIT_PATTERNS[value]:
                if segment_name in digit_config:
                    self.set_segment(digit_config[segment_name], True)

    def clear(self):
        """Clear the temperature display"""
        self.clear_all_segments(self.display_type)


def create_packet_data():
    """Create a new empty packet data array (64 bytes)"""
    return bytearray(64)


def create_all_displays(packet_data=None):
    """
    Create all display controllers sharing the same packet data

    Args:
        packet_data: Optional existing packet data, creates new if None

    Returns:
        tuple: (packet_data, freq_display, ram_display, cpu_display, temp_display)
    """
    if packet_data is None:
        packet_data = create_packet_data()

    freq_display = FrequencyDisplay(packet_data)
    ram_display = RAMDisplay(packet_data)
    cpu_display = CPUDisplay(packet_data)
    temp_display = TemperatureDisplay(packet_data)

    return packet_data, freq_display, ram_display, cpu_display, temp_display
