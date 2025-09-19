# ESP32 Bus Tracker Setup Guide

## 🚨 IMPORTANT: Configuration Required Before Upload

The ESP32 will reset if you don't configure these settings first:

### 1. WiFi Configuration
```cpp
const char* ssid = "YOUR_WIFI_SSID";  // Replace with your WiFi name
const char* password = "YOUR_WIFI_PASSWORD";  // Replace with your WiFi password
```

**Example:**
```cpp
const char* ssid = "MyHomeWiFi";
const char* password = "mypassword123";
```

### 2. Server Configuration
```cpp
const char* serverURL = "http://192.168.1.100:5004/api/update_location";
```

**To find your computer's IP address:**
- **Windows**: Open Command Prompt, type `ipconfig`
- **Mac/Linux**: Open Terminal, type `ifconfig` or `ip addr`

**Example:**
```cpp
const char* serverURL = "http://192.168.1.105:5004/api/update_location";
```

### 3. Bus ID Configuration
```cpp
const int busID = 1; // Change this to match your bus ID in the database
```

### 4. Mock GPS Configuration (Optional)
```cpp
const double MOCK_LATITUDE = 16.247791;
const double MOCK_LONGITUDE = 80.4307228;
const bool USE_MOCK_GPS = true; // Set to true to use mock coordinates when GPS fails
```

**Mock GPS Features:**
- **Fallback Location**: Uses mock coordinates when GPS signal is unavailable
- **Timeout**: Switches to mock after 60 seconds of no GPS signal
- **Testing**: Perfect for indoor testing without GPS signal
- **Reliability**: Ensures system works even without GPS hardware

## 🔧 Hardware Connections

### ESP32 to GPS Module (NEO-6M)
```
GPS Module    ESP32
VCC    →      3.3V
GND    →      GND
TX     →      GPIO 16
RX     →      GPIO 17
```

## 📋 Step-by-Step Setup

### Step 1: Install Required Libraries
1. Open Arduino IDE
2. Go to **Tools → Manage Libraries**
3. Install these libraries:
   - **WiFi** (by Arduino)
   - **HTTPClient** (by Arduino)
   - **ArduinoJson** (by Benoit Blanchon)
   - **TinyGPSPlus** (by Mikal Hart)

### Step 2: Configure the Code
1. Open `bus_tracker.ino`
2. Update WiFi credentials (lines 26-27)
3. Update server URL (line 30)
4. Update bus ID if needed (line 31)

### Step 3: Upload the Code
1. Select your ESP32 board: **Tools → Board → ESP32 Dev Module**
2. Select the correct port: **Tools → Port → COM3** (or your port)
3. Click **Upload**

### Step 4: Monitor Serial Output
1. Open **Tools → Serial Monitor**
2. Set baud rate to **115200**
3. Watch for initialization messages

## 🔍 Troubleshooting

### ESP32 Keeps Resetting
**Causes:**
- WiFi credentials not configured
- Server URL not configured
- GPS module not connected properly
- Power supply issues

**Solutions:**
1. **Check WiFi credentials** - Make sure they match your network exactly
2. **Check server URL** - Ensure your Flask server is running and accessible
3. **Check GPS connections** - Verify all wires are connected properly
4. **Check power supply** - Use a stable 5V power supply

### WiFi Connection Failed
**Solutions:**
1. Double-check WiFi name and password
2. Ensure WiFi network is 2.4GHz (ESP32 doesn't support 5GHz)
3. Check WiFi signal strength
4. Try moving closer to the router

### GPS Not Working
**Solutions:**
1. Check GPS module connections
2. Ensure GPS module is powered (LED should blink)
3. Wait longer for GPS fix (can take 30+ seconds)
4. Try outdoors for better GPS signal

### Server Connection Failed
**Solutions:**
1. Make sure Flask server is running
2. Check if IP address is correct
3. Ensure both devices are on same network
4. Check firewall settings

## 📊 Expected Serial Output

### Successful Initialization (with GPS):
```
=====================================
College Bus Tracking System - ESP32
=====================================
Initializing...
GPS Serial initialized on pins 16 (RX) and 17 (TX)
Connecting to WiFi: MyHomeWiFi
WiFi connected successfully!
IP address: 192.168.1.150
Signal strength: -45 dBm
Initializing GPS...
Waiting for GPS signal (this may take up to 30 seconds)...
GPS data received: 100 sentences, Satellites: 8
GPS initialized successfully!
Location: 12.345678, 98.765432
Satellites: 8
System initialized successfully!
=====================================
```

### Successful Initialization (with Mock GPS):
```
=====================================
College Bus Tracking System - ESP32
=====================================
Initializing...
GPS Serial initialized on pins 16 (RX) and 17 (TX)
Connecting to WiFi: MyHomeWiFi
WiFi connected successfully!
IP address: 192.168.1.150
Signal strength: -45 dBm
Initializing GPS...
Waiting for GPS signal (this may take up to 30 seconds)...
GPS initialization timeout!
Make sure GPS module is connected properly:
- VCC to 3.3V
- GND to GND
- TX to GPIO 16
- RX to GPIO 17
System initialized successfully!
=====================================

GPS timeout reached. Switching to mock location...
Mock coordinates: 16.247791, 80.4307228
```

### Status Output (with Mock GPS):
```
=== System Status ===
WiFi: Connected
GPS: Disconnected
Location (Mock): 16.247791, 80.4307228
Speed: 0.0 km/h (mock)
GPS Timeout: 65 seconds
Mock GPS: Enabled
Uptime: 120 seconds
Failed attempts: 0
===================
```

### Error Messages:
```
ERROR: WiFi credentials not configured!
Please update ssid and password in the code

ERROR: Server URL not configured!
Please update serverURL with your computer's IP address

GPS initialization timeout!
Make sure GPS module is connected properly:
- VCC to 3.3V
- GND to GND
- TX to GPIO 16
- RX to GPIO 17
```

## 🚀 Testing the System

1. **Upload the code** with proper configuration
2. **Open Serial Monitor** to watch initialization
3. **Start your Flask server** on your computer
4. **Check the web interface** to see location updates
5. **Move the GPS module** to test real-time tracking

## 📱 Monitoring

The ESP32 will:
- Send location updates every 30 seconds
- Print status every 60 seconds
- Automatically reconnect if WiFi drops
- Reset WiFi after 5 failed attempts

## 🔧 Advanced Configuration

### Change Update Interval
```cpp
const unsigned long updateInterval = 30000; // 30 seconds
```

### Change Failed Attempt Limit
```cpp
const int maxFailedAttempts = 5;
```

### Add More Debug Information
Uncomment the `printGPSInfo()` function call in the loop for detailed GPS data.

## 📞 Support

If you're still having issues:
1. Check the Serial Monitor output
2. Verify all connections
3. Test with a simple WiFi connection first
4. Ensure your Flask server is running and accessible
