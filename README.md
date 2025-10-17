# Music Distribution Platform

A comprehensive platform for distributing music to 300+ streaming platforms with royalty management and payment processing capabilities.

## Features

### For Artists
- Distribute music to 300+ platforms including Spotify, Apple Music, YouTube Music, and more
- Track streams and earnings across all platforms
- Request withdrawals via UPI or bank transfer
- Manage artist profile and release metadata
- View detailed analytics and reports

### For the Platform
- 10% commission on all music revenue
- Automated distribution to multiple platforms
- Royalty tracking and calculation system
- Payment processing with multiple methods
- User and artist management system

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL
- **Authentication**: JWT with OAuth2
- **File Storage**: AWS S3
- **Task Queue**: Celery with Redis
- **Payment Processing**: Razorpay API

### Frontend
- **Framework**: React.js with TypeScript
- **UI Library**: Material-UI
- **State Management**: Redux Toolkit
- **Routing**: React Router
- **Build Tool**: Vite

## Database Schema

The platform uses a PostgreSQL database with the following main tables:
- Users: User account information
- Artists: Artist profiles and details
- Music Releases: Album/EP/Single information
- Tracks: Individual song information
- Distribution Platforms: List of 300+ streaming platforms
- Distribution Records: Tracking distribution status
- Royalties: Earnings tracking and calculation
- Withdrawal Requests: Payment requests from artists
- Transactions: Financial transaction history

## API Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/google-login` - Google OAuth login

### User Management
- `GET /users/profile` - Get user profile
- `PUT /users/profile` - Update user profile

### Artist Management
- `POST /artists` - Create artist profile
- `GET /artists/{artist_id}` - Get artist profile

### Music Management
- `POST /releases` - Create new release
- `GET /releases/{release_id}` - Get specific release
- `POST /releases/{release_id}/tracks` - Upload track

### Distribution
- `GET /distribution/platforms` - Get available platforms
- `POST /releases/{release_id}/distribute` - Distribute release

### Payments
- `POST /withdrawals` - Request withdrawal
- `GET /withdrawals` - Get withdrawal history

## Revenue Model

The platform operates on a commission-based model:
- Artists receive 90% of gross revenue from music sales and streams
- The platform retains 10% commission on all earnings
- Commission is calculated before any tax deductions
- Payments are processed monthly with a minimum payout threshold

## Payment Processing

The platform supports multiple payment methods for artist withdrawals:
- **UPI Transfers**: Direct transfers to UPI IDs
- **Bank Transfers**: Direct bank account deposits
- Processing time: 5-10 business days
- Minimum withdrawal amount: ₹100

## Legal Compliance

The platform includes:
- Comprehensive Privacy Policy
- Detailed Terms of Service
- Commission Structure Agreement
- GDPR compliance for user data
- Secure handling of financial information

## Installation

### Backend Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set environment variables:
   ```bash
   export SECRET_KEY="your-secret-key"
   export DATABASE_URL="postgresql://user:password@localhost/dbname"
   ```
3. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup
1. Install dependencies:
   ```bash
   npm install
   ```
2. Start the development server:
   ```bash
   npm run dev
   ```

## Deployment

The platform is designed for deployment with:
- Docker containers for both frontend and backend
- Kubernetes orchestration
- PostgreSQL database
- Redis for caching and task queues
- AWS S3 for file storage
- SSL termination at load balancer

## Future Enhancements

Planned features for future development:
- AI-powered music recommendation engine
- Sync licensing marketplace
- Social features for artist collaboration
- Mobile app for iOS and Android
- Advanced analytics dashboard
- Multi-language support

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

For support or inquiries, please contact:
- Email: support@musicdistribution.com
- Website: https://musicdistribution.com