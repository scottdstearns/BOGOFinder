# BOGO Finder Application - Technical Specification
**Version 1.0 - MVP (Minimum Viable Product)**  
**Date:** December 2024  
**Status:** Implemented and Tested

---

## 1. Executive Summary

BOGO Finder is a web application that helps thrifty shoppers discover Buy-One-Get-One (BOGO) deals and sales at grocery stores within a specified radius of their location. The MVP is designed as a single-user proof-of-concept with plans for multi-user expansion and subscription-based monetization.

### 1.1 Primary Goals
- Find and display BOGO deals and sales from nearby grocery stores
- Provide location-based search within user-defined radius
- Send deal notifications via email and SMS
- Generate printable shopping reports organized by store department
- Create foundation for future multi-user and subscription features

### 1.2 Target Users
- Individual consumers seeking grocery savings
- Budget-conscious shoppers
- Deal hunters and coupon enthusiasts
- Families looking to reduce grocery expenses

---

## 2. Business Requirements

### 2.1 MVP Scope
- **Single-user application** with hooks for future user account system
- **Location-based deal search** within configurable radius (3-15 miles)
- **Email and SMS notifications** for found deals
- **Report generation** with preview, print, and sharing capabilities
- **Publix store focus** with architecture supporting expansion to other chains
- **Mock data implementation** with real scraping capabilities built-in

### 2.2 Post-MVP Roadmap
- Multi-user registration and secure authentication
- Subscription billing (free trial + monthly billing)
- Premium ad-free experience vs. ad-supported free tier
- Real-time deal scraping and notifications
- Additional store chains (Kroger, Whole Foods, Wegmans, etc.)
- Social sharing and community features
- Advanced analytics and user behavior tracking

### 2.3 Geographic Scope
- **MVP:** Florida (Publix-focused)
- **Future:** Nationwide expansion with region-appropriate store chains

---

## 3. Technical Architecture

### 3.1 Tech Stack

#### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Database:** SQLite (MVP) → PostgreSQL (Production)
- **ORM:** SQLAlchemy with Alembic migrations
- **API:** RESTful API with OpenAPI/Swagger documentation
- **Async Support:** Full async/await implementation

#### Frontend
- **Framework:** HTML5 + Alpine.js 3.x + Tailwind CSS
- **Architecture:** Single Page Application (SPA)
- **Styling:** Utility-first CSS with Tailwind
- **Responsiveness:** Mobile-first responsive design

#### External Services
- **Email:** Gmail SMTP (primary) + SendGrid (alternative)
- **SMS:** Twilio API
- **Location:** Geopy for geocoding and distance calculations
- **Web Scraping:** BeautifulSoup4 + Requests (ready for real implementation)

#### Development & Deployment
- **Environment:** Cross-platform (macOS/Windows) virtual environment
- **Package Management:** pip with requirements.txt
- **Configuration:** Environment variables (.env file)
- **Deployment:** Railway/Render ready

### 3.2 Project Structure
```
BOGO_FINDER/
├── app/
│   ├── api/v1/
│   │   ├── endpoints/
│   │   │   ├── deals.py          # Deal search and retrieval
│   │   │   ├── stores.py         # Store location services
│   │   │   ├── preferences.py    # User preferences (MVP: single user)
│   │   │   └── notifications.py  # Email/SMS notifications
│   │   └── api.py               # API router configuration
│   ├── core/
│   │   └── config.py            # Application configuration
│   ├── db/
│   │   └── database.py          # Database connection and session
│   ├── models/
│   │   └── schemas.py           # Pydantic data models
│   ├── scrapers/
│   │   └── publix_scraper.py    # Store-specific scraping logic
│   └── services/
│       ├── deal_service.py      # Business logic for deals
│       ├── location_service.py  # Geographic and store location logic
│       └── notification_service.py # Email/SMS sending logic
├── frontend/public/
│   └── index.html               # Single-page application
├── main.py                      # FastAPI application entry point
├── requirements.txt             # Python dependencies
└── env.example                  # Environment configuration template
```

---

## 4. Core Features & Implementation

### 4.1 Deal Search System

#### 4.1.1 Location-Based Search
- **Input:** Street address, city/state, or ZIP code
- **Geocoding:** Convert address to coordinates using Geopy
- **Fallback Logic:** 
  1. Try exact address
  2. Fall back to city/state
  3. Use hardcoded coordinates for known areas (Cocoa, FL)
- **Radius:** User-configurable 3-15 mile search radius

#### 4.1.2 Store Discovery
- **Supported Chains:** Publix (MVP), with hooks for Walmart, Target, Winn-Dixie, Kroger
- **Store Data:** ID, name, address, coordinates, phone, hours
- **Distance Calculation:** Haversine formula for accurate distance measurement

#### 4.1.3 Deal Retrieval
- **Deal Types:** BOGO, Sales, Promotions
- **Categories:** Organized by store department (Produce, Meat & Seafood, Dairy, etc.)
- **Data Fields:** Product name, original price, sale price, savings, category, expiration date
- **Filtering:** Healthy options, specific items, price thresholds

### 4.2 User Interface Design

#### 4.2.1 Design Philosophy
- **Clean and Intuitive:** Minimal cognitive load for users
- **Mobile-First:** Responsive design for all screen sizes
- **Accessibility:** Semantic HTML, proper contrast ratios
- **Performance:** Fast loading with CDN-delivered assets

#### 4.2.2 Key UI Components
1. **Header Section**
   - Application branding with shopping cart emoji
   - Clear value proposition messaging

2. **Search Interface**
   - Location input with autocomplete-ready design
   - Radius selector (dropdown)
   - Deal type filters
   - Prominent search button with loading states

3. **Results Display**
   - Scrollable deal list with department organization
   - Deal cards showing savings, prices, and store information
   - Sort and filter options

4. **Report Generation**
   - Preview modal with categorized deals
   - Print-friendly formatting
   - Department icons and visual hierarchy

5. **Notification Panel**
   - Email and SMS sending options
   - Success/error feedback
   - Queue status indicators

#### 4.2.3 User Experience Flow
1. **Landing:** Welcome message explaining the service
2. **Search:** Enter location and preferences
3. **Results:** View categorized deals with savings information
4. **Action:** Preview report, print, or send notifications
5. **Feedback:** Clear success/error messages for all actions

#### 4.2.4 User Interface Screenshots

> **Note:** To view the screenshots referenced below, save the provided images as:
> - `docs/images/bogo_finder_initial_ui.png` 
> - `docs/images/bogo_finder_search_results.png`

**Initial Application Interface:**
![BOGO Finder Initial UI](docs/images/bogo_finder_initial_ui.png)

*Clean, intuitive search interface featuring:*
- Location input field with default Cocoa, FL address
- Search radius selector (3-15 miles)
- Deal type and healthy options filters
- Contact information display (email, phone, address)
- Favorite items tags (coffee beans, butter, coconut milk, etc.)
- Professional green and white color scheme with clear typography

**Search Results Interface:**
![BOGO Finder Search Results](docs/images/bogo_finder_search_results.png)

*Comprehensive search results demonstrating:*
- 30 deals found with $124.20 total savings
- 3 nearby Publix store locations with distances
- Scrollable results container for easy navigation
- Individual deal cards showing BOGO offers with clear savings
- Store-specific information and department categories
- Action buttons: Preview Report, Email, SMS, and Print
- Clean layout maintaining readability with multiple deals

### 4.3 Notification System

#### 4.3.1 Email Notifications
- **Service Options:** Gmail SMTP (primary), SendGrid (alternative)
- **Content:** HTML and plain text versions
- **Format:** Categorized deals with store locations and savings
- **Personalization:** User's favorite items highlighted

#### 4.3.2 SMS Notifications
- **Service:** Twilio API
- **Content:** Concise deal summary focusing on healthy options
- **Length:** Optimized for SMS character limits (1500 chars max)
- **Fallback:** Reference to email for complete deal list

#### 4.3.3 Background Processing
- **Queue System:** FastAPI BackgroundTasks for non-blocking notifications
- **Error Handling:** Graceful failure with user feedback
- **Logging:** Comprehensive logging for debugging and monitoring

### 4.4 Data Management

#### 4.4.1 Database Schema
```sql
-- User Preferences (MVP: single user)
user_preferences:
  - id (Primary Key)
  - email (Unique)
  - phone
  - address
  - search_radius_miles
  - favorite_items (JSON)
  - created_at
  - updated_at

-- Deal History (for caching and analytics)
deals:
  - id (Primary Key)
  - store_id
  - product_name
  - original_price
  - sale_price
  - savings
  - category
  - deal_type
  - expiration_date
  - scraped_at

-- Store Information
stores:
  - id (Primary Key)
  - name
  - chain
  - address
  - latitude
  - longitude
  - phone
  - hours (JSON)
```

#### 4.4.2 Data Models (Pydantic)
- **Deal:** Product information, pricing, savings, store association
- **Store:** Location data, contact information, operating hours
- **SearchRequest:** User search parameters and preferences
- **SearchResponse:** Results with deals, stores, and summary statistics
- **UserPreferences:** User settings and favorite items
- **NotificationRequest:** Email/SMS sending parameters

---

## 5. API Specification

### 5.1 Endpoint Overview
Base URL: `http://localhost:8000/api/v1`

#### 5.1.1 Deal Endpoints
```
POST /deals/search
  - Search for deals based on location and preferences
  - Body: SearchRequest (location, radius, filters)
  - Response: SearchResponse (deals, stores, statistics)

GET /deals/
  - Get recent deals with optional filtering
  - Query params: limit, store_chain, deal_type
  - Response: List[Deal]
```

#### 5.1.2 Store Endpoints
```
GET /stores/nearby
  - Find stores near an address
  - Query params: address, radius_miles, store_chains
  - Response: List[Store]

GET /stores/chains/supported
  - Get supported store chains
  - Response: Supported chains list with primary chain
```

#### 5.1.3 Preference Endpoints
```
GET /preferences/
  - Get user preferences (MVP: default user)
  - Query params: email (optional)
  - Response: UserPreferences

POST /preferences/
  - Create/update user preferences
  - Body: UserPreferencesBase
  - Response: UserPreferences
```

#### 5.1.4 Notification Endpoints
```
POST /notifications/send-email
  - Send email notification with deals
  - Body: NotificationRequest
  - Response: Success/error status

POST /notifications/send-sms
  - Send SMS notification with deals
  - Body: NotificationRequest
  - Response: Success/error status

POST /notifications/send-both
  - Send both email and SMS notifications
  - Body: NotificationRequest
  - Response: Success/error status

GET /notifications/test
  - Test notification system
  - Query params: email, phone
  - Response: Test results
```

### 5.2 Error Handling
- **HTTP Status Codes:** Standard REST codes (200, 400, 404, 500)
- **Error Response Format:** Consistent JSON with error details
- **Validation:** Pydantic model validation with detailed error messages
- **Logging:** Comprehensive error logging for debugging

---

## 6. Configuration & Environment

### 6.1 Environment Variables
```bash
# Database
DATABASE_URL=sqlite:///./bogo_finder.db

# Email Service Configuration
EMAIL_SERVICE=gmail                    # "gmail" or "sendgrid"
FROM_EMAIL=user@gmail.com

# Gmail SMTP (recommended for MVP)
GMAIL_USERNAME=user@gmail.com
GMAIL_APP_PASSWORD=app_password_here

# SendGrid (alternative)
SENDGRID_API_KEY=sendgrid_key_here

# SMS Service (Twilio)
TWILIO_ACCOUNT_SID=twilio_sid
TWILIO_AUTH_TOKEN=twilio_token
TWILIO_PHONE_NUMBER=+1234567890

# Application Settings
SECRET_KEY=your_secret_key
DEBUG=true
API_V1_STR=/api/v1
PROJECT_NAME=BOGO Finder

# Default User Settings (MVP)
DEFAULT_EMAIL=user@gmail.com
DEFAULT_PHONE=+1234567890
DEFAULT_ADDRESS=3050 Cirrus Drive, Cocoa FL 32926
DEFAULT_SEARCH_RADIUS_MILES=6

# Rate Limiting & Performance
MAX_REQUESTS_PER_MINUTE=60
REQUEST_TIMEOUT=10
MAX_RETRIES=3
DELAY_BETWEEN_REQUESTS=1
```

### 6.2 Dependencies
```
# Core Framework
fastapi>=0.104.0
uvicorn[standard]>=0.24.0

# Database
sqlalchemy>=2.0.0
alembic>=1.12.0

# Data Validation & Serialization
pydantic>=2.5.0
pydantic-settings>=2.1.0
pydantic[email]>=2.5.0

# Web Scraping
requests>=2.31.0
beautifulsoup4>=4.12.2

# Email Services
aiosmtplib>=3.0.0
sendgrid>=6.10.0

# SMS Service
twilio>=8.10.0

# Location Services
geopy>=2.4.0

# Utilities
python-multipart>=0.0.6
python-dotenv>=1.0.0
```

---

## 7. Web Scraping Architecture

### 7.1 Scraper Framework
- **Base Scraper Class:** Abstract interface for store-specific implementations
- **Publix Scraper:** Fully implemented with mock data for MVP
- **Error Handling:** Robust error handling with fallback to cached data
- **Rate Limiting:** Configurable delays between requests
- **User Agent Rotation:** To avoid detection (post-MVP)

### 7.2 Data Extraction
- **Deal Identification:** BOGO patterns, sale prices, promotion text
- **Product Categorization:** Department/category extraction
- **Price Parsing:** Regular expressions for price formats
- **Expiration Dates:** Date parsing and validation
- **Image URLs:** Product image extraction (future enhancement)

### 7.3 Scraping Schedule
- **MVP:** On-demand scraping triggered by user searches
- **Future:** Scheduled background scraping with data caching
- **Frequency:** User-configurable (daily, weekly, real-time)

---

## 8. Security & Privacy

### 8.1 Authentication (Hooks for Future)
- **Framework:** FastAPI security utilities
- **Password Hashing:** bcrypt or similar
- **Session Management:** JWT tokens
- **Rate Limiting:** Per-user API limits

### 8.2 Data Protection
- **Environment Variables:** Sensitive data in .env (not committed)
- **API Keys:** Secure storage and rotation capabilities
- **Input Validation:** Pydantic models prevent injection attacks
- **CORS:** Configured for production deployment

### 8.3 Privacy Considerations
- **Data Minimization:** Only collect necessary user data
- **Data Retention:** Configurable retention periods
- **User Consent:** Clear privacy policy (post-MVP)
- **Data Deletion:** Support for user data removal

---

## 9. Performance & Scalability

### 9.1 Performance Targets
- **Search Response Time:** < 10 seconds (target), < 20 seconds (maximum)
- **Page Load Time:** < 3 seconds on 3G connection
- **Concurrent Users:** Support up to 100 users (MVP)
- **Deal Volume:** Handle 1000+ deals per search

### 9.2 Optimization Strategies
- **Database Indexing:** Optimized queries for location and deal searches
- **Caching:** Redis caching for frequent searches (post-MVP)
- **Async Processing:** Non-blocking I/O for external API calls
- **Connection Pooling:** Efficient database connection management

### 9.3 Scalability Plan
- **Horizontal Scaling:** Load balancer + multiple app instances
- **Database Migration:** SQLite → PostgreSQL for production
- **CDN Integration:** Static asset delivery optimization
- **Monitoring:** Application performance monitoring (APM)

---

## 10. Testing Strategy

### 10.1 Unit Testing
- **Backend:** pytest for service layer and API endpoints
- **Coverage:** Minimum 80% code coverage
- **Mocking:** External service dependencies mocked

### 10.2 Integration Testing
- **API Testing:** Full endpoint testing with test database
- **Email/SMS:** Test notification delivery with test credentials
- **Database:** Migration and model testing

### 10.3 User Acceptance Testing
- **Manual Testing:** End-to-end user workflows
- **Cross-browser:** Chrome, Firefox, Safari, Edge
- **Mobile Testing:** iOS Safari, Android Chrome
- **Accessibility:** Screen reader and keyboard navigation testing

---

## 11. Deployment & DevOps

### 11.1 Development Environment
- **Local Setup:** Python virtual environment with requirements.txt
- **Database:** SQLite for development simplicity
- **Hot Reload:** uvicorn with --reload for development
- **Cross-platform:** macOS and Windows support

### 11.2 Production Deployment
- **Platform:** Railway or Render (Docker-ready)
- **Database:** PostgreSQL with connection pooling
- **Environment:** Production environment variables
- **SSL/TLS:** HTTPS enforcement
- **Monitoring:** Health checks and error tracking

### 11.3 CI/CD Pipeline (Future)
- **Version Control:** Git with feature branch workflow
- **Testing:** Automated test runs on pull requests
- **Deployment:** Automated production deployments
- **Rollback:** Quick rollback capabilities

---

## 12. Monitoring & Analytics

### 12.1 Application Monitoring
- **Health Checks:** Endpoint monitoring and alerting
- **Error Tracking:** Centralized error logging and notifications
- **Performance Metrics:** Response times and throughput monitoring
- **Uptime Monitoring:** 99.9% availability target

### 12.2 Business Metrics (Post-MVP)
- **User Engagement:** Search frequency, deal interaction rates
- **Notification Effectiveness:** Open rates, click-through rates
- **Geographic Analysis:** Popular locations and stores
- **Deal Performance:** Most popular deals and categories

---

## 13. Future Enhancements

### 13.1 Phase 2 Features
- **User Registration & Authentication**
- **Subscription Billing System**
- **Real-time Deal Notifications**
- **Additional Store Chains**
- **Mobile App Development**

### 13.2 Phase 3 Features
- **Social Sharing & Community Features**
- **Advanced Analytics Dashboard**
- **Machine Learning Deal Recommendations**
- **Store Partnership Integrations**
- **API for Third-party Developers**

### 13.3 Technical Debt & Improvements
- **Database Migration:** SQLite → PostgreSQL
- **Caching Layer:** Redis for performance
- **Microservices:** Service decomposition for scale
- **Real-time Features:** WebSocket support
- **Advanced Monitoring:** APM and business intelligence

---

## 14. Risk Assessment & Mitigation

### 14.1 Technical Risks
- **Web Scraping Legal Issues:** Risk of terms of service violations
  - *Mitigation:* Legal review, robots.txt compliance, rate limiting
- **External API Dependencies:** Twilio/email service outages
  - *Mitigation:* Fallback providers, graceful degradation
- **Performance at Scale:** Response time degradation
  - *Mitigation:* Performance monitoring, caching, optimization

### 14.2 Business Risks
- **Store Policy Changes:** Stores blocking scraping attempts
  - *Mitigation:* Multiple store options, partnership discussions
- **Competition:** Existing deal-finding applications
  - *Mitigation:* Unique value proposition, superior UX
- **User Adoption:** Low initial user engagement
  - *Mitigation:* Strong marketing, referral programs, freemium model

---

## 15. Success Metrics

### 15.1 MVP Success Criteria
- **Technical:** Application deployed and functional
- **User Experience:** < 20 second search response times
- **Notifications:** Successful email/SMS delivery
- **Coverage:** Minimum 10 stores within 6-mile radius
- **Reliability:** 95% uptime during testing period

### 15.2 Business Success Metrics
- **User Acquisition:** 100 users in first 6 months
- **Engagement:** 50% monthly active user rate
- **Retention:** 30% user retention after 3 months
- **Monetization:** $5-10/month subscription validation
- **Expansion:** Plans for 2+ additional store chains

---

This specification represents the complete technical and business documentation for the BOGO Finder MVP as implemented. The application provides a solid foundation for future enhancements while delivering immediate value to users seeking grocery deals and savings.
