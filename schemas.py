from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AiRecommendations(BaseModel):
    user_id: int
    song_id: int
    recommendation_type: str
    score: Optional[float]=None
    is_dismissed: Optional[Union[int, float]]=None
    generated_at_dt: Optional[Any]=None


class ReadAiRecommendations(BaseModel):
    user_id: int
    song_id: int
    recommendation_type: str
    score: Optional[float]=None
    is_dismissed: Optional[Union[int, float]]=None
    generated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Favorites(BaseModel):
    user_id: int
    song_id: int
    created_at_dt: Optional[Any]=None


class ReadFavorites(BaseModel):
    user_id: int
    song_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlaylistSongs(BaseModel):
    playlist_id: int
    song_id: int
    position: int
    added_at_dt: Optional[Any]=None


class ReadPlaylistSongs(BaseModel):
    playlist_id: int
    song_id: int
    position: int
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Playlists(BaseModel):
    user_id: int
    name: str
    cover_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    is_ai_generated: Optional[Union[int, float]]=None
    song_ids: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlaylists(BaseModel):
    user_id: int
    name: str
    cover_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    is_ai_generated: Optional[Union[int, float]]=None
    song_ids: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    audio_mode_enabled: Optional[Union[int, float]]=None
    notifications_enabled: Optional[Union[int, float]]=None
    favorite_singers: Optional[str]=None
    total_songs_played: Optional[Union[int, float]]=None
    total_hours_listened: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    audio_mode_enabled: Optional[Union[int, float]]=None
    notifications_enabled: Optional[Union[int, float]]=None
    favorite_singers: Optional[str]=None
    total_songs_played: Optional[Union[int, float]]=None
    total_hours_listened: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PushNotifications(BaseModel):
    user_id: int
    title: str
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None


class ReadPushNotifications(BaseModel):
    user_id: int
    title: str
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RelatedSingers(BaseModel):
    singer_id: int
    related_singer_id: int
    relevance_score: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadRelatedSingers(BaseModel):
    singer_id: int
    related_singer_id: int
    relevance_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SearchQueries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: str
    query_type: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[Any]=None


class ReadSearchQueries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: str
    query_type: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SingerFollows(BaseModel):
    user_id: int
    singer_id: int
    followed_at_dt: Optional[Any]=None


class ReadSingerFollows(BaseModel):
    user_id: int
    singer_id: int
    followed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Singers(BaseModel):
    youtube_channel_id: str
    channel_handle: Optional[str]=None
    name: str
    bio: Optional[str]=None
    banner_url: Optional[str]=None
    avatar_url: Optional[str]=None
    subscriber_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSingers(BaseModel):
    youtube_channel_id: str
    channel_handle: Optional[str]=None
    name: str
    bio: Optional[str]=None
    banner_url: Optional[str]=None
    avatar_url: Optional[str]=None
    subscriber_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Songs(BaseModel):
    youtube_id: str
    title: str
    singer_name: Optional[str]=None
    singer_id: Optional[Union[int, float]]=None
    channel_id: Optional[str]=None
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    play_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    is_trending: Optional[Union[int, float]]=None
    is_preloaded: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSongs(BaseModel):
    youtube_id: str
    title: str
    singer_name: Optional[str]=None
    singer_id: Optional[Union[int, float]]=None
    channel_id: Optional[str]=None
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    play_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    is_trending: Optional[Union[int, float]]=None
    is_preloaded: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserActivity(BaseModel):
    user_id: int
    song_id: int
    completion_rate: Optional[float]=None
    skipped: Optional[Union[int, float]]=None
    source: Optional[str]=None
    playback_mode: Optional[str]=None
    played_at_dt: Optional[Any]=None


class ReadUserActivity(BaseModel):
    user_id: int
    song_id: int
    completion_rate: Optional[float]=None
    skipped: Optional[Union[int, float]]=None
    source: Optional[str]=None
    playback_mode: Optional[str]=None
    played_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WatchHistory(BaseModel):
    user_id: int
    song_id: int
    watched_at_dt: Optional[Any]=None
    playback_mode: Optional[str]=None
    completion_rate: Optional[float]=None


class ReadWatchHistory(BaseModel):
    user_id: int
    song_id: int
    watched_at_dt: Optional[Any]=None
    playback_mode: Optional[str]=None
    completion_rate: Optional[float]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlaylists(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=150)
    cover_url: Optional[str]=None
    is_public: Optional[int]=None
    is_ai_generated: Optional[int]=None
    song_ids: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSearchQueries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    query_text: str = Field(..., max_length=300)
    query_type: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSearchQueriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    query_text: str = Field(..., max_length=300)
    query_type: Optional[str]=None
    result_count: Optional[Union[int, float]]=None
    searched_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserActivity(BaseModel):
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    completion_rate: Optional[Any]=None
    skipped: Optional[Union[int, float]]=None
    source: Optional[str]=None
    playback_mode: Optional[str]=None
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserActivityId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    completion_rate: Optional[Any]=None
    skipped: Optional[Union[int, float]]=None
    source: Optional[str]=None
    playback_mode: Optional[str]=None
    played_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    cover_url: Optional[str]=None
    is_public: Optional[Union[int, float]]=None
    is_ai_generated: Optional[Union[int, float]]=None
    song_ids: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAiRecommendations(BaseModel):
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    recommendation_type: str = Field(..., max_length=50)
    score: Optional[Any]=None
    is_dismissed: Optional[Union[int, float]]=None
    generated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAiRecommendationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    recommendation_type: str = Field(..., max_length=50)
    score: Optional[Any]=None
    is_dismissed: Optional[Union[int, float]]=None
    generated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPushNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPushNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    body: Optional[str]=None
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSingers(BaseModel):
    youtube_channel_id: str = Field(..., max_length=100)
    channel_handle: Optional[str]=None
    name: str = Field(..., max_length=150)
    bio: Optional[str]=None
    banner_url: Optional[str]=None
    avatar_url: Optional[str]=None
    subscriber_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSingersId(BaseModel):
    id: str = Field(..., max_length=100)
    youtube_channel_id: str = Field(..., max_length=100)
    channel_handle: Optional[str]=None
    name: str = Field(..., max_length=150)
    bio: Optional[str]=None
    banner_url: Optional[str]=None
    avatar_url: Optional[str]=None
    subscriber_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSongs(BaseModel):
    youtube_id: str = Field(..., max_length=20)
    title: str = Field(..., max_length=255)
    singer_name: Optional[str]=None
    singer_id: Optional[Union[int, float]]=None
    channel_id: Optional[str]=None
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    play_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    is_trending: Optional[Union[int, float]]=None
    is_preloaded: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSongsId(BaseModel):
    id: str = Field(..., max_length=100)
    youtube_id: str = Field(..., max_length=20)
    title: str = Field(..., max_length=255)
    singer_name: Optional[str]=None
    singer_id: Optional[Union[int, float]]=None
    channel_id: Optional[str]=None
    thumbnail_url: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    play_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    is_trending: Optional[Union[int, float]]=None
    is_preloaded: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlaylistSongs(BaseModel):
    playlist_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    position: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlaylistSongsId(BaseModel):
    id: str = Field(..., max_length=100)
    playlist_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    position: Union[int, float] = Field(...)
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    audio_mode_enabled: Optional[Union[int, float]]=None
    notifications_enabled: Optional[Union[int, float]]=None
    favorite_singers: Optional[str]=None
    total_songs_played: Optional[Union[int, float]]=None
    total_hours_listened: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    photo_url: Optional[str]=None
    audio_mode_enabled: Optional[Union[int, float]]=None
    notifications_enabled: Optional[Union[int, float]]=None
    favorite_singers: Optional[str]=None
    total_songs_played: Optional[Union[int, float]]=None
    total_hours_listened: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRelatedSingers(BaseModel):
    singer_id: Union[int, float] = Field(...)
    related_singer_id: Union[int, float] = Field(...)
    relevance_score: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRelatedSingersId(BaseModel):
    id: str = Field(..., max_length=100)
    singer_id: Union[int, float] = Field(...)
    related_singer_id: Union[int, float] = Field(...)
    relevance_score: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSingerFollows(BaseModel):
    user_id: Union[int, float] = Field(...)
    singer_id: Union[int, float] = Field(...)
    followed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSingerFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    singer_id: Union[int, float] = Field(...)
    followed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFavorites(BaseModel):
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFavoritesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWatchHistory(BaseModel):
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    watched_at_dt: Optional[str]=None
    playback_mode: Optional[str]=None
    completion_rate: Optional[Any]=None

    class Config:
        from_attributes = True



class PutWatchHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    song_id: Union[int, float] = Field(...)
    watched_at_dt: Optional[str]=None
    playback_mode: Optional[str]=None
    completion_rate: Optional[Any]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for get_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSearchQueriesIdQueryParams(BaseModel):
    """Query parameter validation for get_search_queries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserActivityIdQueryParams(BaseModel):
    """Query parameter validation for get_user_activity_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserActivityIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_activity_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAiRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for get_ai_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistsIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlists_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAiRecommendationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ai_recommendations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPushNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_push_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePushNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_push_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSingersIdQueryParams(BaseModel):
    """Query parameter validation for get_singers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSingersIdQueryParams(BaseModel):
    """Query parameter validation for delete_singers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSongsIdQueryParams(BaseModel):
    """Query parameter validation for get_songs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSongsIdQueryParams(BaseModel):
    """Query parameter validation for delete_songs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlaylistSongsIdQueryParams(BaseModel):
    """Query parameter validation for get_playlist_songs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlaylistSongsIdQueryParams(BaseModel):
    """Query parameter validation for delete_playlist_songs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRelatedSingersIdQueryParams(BaseModel):
    """Query parameter validation for get_related_singers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRelatedSingersIdQueryParams(BaseModel):
    """Query parameter validation for delete_related_singers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSingerFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_singer_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for get_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFavoritesIdQueryParams(BaseModel):
    """Query parameter validation for delete_favorites_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWatchHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_watch_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWatchHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_watch_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSingerFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_singer_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSearchQueriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_search_queries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
