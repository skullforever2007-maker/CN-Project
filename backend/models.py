from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="user")  # login role: user / admin

class Event(Base):
    """Meetings, sabotages and round starts that players can see."""
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    kind = Column(String, nullable=False)          # meeting / sabotage / round / eliminated
    message = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False,
                        default=lambda: datetime.now(timezone.utc))

class Record(Base):
    """One player card per user."""
    __tablename__ = "records"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    nickname = Column(String, nullable=False)
    phone_encrypted = Column(String, nullable=False)       # typed by the player, Fernet-encrypted
    lab_seat = Column(String, nullable=False, default="")  # NEW: third form field
    game_role_encrypted = Column(String, nullable=True)    # crewmate/impostor, set by admin, Fernet-encrypted
    is_alive = Column(Boolean, nullable=False, default=True)


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    done = Column(Boolean, nullable=False, default=False)

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    called_by_id = Column(Integer, ForeignKey("records.id"), nullable=False)
    reason = Column(String, default="Emergency Meeting")
    status = Column(String, default="active")  # "active" or "closed"
    ejected_player_id = Column(Integer, ForeignKey("records.id"), nullable=True)
    outcome_summary = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class Vote(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    voter_id = Column(Integer, ForeignKey("records.id"), nullable=False)
    target_id = Column(Integer, ForeignKey("records.id"), nullable=True)  # None = Skip Vote