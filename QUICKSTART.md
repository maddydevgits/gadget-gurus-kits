# Quick Start Guide

Get your College Bus Tracking System up and running in minutes!

## 🚀 Quick Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Sample Data
```bash
python setup.py
```

### 3. Run the Application
```bash
python app.py
```

### 4. Access the System
Open your browser and go to: `http://localhost:5000`

## 🔑 Default Login Credentials

After running `setup.py`, you can login with:

- **Admin**: `admin` / `admin123`
- **Parent**: `parent1` / `parent123`  
- **Driver**: `driver1` / `driver123`

## 📱 Test the System

### As a Parent:
1. Login with parent credentials
2. View your child's bus information
3. See real-time location (if ESP32 is connected)

### As an Admin:
1. Login with admin credentials
2. View all buses and students
3. Monitor attendance records

### As a Driver:
1. Login with driver credentials
2. Use face recognition for attendance
3. Monitor students on your bus

## 🔧 ESP32 Setup (Optional)

To test GPS tracking:

1. **Hardware Setup**:
   - Connect GPS module to ESP32 (see `esp32_code/README.md`)
   - Connect ESP32 to WiFi

2. **Code Configuration**:
   - Open `esp32_code/bus_tracker.ino` in Arduino IDE
   - Update WiFi credentials
   - Set server URL to your computer's IP
   - Upload to ESP32

3. **Test Tracking**:
   - ESP32 will send location data every 30 seconds
   - Check parent dashboard for real-time updates

## 🎯 Key Features to Test

- ✅ **User Registration & Login**
- ✅ **Real-time Bus Tracking** (with ESP32)
- ✅ **Face Recognition Attendance**
- ✅ **Parent Dashboard**
- ✅ **Admin Management**
- ✅ **Driver Interface**

## 🐛 Troubleshooting

### Common Issues:

1. **Port 5000 already in use**:
   ```bash
   # Kill process using port 5000
   lsof -ti:5000 | xargs kill -9
   ```

2. **Face recognition not working**:
   - Ensure good lighting
   - Use clear, front-facing photos
   - Check camera permissions

3. **ESP32 not connecting**:
   - Verify WiFi credentials
   - Check server IP address
   - Ensure ESP32 and server are on same network

## 📚 Next Steps

1. **Customize**: Update bus information and routes
2. **Add Students**: Register real students and parents
3. **Deploy**: Set up production server
4. **Scale**: Add more buses and routes

## 🆘 Need Help?

- Check the main `README.md` for detailed documentation
- Review `esp32_code/README.md` for hardware setup
- Create an issue if you encounter problems

---

**Ready to track buses? Start with `python setup.py` and `python app.py`!** 🚌
