import os
from datetime import datetime,timedelta
from typing import List, Annotated, Optional
from pipeline.answer import ask
from pipeline.posters import get_poster_url

from starlette import status

import models
from database import SessionLocal,engine, get_db
from sqlalchemy import func
from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from passlib.context import CryptContext
import jwt
from config import SECRET_KEY


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")



app = FastAPI()
app.add_middleware(
      CORSMiddleware,
      allow_origins=["http://localhost:3000"],
      allow_methods=["*"],
      allow_headers=["*"],
  )
models.Base.metadata.create_all(bind=engine)


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

#security functions
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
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


def verify_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"}
            )
        return TokenData(id=user_id)
    except (jwt.PyJWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )


# Auth Dependencies
def get_current_user(token: str = Depends(oauth2_scheme),db:Session=Depends(get_db)):
    token_data = verify_token(token)
    user = db.query(models.User).filter(models.User.id == token_data.id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return user

def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    if not current_user.isActive:
        raise HTTPException(
            status_code=404,
            detail="inactive user"
        )
    return current_user



#pydantic classes
class UserCreate(BaseModel):
    username: str
    password: str
    email: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    isActive: bool
    isPublic: bool

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    email: str
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    isPublic: Optional[bool] = None


class PublicUser(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)


class SeriesBase(BaseModel):
    title: str
    score: float = Field(ge=0, le=10)
    finished: bool
    lastSeasonWatched: int = Field(ge=0)
    lastEpisodeWatched: int = Field(ge=0)
    comment: str


class WatchlistItem(BaseModel):
    seriesId: int
    seriesName: str
    imageUrl: str | None
    finished: bool
    lastSeason: int | None
    lastEpisode: int | None
    seriesScore: float | None
    seriesComment: str | None
#pydantic classes related to /ask endpoint
class AskRequest(BaseModel):
    show: str
    question: str


class Source(BaseModel):
    season: int | str
    episode: int


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]

db_dependency= Annotated[Session,Depends(get_db)]

@app.get("/")
async def root():
    return {"message": "Hello World"}





@app.get("/watchlist", response_model=list[WatchlistItem])
def get_watchlist(user: models.User = Depends(get_current_active_user)):
    return [
        WatchlistItem(
            seriesId=status.seriesId,
            seriesName=status.series.seriesName,
            imageUrl=status.series.imageUrl,
            finished=status.finished,
            lastSeason=status.lastSeason,
            lastEpisode=status.lastEpisode,
            seriesScore=status.seriesScore,
            seriesComment=status.seriesComment,
        )
        for status in user.watch_statuses
    ]


@app.get("/users", response_model=list[PublicUser])
def search_users(search: str, db: db_dependency, current_user: models.User = Depends(get_current_active_user)):
    return db.query(models.User).filter(
        models.User.isPublic,
        models.User.id != current_user.id,
        models.User.username.istartswith(search, autoescape=True),
    ).limit(20).all()


@app.get("/users/{user_id}/watchlist", response_model=list[WatchlistItem])
def get_user_watchlist(user_id: int, db: db_dependency, current_user: models.User = Depends(get_current_active_user)):
    user = db.query(models.User).filter(
        models.User.id == user_id,
        models.User.isPublic,
    ).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return get_watchlist(user)



@app.get("/profile",response_model=UserResponse)
def get_profile(current_user: models.User = Depends(get_current_active_user)):
    return current_user

@app.get("/verify_token")
def verify_token_endpoint(current_user: models.User = Depends(get_current_active_user)):
    return {
        "valid":True,
        "user":{
            "id":current_user.id,
            "email":current_user.email,
            "username": current_user.username,
            "role":current_user.role
        }
    }


@app.post("/series")
def create_series(series: SeriesBase, db: db_dependency,db_user: models.User = Depends(get_current_active_user)):
    #add show to database if it does not exist
    existing_show = db.query(models.Series).filter(func.lower(models.Series.seriesName) == series.title.lower()).first()
    if existing_show is None:
        db_series = models.Series(
            seriesName=series.title,
            imageUrl=get_poster_url(series.title),
        )
        db.add(db_series)
        db.commit()
        db.refresh(db_series)
    else:
        db_series=existing_show


    db_WatchStatus=models.WatchStatus(user_id=db_user.id,seriesId=db_series.id,seriesComment=series.comment,
                                      seriesScore=float(series.score),finished=series.finished,
                                      lastSeason=series.lastSeasonWatched,lastEpisode=series.lastEpisodeWatched,)


    existing_watchStatus=db.query(models.WatchStatus).filter(
        models.WatchStatus.user_id == db_user.id,
        models.WatchStatus.seriesId == db_series.id
    ).first()
    if existing_watchStatus:
        # It exists! So we simply UPDATE the fields they sent us.
        existing_watchStatus.seriesScore = series.score
        existing_watchStatus.lastEpisode = series.lastEpisodeWatched
        existing_watchStatus.lastSeason = series.lastSeasonWatched
        existing_watchStatus.finished = series.finished
        existing_watchStatus.seriesComment = series.comment

        db.commit()  # Save the updates
        db.refresh(existing_watchStatus)

    else:
        # It's a new show for them! Let's CREATE a new Watch Status.
        db.add(db_WatchStatus)
        db.commit()
        db.refresh(db_WatchStatus)

    return existing_watchStatus if existing_watchStatus else db_WatchStatus



@app.post("/register",response_model=UserResponse)
def create_user(user: UserCreate, db: db_dependency):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(models.User).filter(models.User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")

    #create new user
    hashed_password=get_password_hash(user.password)
    db_user=models.User(
        email=user.email,
        hashedPassword=hashed_password,
        username=user.username,

    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/login",response_model=Token)
def login_user(form_data:OAuth2PasswordRequestForm=Depends(), db: Session=Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    if not user.isActive:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    hashed_password=get_password_hash(form_data.password)
    if not verify_password(form_data.password, user.hashedPassword):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token_expires=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token=create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.patch("/profile",response_model=UserResponse)
def change_profile(changed_user:UserUpdate,current_user: models.User = Depends(get_current_active_user),db: Session=Depends(get_db)):
    if changed_user.email is not None:
        existing = db.query(models.User).filter(
            models.User.email == changed_user.email,
            models.User.id != current_user.id,
        ).first()
        if existing is not None:
            raise HTTPException(status_code=400, detail="Email already registered")
    if changed_user.username is not None:
        existing = db.query(models.User).filter(
            models.User.username == changed_user.username,
            models.User.id != current_user.id,
        ).first()
        if existing is not None:
            raise HTTPException(status_code=400, detail="Username already taken")
    updates = changed_user.model_dump(exclude_unset=True,exclude_none=True)
    for key, value in updates.items():
        setattr(current_user, key, value)
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user


@app.delete("/profile")
def delete_user(current_user: models.User = Depends(get_current_active_user),db: Session=Depends(get_db)):
    db.delete(current_user)
    db.commit()
    return {"message":"user deleted"}


@app.delete("/watchlist/{series_id}")
def delete_from_watchlist(series_id: int, db: db_dependency, current_user: models.User = Depends(get_current_active_user)):
    watch_status = db.query(models.WatchStatus).filter(
        models.WatchStatus.user_id == current_user.id,
        models.WatchStatus.seriesId == series_id
    ).first()
    if watch_status is None:
        raise HTTPException(status_code=404, detail="Show not in your watchlist")
    db.delete(watch_status)
    db.commit()
    return {"message": "show removed from watchlist"}


@app.post("/ask", response_model=AskResponse)
def ask_question(question_form:AskRequest, current_user: models.User = Depends(get_current_active_user)):
    question = question_form.question
    show=question_form.show
    result=ask(show,question)
    return result