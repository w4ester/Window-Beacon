#!/bin/bash
# Window-Beacon Raspberry Pi Setup
# Run on a fresh Raspberry Pi OS installation.

echo "========================================"
echo "  Window-Beacon Pi Setup"
echo "========================================"
echo

# Update system
echo "Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Python 3 and pip
echo "Installing Python 3 and pip..."
sudo apt-get install -y python3 python3-pip python3-venv

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install flask==1.1.2
pip install twilio==6.26.0
pip install apscheduler==3.6.3
pip install pyserial==3.4

# Add user to dialout group for serial access
echo "Adding user to dialout group (for CPX serial)..."
sudo usermod -a -G dialout $USER

# Disable USB autosuspend (prevents serial disconnects)
echo "Disabling USB autosuspend..."
echo -1 | sudo tee /sys/bus/usb/devices/*/power/autosuspend > /dev/null 2>&1

echo
echo "========================================"
echo "  Setup complete!"
echo "========================================"
echo
echo "  Next steps:"
echo "  1. Set Twilio environment variables:"
echo "     export TWILIO_ACCOUNT_SID=your_sid_here"
echo "     export TWILIO_AUTH_TOKEN=your_token_here"
echo "     export TWILIO_PHONE_NUMBER=+1234567890"
echo
echo "  2. Add these to ~/.bashrc for persistence"
echo
echo "  3. Set up port forwarding on your router:"
echo "     Forward external port 5000 -> $(hostname -I | awk '{print $1}'):5000"
echo
echo "  4. Start the server:"
echo "     source venv/bin/activate"
echo "     python server/app.py"
echo
echo "  5. Connect CPX beacon(s) via USB"
echo
echo "  NOTE: You may need to log out and back in"
echo "  for the dialout group change to take effect."
echo
