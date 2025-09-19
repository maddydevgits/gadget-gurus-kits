# College Bus Tracking System with Face Recognition

A comprehensive bus tracking system that combines real-time GPS tracking with face recognition-based attendance for college buses. Parents can track their children's buses in real-time, while the system automatically records attendance using advanced face recognition technology.

## 🚌 Features

### Real-time Bus Tracking
- **GPS Integration**: ESP32-based GPS tracking devices on each bus
- **Live Location Updates**: Real-time location data sent every 30 seconds
- **Interactive Maps**: Leaflet.js-powered maps showing bus locations
- **Route History**: Track bus movement patterns and history

### Face Recognition Attendance
- **Automatic Recognition**: Students are automatically recognized when boarding
- **High Accuracy**: Advanced face recognition with confidence scoring
- **Photo Management**: Secure storage of student photos and face encodings
- **Real-time Processing**: Instant attendance recording

### User Management
- **Multi-role System**: Parents, Administrators, and Drivers
- **Secure Authentication**: Flask-Login based authentication
- **Student Registration**: Complete student information management
- **Parent Dashboard**: Dedicated interface for parents to track their children

### Modern Web Interface
- **Responsive Design**: Tailwind CSS for beautiful, mobile-friendly interface
- **Real-time Updates**: Live data updates without page refresh
- **Interactive Dashboards**: Role-specific dashboards with relevant information
- **Status Monitoring**: Real-time system status and alerts

## 🛠️ Technology Stack

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **Flask-Login**: User authentication
- **OpenCV**: Computer vision library
- **face-recognition**: Face recognition library

### Frontend
- **Tailwind CSS**: Utility-first CSS framework
- **Leaflet.js**: Interactive maps
- **Chart.js**: Data visualization
- **Font Awesome**: Icons

### Hardware
- **ESP32**: Microcontroller for GPS tracking
- **GPS Module**: NEO-6M or similar for location data
- **WiFi**: Internet connectivity

## 📋 Prerequisites

- Python 3.8+
- Arduino IDE with ESP32 support
- WiFi network
- GPS module (NEO-6M recommended)

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd gadget-gurus
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure the Application
Create a `.env` file in the root directory:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///bus_tracking.db
UPLOAD_FOLDER=static/uploads
```

### 4. Initialize the Database
```bash
python app.py
```
The database will be created automatically on first run.

### 5. Set Up ESP32 Hardware
1. Follow the wiring diagram in `esp32_code/README.md`
2. Update WiFi credentials in `esp32_code/bus_tracker.ino`
3. Set the correct server URL and bus ID
4. Upload the code to ESP32

### 6. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📱 Usage

### For Parents
1. **Register**: Create a parent account
2. **Student Setup**: Register your child's information
3. **Face Registration**: Upload your child's photo for recognition
4. **Track**: Monitor your child's bus in real-time

### For Administrators
1. **Login**: Access admin dashboard
2. **Bus Management**: Add and manage buses
3. **Student Management**: Register students and assign buses
4. **Monitor**: View attendance records and system status

### For Drivers
1. **Login**: Access driver dashboard
2. **Face Recognition**: Use camera to record attendance
3. **Monitor**: View students on your bus
4. **Status**: Check bus location and status

## 🗄️ Database Schema

### Users Table
- User authentication and role management
- Supports parents, administrators, and drivers

### Buses Table
- Bus information and current location
- Route details and capacity

### Students Table
- Student information and face encodings
- Bus assignments and parent relationships

### Attendance Table
- Face recognition attendance records
- Confidence scores and timestamps

### Location History Table
- Historical GPS data for route analysis
- Speed and movement patterns

## 🔧 Configuration

### ESP32 Configuration
Update these values in `esp32_code/bus_tracker.ino`:
```cpp
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverURL = "http://YOUR_SERVER_IP:5000/api/update_location";
const int busID = 1; // Your bus ID
```

### Flask Configuration
Update `app.py` for production:
```python
app.config['SECRET_KEY'] = 'your-production-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:pass@localhost/db'
```

## 📊 API Endpoints

### Location Updates
- `POST /api/update_location`: ESP32 sends GPS data
- `GET /api/get_bus_location/<bus_id>`: Get current bus location

### Face Recognition
- `POST /api/face_recognition`: Process attendance photos
- `POST /api/register_student_face`: Register student face encoding

### Authentication
- `GET /login`: User login page
- `POST /login`: Process login
- `GET /register`: User registration page
- `POST /register`: Process registration

## 🔒 Security Features

- **Password Hashing**: Secure password storage with Werkzeug
- **Session Management**: Flask-Login session handling
- **File Upload Security**: Secure filename handling
- **Input Validation**: Form validation and sanitization
- **Access Control**: Role-based access to different features

## 📈 Performance Optimization

- **Database Indexing**: Optimized queries for location data
- **Image Compression**: Efficient face encoding storage
- **Caching**: Static file caching
- **Async Updates**: Non-blocking location updates

## 🐛 Troubleshooting

### Common Issues

1. **GPS Not Working**
   - Check ESP32 wiring
   - Ensure clear sky view
   - Wait for GPS fix (up to 10 minutes)

2. **Face Recognition Errors**
   - Ensure good lighting
   - Clear, front-facing photos
   - Check face encoding quality

3. **WiFi Connection Issues**
   - Verify credentials
   - Check signal strength
   - Ensure server accessibility

### Debug Mode
Enable debug mode in Flask:
```python
app.run(debug=True)
```

## 🔮 Future Enhancements

- **Mobile App**: Native mobile applications
- **Push Notifications**: Real-time alerts for parents
- **Route Optimization**: AI-powered route planning
- **Analytics Dashboard**: Advanced reporting and analytics
- **Integration**: School management system integration
- **Offline Support**: Local data storage for connectivity issues

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation in `esp32_code/README.md`

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   ESP32 GPS    │───▶│   Flask Server  │───▶│   Web Browser   │
│   Device       │    │   (Backend)     │    │   (Frontend)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   GPS Module    │    │   SQLite DB     │    │   Tailwind CSS  │
│   WiFi Module   │    │   Face Recog    │    │   Leaflet Maps  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

This system provides a complete solution for college bus tracking with modern technology and user-friendly interfaces.
