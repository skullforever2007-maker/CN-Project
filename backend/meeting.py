from collections import Counter
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models import Record, Meeting, Vote, Event

router = APIRouter(prefix="/api/v1/meeting", tags=["meeting"])


class CallMeetingRequest(BaseModel):
    caller_id: int  # Record.id of the player calling the meeting
    reason: str = "Emergency Meeting"


class CastVoteRequest(BaseModel):
    voter_id: int          # Record.id of the voter
    target_id: int | None = None  # Record.id of suspect, or None for Skip Vote


def _resolve_meeting(db: Session, meeting: Meeting):
    """Tallies votes, ejects the player with a strict plurality, logs an Event, and closes."""
    votes = db.query(Vote).filter(Vote.meeting_id == meeting.id).all()
    if not votes:
        meeting.status = "closed"
        meeting.outcome_summary = "No votes cast. Nobody was ejected."
        db.add(Event(kind="meeting", message=meeting.outcome_summary))
        db.commit()
        return

    tally = Counter(v.target_id if v.target_id is not None else "skip" for v in votes)
    most_common = tally.most_common()
    top_choice, top_count = most_common[0]
    is_tie = len(most_common) > 1 and most_common[1][1] == top_count

    if is_tie or top_choice == "skip":
        meeting.ejected_player_id = None
        meeting.outcome_summary = (
            "Vote tied! Nobody was ejected." if is_tie else "Skipped vote. Nobody was ejected."
        )
        db.add(Event(kind="meeting", message=meeting.outcome_summary))
    else:
        ejected = db.query(Record).filter(Record.id == top_choice).first()
        if ejected:
            ejected.is_alive = False
            meeting.ejected_player_id = ejected.id
            meeting.outcome_summary = f"{ejected.nickname} was ejected ({top_count} votes)."
            db.add(Event(kind="eliminated", message=meeting.outcome_summary))

    meeting.status = "closed"
    db.commit()


@router.get("/active")
def get_active_or_latest_meeting(db: Session = Depends(get_db)):
    meeting = db.query(Meeting).order_by(Meeting.id.desc()).first()
    living_players = db.query(Record).filter(Record.is_alive == True).all()
    all_players = db.query(Record).all()

    players_payload = [
        {"id": r.id, "nickname": r.nickname, "lab_seat": r.lab_seat, "is_alive": r.is_alive}
        for r in all_players
    ]

    if not meeting:
        return {
            "success": True,
            "data": {"meeting": None, "players": players_payload},
        }

    votes = db.query(Vote).filter(Vote.meeting_id == meeting.id).all()
    voted_ids = [v.voter_id for v in votes]

    tally_breakdown = []
    if meeting.status == "closed":
        counts = Counter(v.target_id for v in votes)
        for target_id, count in counts.items():
            if target_id is None:
                tally_breakdown.append({"nickname": "Skip Vote", "votes": count})
            else:
                r = db.query(Record).filter(Record.id == target_id).first()
                tally_breakdown.append({
                    "nickname": r.nickname if r else f"Player {target_id}",
                    "votes": count,
                })

    return {
        "success": True,
        "data": {
            "meeting": {
                "id": meeting.id,
                "status": meeting.status,
                "reason": meeting.reason,
                "outcome_summary": meeting.outcome_summary,
                "votes_cast": len(votes),
                "total_living": len(living_players),
                "voted_player_ids": voted_ids,
                "tally": tally_breakdown,
            },
            "players": players_payload,
        },
    }


@router.post("/call")
def call_emergency_meeting(payload: CallMeetingRequest, db: Session = Depends(get_db)):
    existing = db.query(Meeting).filter(Meeting.status == "active").first()
    if existing:
        raise HTTPException(status_code=400, detail="An emergency meeting is already in progress.")

    caller = db.query(Record).filter(Record.id == payload.caller_id).first()
    if not caller or not caller.is_alive:
        raise HTTPException(status_code=403, detail="Only living players with a crew card can call a meeting.")

    new_meeting = Meeting(called_by_id=caller.id, reason=payload.reason, status="active")
    db.add(new_meeting)
    db.add(Event(kind="meeting", message=f"{caller.nickname} called an emergency meeting!"))
    db.commit()
    db.refresh(new_meeting)

    return {"success": True, "data": {"meeting_id": new_meeting.id, "status": "active"}}


@router.post("/{meeting_id}/vote")
def cast_vote(meeting_id: int, payload: CastVoteRequest, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting or meeting.status != "active":
        raise HTTPException(status_code=400, detail="This meeting is not active.")

    voter = db.query(Record).filter(Record.id == payload.voter_id).first()
    if not voter or not voter.is_alive:
        raise HTTPException(status_code=403, detail="Eliminated players cannot vote.")

    already_voted = (
        db.query(Vote)
        .filter(Vote.meeting_id == meeting_id, Vote.voter_id == payload.voter_id)
        .first()
    )
    if already_voted:
        raise HTTPException(status_code=400, detail="You have already cast your vote.")

    if payload.target_id is not None:
        target = db.query(Record).filter(Record.id == payload.target_id).first()
        if not target or not target.is_alive:
            raise HTTPException(status_code=400, detail="Cannot vote for an eliminated or invalid player.")

    db.add(Vote(meeting_id=meeting_id, voter_id=payload.voter_id, target_id=payload.target_id))
    db.commit()

    living_count = db.query(Record).filter(Record.is_alive == True).count()
    vote_count = db.query(Vote).filter(Vote.meeting_id == meeting_id).count()

    if vote_count >= living_count:
        _resolve_meeting(db, meeting)

    return {"success": True, "data": {"votes_cast": vote_count, "total_living": living_count}}


@router.post("/{meeting_id}/force-close")
def force_close_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting or meeting.status != "active":
        raise HTTPException(status_code=400, detail="Meeting is not active.")

    _resolve_meeting(db, meeting)
    return {"success": True, "data": {"outcome": meeting.outcome_summary}}