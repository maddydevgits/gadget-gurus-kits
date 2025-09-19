/*
 * College Bus Tracking System - ESP32 GPS Tracker
 * 
 * This code runs on ESP32 with GPS module to track bus location
 * and send data to Flask server via WiFi
 * 
 * Hardware Requirements:
 * - ESP32 Development Board
 * - GPS Module (NEO-6M or similar)
 * - WiFi connection
 * 
 * Connections:
 * GPS Module -> ESP32
 * VCC -> 3.3V
 * GND -> GND
 * TX -> GPIO 16 (RX2)
 * RX -> GPIO 17 (TX2)
 */

 #include <WiFi.h>
 #include <HTTPClient.h>
 #include <ArduinoJson.h>
 #include <TinyGPS++.h>
 
// WiFi credentials - Change these to your network
const char* ssid = "ACTFIBERNET";  // Replace with your WiFi name
const char* password = "act12345";  // Replace with your WiFi password

// Server configuration - Change this to your computer's IP address
const char* serverURL = "http://192.168.0.102:5004/api/update_location";  // Replace with your server IP
const int busID = 1; // Change this to match your bus ID in the database

// Mock GPS coordinates (used when GPS signal is unavailable)
const double MOCK_LATITUDE = 16.247791;
const double MOCK_LONGITUDE = 80.4307228;
const bool USE_MOCK_GPS = true; // Set to true to use mock coordinates, false for real GPS only
 
// GPS Configuration
HardwareSerial gpsSerial(2); // Use Serial2 (GPIO 16, 17)
TinyGPSPlus gps;

// GPS Pin Configuration
#define GPS_RX_PIN 16  // GPS TX connects to ESP32 GPIO 16
#define GPS_TX_PIN 17  // GPS RX connects to ESP32 GPIO 17
 
 // Timing variables
 unsigned long lastUpdate = 0;
 const unsigned long updateInterval = 30000; // Update every 30 seconds
 
// Status variables
bool gpsConnected = false;
bool wifiConnected = false;
bool usingMockLocation = false;
int failedAttempts = 0;
const int maxFailedAttempts = 5;
unsigned long gpsTimeoutStart = 0;
const unsigned long GPS_TIMEOUT = 60000; // 60 seconds timeout for GPS signal
 
void setup() {
  Serial.begin(115200);
  delay(1000); // Give time for serial to initialize
  
  Serial.println("\n=====================================");
  Serial.println("College Bus Tracking System - ESP32");
  Serial.println("=====================================");
  Serial.println("Initializing...");
  
  // Initialize GPS Serial with proper pins
  gpsSerial.begin(9600, SERIAL_8N1, GPS_RX_PIN, GPS_TX_PIN);
  Serial.println("GPS Serial initialized on pins 16 (RX) and 17 (TX)");
  
  // Initialize WiFi
  initWiFi();
  
  // Initialize GPS
  initGPS();
  
  // Start GPS timeout timer
  gpsTimeoutStart = millis();
  
  Serial.println("System initialized successfully!");
  Serial.println("=====================================\n");
}
 
void loop() {
  // Check WiFi connection
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi disconnected. Attempting to reconnect...");
    initWiFi();
    delay(5000);
    return;
  }
  
  // Read GPS data
  while (gpsSerial.available() > 0) {
    if (gps.encode(gpsSerial.read())) {
      if (gps.location.isValid()) {
        gpsConnected = true;
        usingMockLocation = false;
        gpsTimeoutStart = millis(); // Reset timeout timer
        
        // Check if it's time to send update
        if (millis() - lastUpdate >= updateInterval) {
          sendLocationUpdate();
          lastUpdate = millis();
        }
      }
    }
  }
  
  // Check GPS timeout and switch to mock location if enabled
  if (!gpsConnected && USE_MOCK_GPS && (millis() - gpsTimeoutStart >= GPS_TIMEOUT)) {
    if (!usingMockLocation) {
      Serial.println("GPS timeout reached. Switching to mock location...");
      Serial.print("Mock coordinates: ");
      Serial.print(MOCK_LATITUDE, 6);
      Serial.print(", ");
      Serial.println(MOCK_LONGITUDE, 6);
      usingMockLocation = true;
    }
    
    // Send mock location updates
    if (millis() - lastUpdate >= updateInterval) {
      sendLocationUpdate();
      lastUpdate = millis();
    }
  }
  
  // If GPS is not connected and not using mock, try to reconnect
  if (!gpsConnected && !usingMockLocation && millis() % 10000 < 100) {
    Serial.println("GPS not connected. Checking...");
    initGPS();
  }
  
  // Print status every 60 seconds
  if (millis() % 60000 < 100) {
    printStatus();
  }
  
  delay(100);
}
 
void initWiFi() {
  // Check if credentials are set
  if (strcmp(ssid, "YOUR_WIFI_SSID") == 0) {
    Serial.println("ERROR: WiFi credentials not configured!");
    Serial.println("Please update ssid and password in the code");
    return;
  }
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    wifiConnected = true;
    Serial.println();
    Serial.println("WiFi connected successfully!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
    Serial.print("Signal strength: ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
  } else {
    wifiConnected = false;
    Serial.println();
    Serial.println("WiFi connection failed!");
    Serial.println("Please check your WiFi credentials and network");
  }
}
 
void initGPS() {
  Serial.println("Initializing GPS...");
  Serial.println("Waiting for GPS signal (this may take up to 30 seconds)...");
  
  // Wait for GPS to start
  unsigned long startTime = millis();
  int gpsDataCount = 0;
  
  while (millis() - startTime < 30000) { // Wait up to 30 seconds
    while (gpsSerial.available() > 0) {
      char c = gpsSerial.read();
      if (gps.encode(c)) {
        gpsDataCount++;
        
        // Print progress every 100 GPS sentences
        if (gpsDataCount % 100 == 0) {
          Serial.print("GPS data received: ");
          Serial.print(gpsDataCount);
          Serial.print(" sentences, Satellites: ");
          Serial.println(gps.satellites.value());
        }
        
        if (gps.location.isValid()) {
          gpsConnected = true;
          Serial.println("GPS initialized successfully!");
          Serial.print("Location: ");
          Serial.print(gps.location.lat(), 6);
          Serial.print(", ");
          Serial.println(gps.location.lng(), 6);
          Serial.print("Satellites: ");
          Serial.println(gps.satellites.value());
          return;
        }
      }
    }
    delay(100);
  }
  
  Serial.println("GPS initialization timeout!");
  Serial.println("Make sure GPS module is connected properly:");
  Serial.println("- VCC to 3.3V");
  Serial.println("- GND to GND");
  Serial.println("- TX to GPIO 16");
  Serial.println("- RX to GPIO 17");
  gpsConnected = false;
}
 
void sendLocationUpdate() {
  if (!wifiConnected) {
    Serial.println("Cannot send update: WiFi not connected");
    return;
  }
  
  if (!gpsConnected && !usingMockLocation) {
    Serial.println("Cannot send update: GPS not connected and mock location disabled");
    return;
  }
  
  // Check if server URL is configured
  if (strstr(serverURL, "192.168.1.100") != NULL) {
    Serial.println("ERROR: Server URL not configured!");
    Serial.println("Please update serverURL with your computer's IP address");
    return;
  }
  
  // Create JSON payload
  DynamicJsonDocument doc(1024);
  doc["bus_id"] = busID;
  
  // Use real GPS coordinates or mock coordinates
  if (gpsConnected) {
    doc["latitude"] = gps.location.lat();
    doc["longitude"] = gps.location.lng();
    doc["speed"] = gps.speed.kmph();
    doc["source"] = "gps";
  } else {
    doc["latitude"] = MOCK_LATITUDE;
    doc["longitude"] = MOCK_LONGITUDE;
    doc["speed"] = 0.0; // Mock speed
    doc["source"] = "mock";
  }
  
  doc["timestamp"] = millis();
  
  String jsonString;
  serializeJson(doc, jsonString);
  
  Serial.println("Sending location update...");
  Serial.println("Server: " + String(serverURL));
  Serial.println("Payload: " + jsonString);
  
  HTTPClient http;
  http.setTimeout(10000); // 10 second timeout
  
  if (!http.begin(serverURL)) {
    Serial.println("Failed to connect to server!");
    failedAttempts++;
    return;
  }
  
  http.addHeader("Content-Type", "application/json");
  http.addHeader("User-Agent", "ESP32-BusTracker/1.0");
  
  int httpResponseCode = http.POST(jsonString);
  
  if (httpResponseCode > 0) {
    String response = http.getString();
    Serial.println("HTTP Response Code: " + String(httpResponseCode));
    Serial.println("Response: " + response);
    
    if (httpResponseCode == 200) {
      failedAttempts = 0;
      Serial.println("Location update sent successfully!");
    } else {
      failedAttempts++;
      Serial.println("Server error: " + String(httpResponseCode));
    }
  } else {
    failedAttempts++;
    Serial.println("HTTP Error: " + String(httpResponseCode));
    Serial.println("Check if server is running and accessible");
  }
  
  http.end();
  
  // If too many failed attempts, reset WiFi
  if (failedAttempts >= maxFailedAttempts) {
    Serial.println("Too many failed attempts. Resetting WiFi...");
    WiFi.disconnect();
    delay(1000);
    initWiFi();
    failedAttempts = 0;
  }
}
 
void printStatus() {
  Serial.println("\n=== System Status ===");
  Serial.println("WiFi: " + String(wifiConnected ? "Connected" : "Disconnected"));
  Serial.println("GPS: " + String(gpsConnected ? "Connected" : "Disconnected"));
  
  if (gpsConnected) {
    Serial.print("Location (GPS): ");
    Serial.print(gps.location.lat(), 6);
    Serial.print(", ");
    Serial.println(gps.location.lng(), 6);
    Serial.println("Speed: " + String(gps.speed.kmph()) + " km/h");
    Serial.println("Satellites: " + String(gps.satellites.value()));
  } else if (usingMockLocation) {
    Serial.print("Location (Mock): ");
    Serial.print(MOCK_LATITUDE, 6);
    Serial.print(", ");
    Serial.println(MOCK_LONGITUDE, 6);
    Serial.println("Speed: 0.0 km/h (mock)");
    Serial.println("GPS Timeout: " + String((millis() - gpsTimeoutStart) / 1000) + " seconds");
  } else {
    Serial.println("Location: No GPS signal, mock disabled");
    Serial.println("GPS Timeout: " + String((millis() - gpsTimeoutStart) / 1000) + " seconds");
  }
  
  Serial.println("Mock GPS: " + String(USE_MOCK_GPS ? "Enabled" : "Disabled"));
  Serial.println("Uptime: " + String(millis() / 1000) + " seconds");
  Serial.println("Failed attempts: " + String(failedAttempts));
  Serial.println("===================\n");
}
 
 // Additional utility functions
 void printGPSInfo() {
   Serial.println("\n=== GPS Information ===");
   Serial.println("Date: " + String(gps.date.day()) + "/" + String(gps.date.month()) + "/" + String(gps.date.year()));
   Serial.println("Time: " + String(gps.time.hour()) + ":" + String(gps.time.minute()) + ":" + String(gps.time.second()));
   Serial.println("Location: " + String(gps.location.lat(), 6) + ", " + String(gps.location.lng(), 6));
   Serial.println("Altitude: " + String(gps.altitude.meters()) + " meters");
   Serial.println("Speed: " + String(gps.speed.kmph()) + " km/h");
   Serial.println("Course: " + String(gps.course.deg()) + " degrees");
   Serial.println("Satellites: " + String(gps.satellites.value()));
   Serial.println("=====================\n");
 }
 