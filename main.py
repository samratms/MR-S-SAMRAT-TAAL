from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext
import os

# Initialize FastAPI app
app = FastAPI(title="Music Distribution Platform API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security configuration
SECRET_KEY = os.environ.get("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Pydantic models
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    phone_number: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class User(BaseModel):
    user_id: str
    email: str
    full_name: str
    phone_number: Optional[str] = None
    is_verified: bool = False

class ArtistCreate(BaseModel):
    artist_name: str
    bio: Optional[str] = None

class Artist(BaseModel):
    artist_id: str
    user_id: str
    artist_name: str
    bio: Optional[str] = None
    profile_image_url: Optional[str] = None

class ReleaseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    release_type: str  # single, album, ep
    genre: str
    release_date: str  # YYYY-MM-DD

class Release(BaseModel):
    release_id: str
    artist_id: str
    title: str
    description: Optional[str] = None
    cover_art_url: Optional[str] = None
    release_type: str
    genre: str
    release_date: str
    is_explicit: bool = False
    status: str = "draft"  # draft, pending, approved, rejected

class TrackCreate(BaseModel):
    title: str
    track_number: int
    duration: int  # in seconds

class Track(BaseModel):
    track_id: str
    release_id: str
    title: str
    track_number: int
    audio_file_url: Optional[str] = None
    duration: int
    is_explicit: bool = False

class DistributionPlatform(BaseModel):
    platform_id: str
    name: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    is_active: bool = True

class WithdrawalRequest(BaseModel):
    amount: float
    currency: str = "INR"
    payment_method: str  # upi, bank_transfer
    upi_id: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_ifsc_code: Optional[str] = None
    bank_name: Optional[str] = None

class WithdrawalResponse(BaseModel):
    withdrawal_id: str
    artist_id: str
    amount: float
    currency: str
    payment_method: str
    status: str = "pending"
    created_at: datetime

# Utility functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# In-memory storage (replace with database in production)
users_db = {}
artists_db = {}
releases_db = {}
tracks_db = {}
platforms_db = {}
withdrawals_db = {}

# Initialize with some platforms
platforms_db["spotify"] = DistributionPlatform(
    platform_id="spotify",
    name="Spotify",
    description="Music streaming service"
)

platforms_db["apple_music"] = DistributionPlatform(
    platform_id="apple_music",
    name="Apple Music",
    description="Music streaming service"
)

platforms_db["youtube_music"] = DistributionPlatform(
    platform_id="youtube_music",
    name="YouTube Music",
    description="Music streaming service"
)

# API Endpoints
@app.get("/")
async def root():
    return {"message": "Music Distribution Platform API"}

@app.post("/auth/register", response_model=User)
async def register_user(user: UserCreate):
    # Check if user already exists
    if user.email in users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create new user
    user_id = str(uuid.uuid4())
    hashed_password = get_password_hash(user.password)
    
    new_user = User(
        user_id=user_id,
        email=user.email,
        full_name=user.full_name,
        phone_number=user.phone_number
    )
    
    users_db[user.email] = {
        "user_id": user_id,
        "email": user.email,
        "full_name": user.full_name,
        "phone_number": user.phone_number,
        "hashed_password": hashed_password
    }
    
    return new_user

@app.post("/auth/login")
async def login_user(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["email"]}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/profile", response_model=User)
async def get_user_profile(token: str = Depends(oauth2_scheme)):
    # In a real implementation, decode the token to get user info
    # This is a simplified version
    email = "user@example.com"  # Extract from token in real implementation
    user_data = users_db.get(email)
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found")
    
    return User(
        user_id=user_data["user_id"],
        email=user_data["email"],
        full_name=user_data["full_name"],
        phone_number=user_data["phone_number"]
    )

@app.post("/artists", response_model=Artist)
async def create_artist(artist: ArtistCreate, token: str = Depends(oauth2_scheme)):
    # In a real implementation, get user_id from token
    user_id = "user123"  # Extract from token in real implementation
    
    artist_id = str(uuid.uuid4())
    new_artist = Artist(
        artist_id=artist_id,
        user_id=user_id,
        artist_name=artist.artist_name,
        bio=artist.bio
    )
    
    artists_db[artist_id] = new_artist
    
    return new_artist

@app.get("/artists/{artist_id}", response_model=Artist)
async def get_artist(artist_id: str):
    artist = artists_db.get(artist_id)
    if not artist:
        raise HTTPException(status_code=404, detail="Artist not found")
    return artist

@app.post("/releases", response_model=Release)
async def create_release(release: ReleaseCreate, token: str = Depends(oauth2_scheme)):
    # In a real implementation, get artist_id from token
    artist_id = "artist123"  # Extract from token in real implementation
    
    release_id = str(uuid.uuid4())
    new_release = Release(
        release_id=release_id,
        artist_id=artist_id,
        title=release.title,
        description=release.description,
        release_type=release.release_type,
        genre=release.genre,
        release_date=release.release_date
    )
    
    releases_db[release_id] = new_release
    
    return new_release

@app.get("/releases/{release_id}", response_model=Release)
async def get_release(release_id: str):
    release = releases_db.get(release_id)
    if not release:
        raise HTTPException(status_code=404, detail="Release not found")
    return release

@app.post("/releases/{release_id}/tracks", response_model=Track)
async def add_track_to_release(release_id: str, track: TrackCreate, token: str = Depends(oauth2_scheme)):
    # Verify release exists
    if release_id not in releases_db:
        raise HTTPException(status_code=404, detail="Release not found")
    
    track_id = str(uuid.uuid4())
    new_track = Track(
        track_id=track_id,
        release_id=release_id,
        title=track.title,
        track_number=track.track_number,
        duration=track.duration
    )
    
    tracks_db[track_id] = new_track
    
    return new_track

@app.get("/distribution/platforms", response_model=List[DistributionPlatform])
async def get_distribution_platforms():
    return list(platforms_db.values())

@app.post("/withdrawals", response_model=WithdrawalResponse)
async def request_withdrawal(withdrawal: WithdrawalRequest, token: str = Depends(oauth2_scheme)):
    # In a real implementation, get artist_id from token
    artist_id = "artist123"  # Extract from token in real implementation
    
    withdrawal_id = str(uuid.uuid4())
    new_withdrawal = WithdrawalResponse(
        withdrawal_id=withdrawal_id,
        artist_id=artist_id,
        amount=withdrawal.amount,
        currency=withdrawal.currency,
        payment_method=withdrawal.payment_method,
        status="pending",
        created_at=datetime.utcnow()
    )
    
    withdrawals_db[withdrawal_id] = {
        "withdrawal": new_withdrawal,
        "details": withdrawal
    }
    
    return new_withdrawal

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)