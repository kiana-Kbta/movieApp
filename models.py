from sqlalchemy import  Float, Boolean, Column, DateTime, ForeignKey, Integer, String
from database import Base, engine
from sqlalchemy.orm import relationship

class Series(Base):
    __tablename__ = "series"
    id = Column(Integer, primary_key=True)
    seriesName = Column(String,index=True,nullable=False)
    imageUrl = Column(String,nullable=True)

    watch_statuses=relationship("WatchStatus",back_populates="series")



class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    username = Column(String,index=True,nullable=False,unique=True)
    role = Column(String,index=True,nullable=False,default="user")
    hashedPassword = Column(String,nullable=False)
    email = Column(String,index=True,nullable=False,unique=True)
    watch_statuses=relationship("WatchStatus",back_populates="user",cascade="all, delete-orphan")
    isActive = Column(Boolean,default=True)
    isPublic = Column(Boolean,default=False,nullable=False)

class WatchStatus(Base):
    __tablename__ = "watchStatus"


    user_id=Column(Integer, ForeignKey('user.id'),primary_key=True)
    seriesId = Column(Integer, ForeignKey('series.id'),primary_key=True)

    seriesComment = Column(String,nullable=True)
    finished=Column(Boolean,default=False,nullable=False)
    lastSeason = Column(Integer,nullable=True)
    lastEpisode = Column(Integer,nullable=True)
    seriesScore = Column(Float,nullable=True)

    series=relationship("Series",back_populates="watch_statuses")
    user=relationship("User",back_populates="watch_statuses")