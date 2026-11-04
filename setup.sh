#!/bin/bash

# USB System Monitor Display - Setup Script
# This script automates the installation and configuration of the USB monitor service

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="darkflash-dn360-monitor"
SERVICE_NAME="darkflash-dn360-monitor.service"

# Print functions
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_header() {
    echo ""
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}═══════════════════════════════════════════════════════${NC}"
    echo ""
}

# Check if running as root
check_root() {
    if [ "$EUID" -eq 0 ]; then
        print_error "Please do NOT run this script as root or with sudo!"
        print_info "The script will ask for sudo password when needed."
        exit 1
    fi
}

# Check if required commands exist
check_dependencies() {
    print_header "Checking Dependencies"
    
    local missing_deps=()
    
    # Check for uv
    if ! command -v uv &> /dev/null; then
        print_warning "uv not found. It will be installed."
        missing_deps+=("uv")
    else
        print_success "uv is installed"
    fi
    
    # Check for Python 3
    if ! command -v python3 &> /dev/null; then
        print_error "python3 not found. Please install Python 3.13+ first."
        exit 1
    else
        print_success "python3 is installed ($(python3 --version))"
    fi
    
    # Check for systemctl
    if ! command -v systemctl &> /dev/null; then
        print_error "systemctl not found. This script requires systemd."
        exit 1
    else
        print_success "systemctl is available"
    fi
    
    return 0
}

# Install uv if missing
install_uv() {
    if ! command -v uv &> /dev/null; then
        print_header "Installing uv Package Manager"
        print_info "Installing uv..."
        curl -LsSf https://astral.sh/uv/install.sh | sh
        
        # Source the profile to get uv in PATH
        export PATH="$HOME/.cargo/bin:$PATH"
        
        if command -v uv &> /dev/null; then
            print_success "uv installed successfully"
        else
            print_error "Failed to install uv. Please install manually."
            exit 1
        fi
    fi
}

# Install Python dependencies
install_python_deps() {
    print_header "Installing Python Dependencies"
    
    cd "$SCRIPT_DIR"
    
    print_info "Running uv sync..."
    uv sync
    
    print_success "Python dependencies installed"
}

# Check and add user to plugdev group
setup_usb_permissions() {
    print_header "Setting Up USB Permissions"
    
    # Check if plugdev group exists
    if ! getent group plugdev > /dev/null; then
        print_info "Creating plugdev group..."
        sudo groupadd plugdev
    fi
    
    # Check if user is in plugdev group
    if groups | grep -q plugdev; then
        print_success "User is already in plugdev group"
    else
        print_info "Adding user to plugdev group..."
        sudo usermod -a -G plugdev "$USER"
        print_warning "You need to log out and log back in for group changes to take effect!"
    fi
    
    # Create udev rule
    print_info "Creating udev rule for USB device..."
    sudo bash -c 'cat > /etc/udev/rules.d/99-darkflash-dn360.rules <<EOF
# Darkflash DN360 AIO Cooler LED Display (MSR-101U)
SUBSYSTEM=="usb", ATTR{idVendor}=="5131", ATTR{idProduct}=="2007", MODE="0660", GROUP="plugdev"
EOF'
    
    # Reload udev rules
    print_info "Reloading udev rules..."
    sudo udevadm control --reload-rules
    sudo udevadm trigger
    
    print_success "USB permissions configured"
}

# Install systemd service
install_service() {
    print_header "Installing Systemd Service"
    
    # Generate service file with correct paths
    print_info "Generating service file with correct paths..."
    
    # Find uv path
    local uv_path=$(which uv)
    if [ -z "$uv_path" ]; then
        print_error "uv not found in PATH"
        exit 1
    fi
    print_info "Using uv at: $uv_path"
    
    local temp_service="/tmp/$SERVICE_NAME.$$"
    
    cat > "$temp_service" <<EOF
[Unit]
Description=Darkflash DN360 AIO Cooler LED Display Monitor
After=network.target
Wants=network.target

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$SCRIPT_DIR
ExecStart=$uv_path run main.py

# Restart policy
Restart=always
RestartSec=10

# Logging
StandardOutput=journal
StandardError=journal
SyslogIdentifier=darkflash-dn360

# Security and resource limits
Nice=0
# Allow access to USB devices
SupplementaryGroups=plugdev

[Install]
WantedBy=multi-user.target
EOF
    
    # Copy service file
    print_info "Installing service file to /etc/systemd/system/..."
    sudo cp "$temp_service" "/etc/systemd/system/$SERVICE_NAME"
    rm -f "$temp_service"
    
    # Reload systemd
    print_info "Reloading systemd daemon..."
    sudo systemctl daemon-reload
    
    print_success "Service installed with WorkingDirectory=$SCRIPT_DIR"
}

# Enable and start service
enable_service() {
    print_header "Enabling Service"
    
    print_info "Enabling $SERVICE_NAME to start on boot..."
    sudo systemctl enable "$SERVICE_NAME"
    
    print_success "Service enabled"
}

# Start service
start_service() {
    print_header "Starting Service"
    
    print_info "Starting $SERVICE_NAME..."
    sudo systemctl start "$SERVICE_NAME"
    
    sleep 2
    
    # Check status
    if sudo systemctl is-active --quiet "$SERVICE_NAME"; then
        print_success "Service is running"
    else
        print_error "Service failed to start"
        print_info "Check logs with: sudo journalctl -u $SERVICE_NAME -n 50"
        return 1
    fi
}

# Show service status
show_status() {
    print_header "Service Status"
    
    sudo systemctl status "$SERVICE_NAME" --no-pager || true
    
    echo ""
    print_info "Recent logs:"
    sudo journalctl -u "$SERVICE_NAME" -n 10 --no-pager || true
}

# Detect USB device
check_usb_device() {
    print_header "Checking USB Device"
    
    if lsusb | grep -q "5131:2007"; then
        print_success "USB device detected (VID:5131, PID:2007)"
        lsusb | grep "5131:2007"
    else
        print_warning "USB device NOT detected"
        print_info "Please ensure the device is plugged in"
        print_info "Expected: VID:5131, PID:2007"
    fi
}

# Print helpful commands
print_usage_info() {
    print_header "Useful Commands"
    
    echo -e "${GREEN}View service status:${NC}"
    echo "  sudo systemctl status $SERVICE_NAME"
    echo ""
    
    echo -e "${GREEN}View live logs:${NC}"
    echo "  sudo journalctl -u $SERVICE_NAME -f"
    echo ""
    
    echo -e "${GREEN}Stop service:${NC}"
    echo "  sudo systemctl stop $SERVICE_NAME"
    echo ""
    
    echo -e "${GREEN}Start service:${NC}"
    echo "  sudo systemctl start $SERVICE_NAME"
    echo ""
    
    echo -e "${GREEN}Restart service:${NC}"
    echo "  sudo systemctl restart $SERVICE_NAME"
    echo ""
    
    echo -e "${GREEN}Disable service:${NC}"
    echo "  sudo systemctl disable $SERVICE_NAME"
    echo ""
    
    echo -e "${GREEN}Run manually (for testing):${NC}"
    echo "  python main.py"
    echo ""
}

# Main installation function
main() {
    clear
    
    print_header "Darkflash DN360 AIO Cooler Display - Setup Script"
    
    print_info "This script will:"
    echo "  1. Check and install dependencies"
    echo "  2. Install Python packages"
    echo "  3. Configure USB permissions"
    echo "  4. Install and enable systemd service"
    echo "  5. Start the monitoring service"
    echo ""
    
    read -p "Continue with setup? (y/N) " -n 1 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_warning "Setup cancelled"
        exit 0
    fi
    
    # Run setup steps
    check_root
    check_dependencies
    install_uv
    install_python_deps
    setup_usb_permissions
    check_usb_device
    install_service
    enable_service
    start_service
    
    # Show results
    show_status
    print_usage_info
    
    print_header "Setup Complete!"
    print_success "Darkflash DN360 Monitor is now installed and running!"
    
    if ! groups | grep -q plugdev; then
        echo ""
        print_warning "IMPORTANT: You need to log out and log back in for USB permissions to take effect!"
        print_info "After logging back in, restart the service with:"
        echo "  sudo systemctl restart $SERVICE_NAME"
    fi
}

# Handle script arguments
case "${1:-}" in
    --uninstall)
        print_header "Uninstalling Darkflash DN360 Monitor"
        
        print_info "Stopping service..."
        sudo systemctl stop "$SERVICE_NAME" 2>/dev/null || true
        
        print_info "Disabling service..."
        sudo systemctl disable "$SERVICE_NAME" 2>/dev/null || true
        
        print_info "Removing service file..."
        sudo rm -f "/etc/systemd/system/$SERVICE_NAME"
        
        print_info "Reloading systemd..."
        sudo systemctl daemon-reload
        
        print_info "Removing udev rule..."
        sudo rm -f /etc/udev/rules.d/99-darkflash-dn360.rules
        sudo udevadm control --reload-rules
        
        print_success "Uninstall complete!"
        ;;
    
    --status)
        show_status
        ;;
    
    --restart)
        print_info "Restarting service..."
        sudo systemctl restart "$SERVICE_NAME"
        sleep 2
        show_status
        ;;
    
    --logs)
        print_info "Showing live logs (Ctrl+C to exit)..."
        sudo journalctl -u "$SERVICE_NAME" -f
        ;;
    
    --help|-h)
        echo "Darkflash DN360 AIO Cooler Display - Setup Script"
        echo ""
        echo "Usage: $0 [OPTION]"
        echo ""
        echo "Options:"
        echo "  (no option)      Run full setup and installation"
        echo "  --uninstall      Remove the service and configuration"
        echo "  --status         Show service status"
        echo "  --restart        Restart the service"
        echo "  --logs           Show live service logs"
        echo "  --help, -h       Show this help message"
        echo ""
        ;;
    
    *)
        main
        ;;
esac
