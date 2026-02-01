# BOGO Finder

A location-based grocery deal aggregator that helps you find the best BOGO (Buy One Get One) deals and sales at nearby grocery stores.

## 🎯 Features

- 🗺️ Location-based store discovery (6-mile radius configurable)
- 🛒 Real-time BOGO deal and sale detection  
- 📧 Email notifications with full deal details
- 📱 SMS alerts for healthy deals only
- ⚙️ User preferences for deal types and items
- 🏪 Multi-store support (MVP focuses on Publix)
- 🥗 Healthy food filtering and recommendations

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python 3.13)
- **Frontend**: HTML + Alpine.js + Tailwind CSS  
- **Database**: SQLite (with migration path to PostgreSQL)
- **Notifications**: SendGrid (email) + Twilio (SMS)
- **Location**: Geopy for geocoding
- **Deployment**: Cross-platform (macOS/Windows)

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

**On macOS/Linux:**
```bash
python3 setup.py
python3 run.py
```

**On Windows:**
```cmd
setup.bat
run.bat
```

### Option 2: Manual Setup

**Prerequisites:**
- Python 3.8+ (tested with 3.13)
- pip

**Installation:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp env.example .env

# Edit .env with your API keys (see Configuration section)

# Run the application
python main.py
```

## 📱 Usage

1. **Open your browser** to `http://localhost:8000`
2. **Search for deals** by entering your location and preferences
3. **View results** with savings calculations and store locations  
4. **Get notifications** via email (all deals) or SMS (healthy deals only)
5. **Manage preferences** for personalized deal recommendations

### API Endpoints

- **Frontend**: `http://localhost:8000/`
- **API Docs**: `http://localhost:8000/docs`
- **Search Deals**: `POST /api/v1/deals/search`
- **User Preferences**: `GET/PUT /api/v1/preferences/`
- **Send Notifications**: `POST /api/v1/notifications/send-email`

## ⚙️ Configuration

Edit the `.env` file with your API credentials:

### Required for Notifications:
```env
# SendGrid for email notifications
SENDGRID_API_KEY=your_sendgrid_api_key_here
FROM_EMAIL=noreply@yourdomain.com

# Twilio for SMS notifications  
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

### User Settings (MVP):
```env
DEFAULT_EMAIL=your_email@gmail.com
DEFAULT_PHONE=+1234567890
DEFAULT_ADDRESS=3050 Cirrus Drive, Cocoa FL 32926
DEFAULT_SEARCH_RADIUS_MILES=6
```

## 🔧 Development

### Project Structure:
```
BOGO_FINDER/
├── app/
│   ├── api/v1/endpoints/     # API endpoints
│   ├── core/                 # Configuration  
│   ├── db/                   # Database models
│   ├── models/               # Pydantic schemas
│   ├── scrapers/             # Web scrapers
│   └── services/             # Business logic
├── frontend/public/          # Static frontend
├── main.py                   # FastAPI application
├── requirements.txt          # Python dependencies
└── setup.py                  # Cross-platform setup
```

### Development Commands:
```bash
# Using Makefile (if available)
make help           # Show available commands
make setup          # Set up development environment  
make run            # Run the application
make test           # Run tests
make clean          # Clean up generated files

# Manual commands
python main.py                    # Start server
python -m pytest tests/          # Run tests
venv/bin/python -c "from main import app; print('✅ Imports OK')"  # Test imports
```

## 🏪 Supported Stores

**MVP (Current):**
- Publix Super Markets (Florida)

**Planned:**
- Walmart
- Target  
- Winn-Dixie
- Kroger
- Other regional chains

## 📱 Notifications

### Email Notifications:
- Full deal details with store locations
- Savings calculations and categories
- All deal types (BOGO, sales, clearance)
- HTML formatted with images

### SMS Notifications:  
- Healthy deals only (produce, organic, lean proteins)
- Concise format optimized for mobile
- Top 3 deals to stay under SMS limits
- Store name and savings amount

## 🐛 Troubleshooting

### Common Issues:

**"No stores found":**
- Check your internet connection
- Verify the address is valid and in a supported area
- Try a broader search radius

**"Import errors":**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version (3.8+ required)

**"Notifications not working":**
- Verify API keys in `.env` file
- Check SendGrid/Twilio account status
- Ensure phone number includes country code (+1 for US)

### Debug Mode:
```bash
# Enable debug logging
export DEBUG=True
python main.py
```

## 🚢 Deployment

### Local Production:
```bash
# Set production environment
export DEBUG=False
export RELOAD=False
python main.py
```

### Cloud Deployment:
The application is designed for easy deployment to:
- Railway (recommended for Python apps)
- Render
- Heroku  
- AWS/GCP/Azure

## 🤝 Contributing

This is currently a single-user MVP. Future plans include:
- Multi-user support with authentication
- Store expansion beyond Florida  
- Real-time deal scraping (currently uses mock data)
- Mobile app development
- Deal prediction and recommendations

## 📄 License

Private project for personal use. Contact owner for licensing questions.

## 📞 Support

For issues or questions, contact the developer or check the API documentation at `/docs` when running locally.
