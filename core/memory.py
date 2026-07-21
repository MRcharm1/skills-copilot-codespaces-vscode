"""
Persistent memory system for Jarvis
Stores user profiles, conversation history, and learned preferences
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from sqlalchemy import create_engine, Column, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.logger import setup_logger

logger = setup_logger(__name__)

Base = declarative_base()


class UserProfile(Base):
    """User profile model"""
    __tablename__ = "user_profiles"
    
    user_id = Column(String, primary_key=True)
    name = Column(String)
    preferred_language = Column(String, default="en")
    preferences = Column(Text)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Conversation(Base):
    """Conversation history model"""
    __tablename__ = "conversations"
    
    id = Column(String, primary_key=True)
    user_id = Column(String)
    message = Column(Text)
    response = Column(Text)
    context = Column(Text)  # JSON
    timestamp = Column(DateTime, default=datetime.utcnow)


class MemorySystem:
    """Manages persistent memory for users and conversations"""
    
    def __init__(self, db_path: Path = Path("data/memory.db")):
        """
        Initialize memory system
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        
        logger.info(f"Memory system initialized with database: {db_path}")
    
    def create_user_profile(self, user_id: str, name: str, preferences: Dict[str, Any] = None) -> None:
        """
        Create a new user profile
        
        Args:
            user_id: Unique user identifier
            name: User's name
            preferences: Optional user preferences
        """
        try:
            session = self.Session()
            profile = UserProfile(
                user_id=user_id,
                name=name,
                preferences=json.dumps(preferences or {})
            )
            session.add(profile)
            session.commit()
            session.close()
            logger.info(f"User profile created: {user_id}")
        except Exception as e:
            logger.error(f"Failed to create user profile: {str(e)}")
    
    def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get user profile
        
        Args:
            user_id: User identifier
        
        Returns:
            User profile data or None
        """
        try:
            session = self.Session()
            profile = session.query(UserProfile).filter_by(user_id=user_id).first()
            session.close()
            
            if profile:
                return {
                    "user_id": profile.user_id,
                    "name": profile.name,
                    "language": profile.preferred_language,
                    "preferences": json.loads(profile.preferences),
                    "created_at": profile.created_at.isoformat(),
                }
            return None
        except Exception as e:
            logger.error(f"Failed to get user profile: {str(e)}")
            return None
    
    def update_user_preferences(self, user_id: str, preferences: Dict[str, Any]) -> None:
        """
        Update user preferences
        
        Args:
            user_id: User identifier
            preferences: Updated preferences
        """
        try:
            session = self.Session()
            profile = session.query(UserProfile).filter_by(user_id=user_id).first()
            if profile:
                profile.preferences = json.dumps(preferences)
                profile.updated_at = datetime.utcnow()
                session.commit()
                logger.info(f"User preferences updated: {user_id}")
            session.close()
        except Exception as e:
            logger.error(f"Failed to update user preferences: {str(e)}")
    
    def store_conversation(self, user_id: str, conversation_id: str, message: str, 
                          response: str, context: Dict[str, Any] = None) -> None:
        """
        Store conversation in memory
        
        Args:
            user_id: User identifier
            conversation_id: Unique conversation identifier
            message: User message
            response: AI response
            context: Additional context
        """
        try:
            session = self.Session()
            conv = Conversation(
                id=conversation_id,
                user_id=user_id,
                message=message,
                response=response,
                context=json.dumps(context or {})
            )
            session.add(conv)
            session.commit()
            session.close()
            logger.debug(f"Conversation stored: {conversation_id}")
        except Exception as e:
            logger.error(f"Failed to store conversation: {str(e)}")
    
    def get_conversation_history(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get user's conversation history
        
        Args:
            user_id: User identifier
            limit: Maximum conversations to retrieve
        
        Returns:
            List of conversations
        """
        try:
            session = self.Session()
            conversations = session.query(Conversation).filter_by(
                user_id=user_id
            ).order_by(Conversation.timestamp.desc()).limit(limit).all()
            session.close()
            
            return [
                {
                    "id": conv.id,
                    "message": conv.message,
                    "response": conv.response,
                    "context": json.loads(conv.context),
                    "timestamp": conv.timestamp.isoformat(),
                }
                for conv in reversed(conversations)
            ]
        except Exception as e:
            logger.error(f"Failed to get conversation history: {str(e)}")
            return []
    
    def search_memories(self, user_id: str, query: str) -> List[Dict[str, Any]]:
        """
        Search user's memories
        
        Args:
            user_id: User identifier
            query: Search query
        
        Returns:
            List of matching memories
        """
        try:
            session = self.Session()
            results = session.query(Conversation).filter(
                Conversation.user_id == user_id,
                (Conversation.message.contains(query) | Conversation.response.contains(query))
            ).all()
            session.close()
            
            return [
                {
                    "message": r.message,
                    "response": r.response,
                    "timestamp": r.timestamp.isoformat(),
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Failed to search memories: {str(e)}")
            return []