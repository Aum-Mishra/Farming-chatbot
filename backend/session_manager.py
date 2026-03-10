from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import uuid
from config import MAX_MESSAGES_PER_SESSION


@dataclass
class Message:
    role: str  # "user" or "assistant"
    content: str
    timestamp: str
    audio_url: Optional[str] = None


@dataclass
class Session:
    session_id: str
    messages: List[Message] = field(default_factory=list)
    current_crop: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def add_message(self, role: str, content: str, audio_url: Optional[str] = None):
        """Add message and keep only last MAX_MESSAGES_PER_SESSION"""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat(),
            audio_url=audio_url
        )
        self.messages.append(message)

        # Keep only last MAX_MESSAGES_PER_SESSION messages
        if len(self.messages) > MAX_MESSAGES_PER_SESSION:
            self.messages = self.messages[-MAX_MESSAGES_PER_SESSION:]

    def get_messages(self) -> List[Dict]:
        """Get messages as dictionaries"""
        return [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp,
                "audio_url": msg.audio_url
            }
            for msg in self.messages
        ]

    def get_context(self) -> str:
        """Get conversation context for prompt"""
        context = ""
        for msg in self.messages:
            context += f"\n{msg.role.upper()}: {msg.content}"
        return context


class SessionManager:
    def __init__(self):
        self.sessions: Dict[str, Session] = {}

    def create_session(self) -> str:
        """Create new session and return session_id"""
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = Session(session_id=session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[Session]:
        """Get session by ID"""
        return self.sessions.get(session_id)

    def add_message(self, session_id: str, role: str, content: str, audio_url: Optional[str] = None):
        """Add message to session"""
        session = self.get_session(session_id)
        if session:
            session.add_message(role, content, audio_url)

    def set_current_crop(self, session_id: str, crop: str):
        """Set current crop for session"""
        session = self.get_session(session_id)
        if session:
            session.current_crop = crop

    def get_current_crop(self, session_id: str) -> Optional[str]:
        """Get current crop for session"""
        session = self.get_session(session_id)
        if session:
            return session.current_crop
        return None

    def get_all_sessions(self) -> Dict[str, Dict]:
        """Get all sessions as dictionaries"""
        return {
            session_id: {
                "session_id": session_id,
                "messages": session.get_messages(),
                "current_crop": session.current_crop,
                "created_at": session.created_at
            }
            for session_id, session in self.sessions.items()
        }

    def delete_session(self, session_id: str):
        """Delete session"""
        if session_id in self.sessions:
            del self.sessions[session_id]


# Global session manager instance
session_manager = SessionManager()
