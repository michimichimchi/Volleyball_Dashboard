from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, status, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from schemas import LoginRequest
from db_engine import Base, engine, get_db, SessionLocal
from seed_db import seed_data
from models import User, Team, Match
from auth import create_access_token, verify_password
import time
from sqlalchemy.exc import OperationalError
import traceback

@asynccontextmanager
async def lifespan(app: FastAPI):
    # seed database
    # 5 tries to connect cause sometimes db container is not ready
    retries = 5
    while retries > 0:
        try:
            # create tables
            Base.metadata.create_all(bind=engine)
            # create database objects
            seed_data()
            print("succesfully seeded database", flush=True)
            break
        except OperationalError:
            print(f"database not ready, retry {retries} more times")
            retries -= 1
            time.sleep(3)
        except Exception as e:
            print("=== Kbackend error ===", flush=True)
            traceback.print_exc()
            break
    yield

# create fastapi instance
app = FastAPI(title="Volleyball_Dashboard", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://192.168.10.X:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def healthcheck():
    return {"status": "healthy"}

@app.get("/api/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    teams = db.query(Team).all()
    matches = db.query(Match).filter(Match.phase == "Group A" OR "Group B").all()

    points_map = {team.id: {"name": team.name, "points": 0} for team in teams}

    for match in matches:
        if match.score1 > match.score2:
            points_map[match.team1_id]["points"] += 3
        elif match.score1 < match.score2:
            points_map[match.team2_id]["points"] += 3
        else: # Unentschieden
            points_map[match.team1_id]["points"] += 1
            points_map[match.team2_id]["points"] += 1

    leaderboard = sorted(points_map.values(), key=lambda x: x["points"], reverse=True)
    return leaderboard

@app.post("/login")
def login(data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if user is None or not verify_password(data.password, user.password):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Benutzer oder Passwort falsch",
        )
    token = create_access_token(user.username, user.role)
    response.set_cookie(
        key = "access_token",
        value = token,
        httponly = True,
        secure = True,
        samesite = "lax",
        max_age = 10*60*60,
        path = "/"
    )
    return {"message": "Login erfolgreich"}
