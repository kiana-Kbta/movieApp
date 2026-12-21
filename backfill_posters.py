import models
from database import SessionLocal
from pipeline.posters import get_poster_url

db = SessionLocal()
shows = db.query(models.Series).filter(models.Series.imageUrl.is_(None)).all()
for show in shows:
    show.imageUrl = get_poster_url(show.seriesName)
    print(show.seriesName, "->", show.imageUrl)
db.commit()
db.close()
