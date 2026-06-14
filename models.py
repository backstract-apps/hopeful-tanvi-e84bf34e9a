from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AiRecommendations(Base):
    __tablename__ = "ai_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    song_id = Column(Integer)
    recommendation_type = Column(String)
    score = Column(Float, nullable=True)
    is_dismissed = Column(Integer, nullable=True)
    generated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Favorites(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    song_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlaylistSongs(Base):
    __tablename__ = "playlist_songs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    playlist_id = Column(Integer)
    song_id = Column(Integer)
    position = Column(Integer)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Playlists(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    cover_url = Column(String, nullable=True)
    is_public = Column(Integer, nullable=True)
    is_ai_generated = Column(Integer, nullable=True)
    song_ids = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    photo_url = Column(String, nullable=True)
    audio_mode_enabled = Column(Integer, nullable=True)
    notifications_enabled = Column(Integer, nullable=True)
    favorite_singers = Column(String, nullable=True)
    total_songs_played = Column(Integer, nullable=True)
    total_hours_listened = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PushNotifications(Base):
    __tablename__ = "push_notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    body = Column(String, nullable=True)
    notification_type = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RelatedSingers(Base):
    __tablename__ = "related_singers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    singer_id = Column(Integer)
    related_singer_id = Column(Integer)
    relevance_score = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SearchQueries(Base):
    __tablename__ = "search_queries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    query_text = Column(String)
    query_type = Column(String, nullable=True)
    result_count = Column(Integer, nullable=True)
    searched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SingerFollows(Base):
    __tablename__ = "singer_follows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    singer_id = Column(Integer)
    followed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Singers(Base):
    __tablename__ = "singers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    youtube_channel_id = Column(String)
    channel_handle = Column(String, nullable=True)
    name = Column(String)
    bio = Column(String, nullable=True)
    banner_url = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    subscriber_count = Column(Integer, nullable=True)
    is_featured = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Songs(Base):
    __tablename__ = "songs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    youtube_id = Column(String)
    title = Column(String)
    singer_name = Column(String, nullable=True)
    singer_id = Column(Integer, nullable=True)
    channel_id = Column(String, nullable=True)
    thumbnail_url = Column(String, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    play_count = Column(Integer, nullable=True)
    is_featured = Column(Integer, nullable=True)
    is_trending = Column(Integer, nullable=True)
    is_preloaded = Column(Integer, nullable=True)
    tags = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserActivity(Base):
    __tablename__ = "user_activity"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    song_id = Column(Integer)
    completion_rate = Column(Float, nullable=True)
    skipped = Column(Integer, nullable=True)
    source = Column(String, nullable=True)
    playback_mode = Column(String, nullable=True)
    played_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WatchHistory(Base):
    __tablename__ = "watch_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    song_id = Column(Integer)
    watched_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    playback_mode = Column(String, nullable=True)
    completion_rate = Column(Float, nullable=True)


