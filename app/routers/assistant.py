import json
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import ChatConversation, ConversationMessage, RequiredDocument, User
from app.security import check_rate_limit, get_current_user, get_session_token
from app.services.ai_assistant import process_chat_turn
from app.services.checklist_service import explain_document_for_citizen

router = APIRouter(prefix="/api/assistant", tags=["AI Voice Assistant"])
compat_router = APIRouter(prefix="/api", tags=["Chat & Voice API"])


class StartConversationRequest(BaseModel):
    language: str = "en"
    scheme_id: Optional[int] = None
    title: Optional[str] = None


class ChatTurnRequest(BaseModel):
    conversation_id: Optional[int] = None
    message: str = Field(min_length=1, max_length=2000)
    language: Optional[str] = None
    transcript_confidence: Optional[float] = None
    was_corrected: bool = False


class CorrectTranscriptRequest(BaseModel):
    message_id: int
    corrected_text: str = Field(min_length=1, max_length=2000)


class ExplainDocRequest(BaseModel):
    document_id: Optional[int] = None
    document_name: str = ""


def _can_access_conversation(conv: ChatConversation, user: Optional[User], session_token: str) -> bool:
    if user and conv.user_id == user.id:
        return True
    if not conv.user_id and conv.session_token == session_token:
        return True
    if user and user.role == "admin":
        return True
    return False


@router.get("/conversations")
def list_conversations(
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    q = db.query(ChatConversation)
    if user:
        q = q.filter(ChatConversation.user_id == user.id)
    else:
        q = q.filter(ChatConversation.session_token == sid, ChatConversation.user_id.is_(None))
    convs = q.order_by(ChatConversation.updated_at.desc()).all()
    return {
        "conversations": [
            {
                "id": c.id,
                "title": c.title,
                "current_language": c.current_language,
                "active_scheme_id": c.active_scheme_id,
                "status": c.status,
                "message_count": len(c.messages),
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in convs
        ]
    }


@router.post("/conversations")
def create_conversation(
    payload: StartConversationRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    conv = ChatConversation(
        user_id=user.id if user else None,
        session_token=sid,
        title=payload.title or "Citizen Service Consultation",
        current_language=payload.language or (user.preferred_language if user else "en"),
        active_scheme_id=payload.scheme_id,
        context_json=json.dumps({"profile": {}, "asked_fields": []}),
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return {"conversation_id": conv.id, "current_language": conv.current_language}


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    conv = db.query(ChatConversation).filter(ChatConversation.id == conversation_id).first()
    if not conv or not _can_access_conversation(conv, user, sid):
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return {
        "conversation": {
            "id": conv.id,
            "title": conv.title,
            "current_language": conv.current_language,
            "active_scheme_id": conv.active_scheme_id,
            "context": json.loads(conv.context_json or "{}"),
            "messages": [
                {
                    "id": m.id,
                    "sender": m.sender,
                    "language": m.language,
                    "text": m.original_text,
                    "transcript_confidence": m.transcript_confidence,
                    "was_corrected": m.was_corrected,
                    "intent": m.intent,
                    "sources": json.loads(m.sources_json or "[]"),
                    "created_at": m.created_at.isoformat() if m.created_at else None,
                }
                for m in conv.messages
            ],
        }
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    conv = db.query(ChatConversation).filter(ChatConversation.id == conversation_id).first()
    if not conv or not _can_access_conversation(conv, user, sid):
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"deleted": True, "conversation_id": conversation_id}


@router.post("/chat")
async def chat_turn(
    payload: ChatTurnRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    check_rate_limit(request, bucket="assistant", limit=60)
    sid = get_session_token(request)
    conv = None
    if payload.conversation_id:
        conv = db.query(ChatConversation).filter(ChatConversation.id == payload.conversation_id).first()
        if conv and not _can_access_conversation(conv, user, sid):
            raise HTTPException(status_code=403, detail="Not authorized for this conversation.")

    if not conv:
        conv = ChatConversation(
            user_id=user.id if user else None,
            session_token=sid,
            title="Citizen Service Consultation",
            current_language=payload.language or (user.preferred_language if user else "en"),
            context_json=json.dumps({"profile": {}, "asked_fields": []}),
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)

    result = await process_chat_turn(
        db,
        conversation=conv,
        user_message=payload.message,
        requested_language=payload.language,
        transcript_confidence=payload.transcript_confidence,
        was_corrected=payload.was_corrected,
    )
    return result


@router.post("/correct-transcript")
async def correct_transcript(
    payload: CorrectTranscriptRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sid = get_session_token(request)
    msg = db.query(ConversationMessage).filter(ConversationMessage.id == payload.message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found.")
    conv = db.query(ChatConversation).filter(ChatConversation.id == msg.conversation_id).first()
    if not conv or not _can_access_conversation(conv, user, sid):
        raise HTTPException(status_code=403, detail="Not authorized.")
    msg.original_text = payload.corrected_text
    msg.was_corrected = True
    db.commit()
    return await process_chat_turn(
        db,
        conversation=conv,
        user_message=payload.corrected_text,
        requested_language=conv.current_language,
        transcript_confidence=1.0,
        was_corrected=True,
    )


@router.post("/explain-document")
def explain_document(payload: ExplainDocRequest, db: Session = Depends(get_db)):
    doc = None
    if payload.document_id:
        doc = db.query(RequiredDocument).filter(RequiredDocument.id == payload.document_id).first()
    return {"explanation": explain_document_for_citizen(doc, payload.document_name)}


class SpeakRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    language: str = "en"


VOICE_LOCALES = {
    "en": "en-IN", "te": "te-IN", "hi": "hi-IN", "ta": "ta-IN",
    "kn": "kn-IN", "ml": "ml-IN", "mr": "mr-IN", "bn": "bn-IN",
}


@compat_router.post("/chat")
async def compat_chat(
    payload: ChatTurnRequest,
    request: Request,
    user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await chat_turn(payload=payload, request=request, user=user, db=db)


@compat_router.post("/voice/transcribe")
async def voice_transcribe(
    language: str = Form("en"),
    audio: Optional[UploadFile] = File(default=None),
):
    if not audio:
        raise HTTPException(status_code=400, detail="Audio file is required for server transcription.")
    if not settings.LLM_API_KEY or settings.LLM_PROVIDER == "local":
        return {
            "available": False,
            "fallback": "browser_web_speech",
            "locale": VOICE_LOCALES.get(language, "en-IN"),
            "reason": "Server speech-to-text API is not configured (set LLM_API_KEY in .env). Browser Web Speech API is active for microphone dictation.",
        }
    return {
        "available": False,
        "fallback": "browser_web_speech",
        "locale": VOICE_LOCALES.get(language, "en-IN"),
        "reason": "External audio file transcription adapter is unconfigured; use browser Web Speech recognition.",
    }


@compat_router.post("/voice/speak")
def voice_speak(payload: SpeakRequest):
    clean_text = payload.text.replace("*", "").replace("_", "").replace("#", "").strip()
    return {
        "available": True,
        "mode": "browser_speech_synthesis",
        "server_audio_generated": False,
        "locale": VOICE_LOCALES.get(payload.language, "en-IN"),
        "language": payload.language,
        "clean_text": clean_text,
    }
