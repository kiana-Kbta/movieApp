from database import engine, Base
import models

# 1. This drops (deletes) all existing tables associated with your models
Base.metadata.drop_all(bind=engine)

print("Old tables deleted!")

# 2. This recreates them using the exact structure in your CURRENT models.py
Base.metadata.create_all(bind=engine)

print("New tables created from scratch! Database is fresh.")