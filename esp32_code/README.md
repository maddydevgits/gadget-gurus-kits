# ESP32 Bus Tracking System

This directory contains the Arduino code for the ESP32-based GPS tracking device that will be installed on college buses.

## Hardware Requirements

- ESP32 Development Board (ESP32-WROOM-32 or similar)
- GPS Module (NEO-6M or similar)
- WiFi connection
- Power supply (12V to 5V converter for bus power)

## Wiring Diagram

```
GPS Module -> ESP32
VCC -> 3.3V
GND -> GND
TX -> GPIO 16 (RX2)
RX -> GPIO 17 (TX2)
```

## Installation Instructions

1. **Install Arduino IDE** with ESP32 support:
   - Download Arduino IDE from https://www.arduino.cc/en/software
   - Install ESP32 board package:
     - Go to File -> Preferences
     - Add this URL to Additional Board Manager URLs:
       `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
     - Go to Tools -> Board -> Boards Manager
     - Search for "ESP32" and install "esp32 by Espressif Systems"

2. **Install Required Libraries**:
   - TinyGPS++: Go to Tools -> Manage Libraries, search for "TinyGPSPlus"
   - ArduinoJson: Search for "ArduinoJson" by Benoit Blanchon

3. **Configure the Code**:
   - Open `bus_tracker.ino` in Arduino IDE
   - Update WiFi credentials:
     ```cpp
     const char* ssid = "YOUR_WIFI_SSID";
     const char* password = "YOUR_WIFI_PASSWORD";
     ```
   - Update server URL:
     ```cpp
     const char* serverURL = "http://YOUR_SERVER_IP:5000/api/update_location";
     ```
   - Set the correct bus ID:
     ```cpp
     const int busID = 1; // Change this to match your bus ID
     ```

4. **Upload the Code**:
   - Connect ESP32 to computer via USB
   - Select the correct board: Tools -> Board -> ESP32 Arduino -> ESP32 Dev Module
   - Select the correct port: Tools -> Port -> (your ESP32 port)
   - Click Upload button

## Features

- **Real-time GPS Tracking**: Sends location data every 30 seconds
- **WiFi Connectivity**: Automatically reconnects if connection is lost
- **Error Handling**: Robust error handling with automatic retry
- **Status Monitoring**: Serial output for debugging and monitoring
- **Power Efficient**: Optimized for continuous operation

## Configuration Options

### Update Interval
Change how often location data is sent:
```cpp
const unsigned long updateInterval = 30000; // 30 seconds
```

### GPS Pins
If you need to use different pins for GPS:
```cpp
SoftwareSerial gpsSerial(16, 17); // RX, TX pins
```

### Retry Logic
Adjust retry behavior:
```cpp
const int maxFailedAttempts = 5; // Max failed attempts before WiFi reset
```

## Troubleshooting

### GPS Not Working
- Check wiring connections
- Ensure GPS module has clear sky view
- Wait up to 10 minutes for first GPS fix
- Check serial output for GPS status

### WiFi Connection Issues
- Verify WiFi credentials
- Check signal strength
- Ensure server is running and accessible
- Check firewall settings

### Server Communication Errors
- Verify server URL and port
- Check if Flask server is running
- Ensure ESP32 and server are on same network
- Check server logs for errors

## Monitoring

The ESP32 outputs status information to the serial monitor:
- WiFi connection status
- GPS connection status
- Location coordinates
- Speed and satellite count
- HTTP response codes
- Error messages

## Power Requirements

- ESP32: 3.3V, ~240mA during operation
- GPS Module: 3.3V, ~20mA
- Total: ~260mA at 3.3V

For bus installation, use a 12V to 5V converter, then a 5V to 3.3V regulator.

## Security Considerations

- Change default WiFi credentials
- Use HTTPS if possible (requires certificate handling)
- Consider adding authentication tokens
- Implement data encryption for sensitive applications

## Future Enhancements

- Add accelerometer for motion detection
- Implement sleep mode for power saving
- Add SD card logging for offline data
- Include temperature sensor for bus monitoring
- Add panic button functionality
