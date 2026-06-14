from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """VYTbaSVhCiW3UMW0FFJImLvG_iQZw33IiSyh5EV1FgE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_singers(
    request: Request,
    db: Session,
):

    query = db.query(models.Singers)

    singers_all = query.all()
    singers_all = (
        [new_data.to_dict() for new_data in singers_all] if singers_all else singers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singers_all": singers_all},
    }
    return res


async def get_playlists(
    request: Request,
    db: Session,
):

    query = db.query(models.Playlists)

    playlists_all = query.all()
    playlists_all = (
        [new_data.to_dict() for new_data in playlists_all]
        if playlists_all
        else playlists_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_all": playlists_all},
    }
    return res


async def get_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))

    playlists_one = query.first()

    playlists_one = (
        (
            playlists_one.to_dict()
            if hasattr(playlists_one, "to_dict")
            else vars(playlists_one)
        )
        if playlists_one
        else playlists_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_one": playlists_one},
    }
    return res


async def post_playlists(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylists,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    cover_url: str = raw_data.cover_url
    is_public: Union[int, float] = raw_data.is_public
    is_ai_generated: Union[int, float] = raw_data.is_ai_generated
    song_ids: str = raw_data.song_ids
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "song_ids": song_ids,
        "cover_url": cover_url,
        "is_public": is_public,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "is_ai_generated": is_ai_generated,
    }
    new_playlists = models.Playlists(**record_to_be_added)
    db.add(new_playlists)
    db.commit()
    db.refresh(new_playlists)
    playlists_inserted_record = new_playlists.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_inserted_record": playlists_inserted_record},
    }
    return res


async def get_search_queries(
    request: Request,
    db: Session,
):

    query = db.query(models.SearchQueries)

    search_queries_all = query.all()
    search_queries_all = (
        [new_data.to_dict() for new_data in search_queries_all]
        if search_queries_all
        else search_queries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_all": search_queries_all},
    }
    return res


async def get_search_queries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchQueries)
    query = query.filter(and_(models.SearchQueries.id == id))

    search_queries_one = query.first()

    search_queries_one = (
        (
            search_queries_one.to_dict()
            if hasattr(search_queries_one, "to_dict")
            else vars(search_queries_one)
        )
        if search_queries_one
        else search_queries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_one": search_queries_one},
    }
    return res


async def post_search_queries(
    request: Request,
    db: Session,
    raw_data: schemas.PostSearchQueries,
):
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    query_type: str = raw_data.query_type
    result_count: Union[int, float] = raw_data.result_count
    searched_at_dt: str = convert_to_datetime(raw_data.searched_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "query_text": query_text,
        "query_type": query_type,
        "result_count": result_count,
        "searched_at_dt": searched_at_dt,
    }
    new_search_queries = models.SearchQueries(**record_to_be_added)
    db.add(new_search_queries)
    db.commit()
    db.refresh(new_search_queries)
    search_queries_inserted_record = new_search_queries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_inserted_record": search_queries_inserted_record},
    }
    return res


async def put_search_queries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSearchQueriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    query_text: str = raw_data.query_text
    query_type: str = raw_data.query_type
    result_count: Union[int, float] = raw_data.result_count
    searched_at_dt: str = convert_to_datetime(raw_data.searched_at_dt)

    query = db.query(models.SearchQueries)
    query = query.filter(and_(models.SearchQueries.id == id))
    search_queries_edited_record = query.first()

    if search_queries_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "query_text": query_text,
            "query_type": query_type,
            "result_count": result_count,
            "searched_at_dt": searched_at_dt,
        }.items():
            setattr(search_queries_edited_record, key, value)

        db.commit()

        db.refresh(search_queries_edited_record)

        search_queries_edited_record = (
            search_queries_edited_record.to_dict()
            if hasattr(search_queries_edited_record, "to_dict")
            else vars(search_queries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_edited_record": search_queries_edited_record},
    }
    return res


async def get_related_singers(
    request: Request,
    db: Session,
):

    query = db.query(models.RelatedSingers)

    related_singers_all = query.all()
    related_singers_all = (
        [new_data.to_dict() for new_data in related_singers_all]
        if related_singers_all
        else related_singers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"related_singers_all": related_singers_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_user_activity(
    request: Request,
    db: Session,
):

    query = db.query(models.UserActivity)

    user_activity_all = query.all()
    user_activity_all = (
        [new_data.to_dict() for new_data in user_activity_all]
        if user_activity_all
        else user_activity_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_all": user_activity_all},
    }
    return res


async def get_user_activity_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserActivity)
    query = query.filter(and_(models.UserActivity.id == id))

    user_activity_one = query.first()

    user_activity_one = (
        (
            user_activity_one.to_dict()
            if hasattr(user_activity_one, "to_dict")
            else vars(user_activity_one)
        )
        if user_activity_one
        else user_activity_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_one": user_activity_one},
    }
    return res


async def post_user_activity(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserActivity,
):
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    completion_rate: float = raw_data.completion_rate
    skipped: Union[int, float] = raw_data.skipped
    source: str = raw_data.source
    playback_mode: str = raw_data.playback_mode
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    record_to_be_added = {
        "source": source,
        "skipped": skipped,
        "song_id": song_id,
        "user_id": user_id,
        "played_at_dt": played_at_dt,
        "playback_mode": playback_mode,
        "completion_rate": completion_rate,
    }
    new_user_activity = models.UserActivity(**record_to_be_added)
    db.add(new_user_activity)
    db.commit()
    db.refresh(new_user_activity)
    user_activity_inserted_record = new_user_activity.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_inserted_record": user_activity_inserted_record},
    }
    return res


async def put_user_activity_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserActivityId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    completion_rate: float = raw_data.completion_rate
    skipped: Union[int, float] = raw_data.skipped
    source: str = raw_data.source
    playback_mode: str = raw_data.playback_mode
    played_at_dt: str = convert_to_datetime(raw_data.played_at_dt)

    query = db.query(models.UserActivity)
    query = query.filter(and_(models.UserActivity.id == id))
    user_activity_edited_record = query.first()

    if user_activity_edited_record:
        for key, value in {
            "id": id,
            "source": source,
            "skipped": skipped,
            "song_id": song_id,
            "user_id": user_id,
            "played_at_dt": played_at_dt,
            "playback_mode": playback_mode,
            "completion_rate": completion_rate,
        }.items():
            setattr(user_activity_edited_record, key, value)

        db.commit()

        db.refresh(user_activity_edited_record)

        user_activity_edited_record = (
            user_activity_edited_record.to_dict()
            if hasattr(user_activity_edited_record, "to_dict")
            else vars(user_activity_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_edited_record": user_activity_edited_record},
    }
    return res


async def delete_user_activity_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserActivity)
    query = query.filter(and_(models.UserActivity.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_activity_deleted = record_to_delete.to_dict()
    else:
        user_activity_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_activity_deleted": user_activity_deleted},
    }
    return res


async def put_playlists_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    cover_url: str = raw_data.cover_url
    is_public: Union[int, float] = raw_data.is_public
    is_ai_generated: Union[int, float] = raw_data.is_ai_generated
    song_ids: str = raw_data.song_ids
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))
    playlists_edited_record = query.first()

    if playlists_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "song_ids": song_ids,
            "cover_url": cover_url,
            "is_public": is_public,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "is_ai_generated": is_ai_generated,
        }.items():
            setattr(playlists_edited_record, key, value)

        db.commit()

        db.refresh(playlists_edited_record)

        playlists_edited_record = (
            playlists_edited_record.to_dict()
            if hasattr(playlists_edited_record, "to_dict")
            else vars(playlists_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_edited_record": playlists_edited_record},
    }
    return res


async def get_ai_recommendations(
    request: Request,
    db: Session,
):

    query = db.query(models.AiRecommendations)

    ai_recommendations_all = query.all()
    ai_recommendations_all = (
        [new_data.to_dict() for new_data in ai_recommendations_all]
        if ai_recommendations_all
        else ai_recommendations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_all": ai_recommendations_all},
    }
    return res


async def get_ai_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiRecommendations)
    query = query.filter(and_(models.AiRecommendations.id == id))

    ai_recommendations_one = query.first()

    ai_recommendations_one = (
        (
            ai_recommendations_one.to_dict()
            if hasattr(ai_recommendations_one, "to_dict")
            else vars(ai_recommendations_one)
        )
        if ai_recommendations_one
        else ai_recommendations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_one": ai_recommendations_one},
    }
    return res


async def delete_playlists_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Playlists)
    query = query.filter(and_(models.Playlists.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlists_deleted = record_to_delete.to_dict()
    else:
        playlists_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlists_deleted": playlists_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_push_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.PushNotifications)

    push_notifications_all = query.all()
    push_notifications_all = (
        [new_data.to_dict() for new_data in push_notifications_all]
        if push_notifications_all
        else push_notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"push_notifications_all": push_notifications_all},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_ai_recommendations(
    request: Request,
    db: Session,
    raw_data: schemas.PostAiRecommendations,
):
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    recommendation_type: str = raw_data.recommendation_type
    score: float = raw_data.score
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    record_to_be_added = {
        "score": score,
        "song_id": song_id,
        "user_id": user_id,
        "is_dismissed": is_dismissed,
        "generated_at_dt": generated_at_dt,
        "recommendation_type": recommendation_type,
    }
    new_ai_recommendations = models.AiRecommendations(**record_to_be_added)
    db.add(new_ai_recommendations)
    db.commit()
    db.refresh(new_ai_recommendations)
    ai_recommendations_inserted_record = new_ai_recommendations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "ai_recommendations_inserted_record": ai_recommendations_inserted_record
        },
    }
    return res


async def put_ai_recommendations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAiRecommendationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    recommendation_type: str = raw_data.recommendation_type
    score: float = raw_data.score
    is_dismissed: Union[int, float] = raw_data.is_dismissed
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    query = db.query(models.AiRecommendations)
    query = query.filter(and_(models.AiRecommendations.id == id))
    ai_recommendations_edited_record = query.first()

    if ai_recommendations_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "song_id": song_id,
            "user_id": user_id,
            "is_dismissed": is_dismissed,
            "generated_at_dt": generated_at_dt,
            "recommendation_type": recommendation_type,
        }.items():
            setattr(ai_recommendations_edited_record, key, value)

        db.commit()

        db.refresh(ai_recommendations_edited_record)

        ai_recommendations_edited_record = (
            ai_recommendations_edited_record.to_dict()
            if hasattr(ai_recommendations_edited_record, "to_dict")
            else vars(ai_recommendations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_edited_record": ai_recommendations_edited_record},
    }
    return res


async def delete_ai_recommendations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AiRecommendations)
    query = query.filter(and_(models.AiRecommendations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ai_recommendations_deleted = record_to_delete.to_dict()
    else:
        ai_recommendations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ai_recommendations_deleted": ai_recommendations_deleted},
    }
    return res


async def get_push_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PushNotifications)
    query = query.filter(and_(models.PushNotifications.id == id))

    push_notifications_one = query.first()

    push_notifications_one = (
        (
            push_notifications_one.to_dict()
            if hasattr(push_notifications_one, "to_dict")
            else vars(push_notifications_one)
        )
        if push_notifications_one
        else push_notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"push_notifications_one": push_notifications_one},
    }
    return res


async def post_push_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostPushNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "read_at_dt": read_at_dt,
        "sent_at_dt": sent_at_dt,
        "notification_type": notification_type,
    }
    new_push_notifications = models.PushNotifications(**record_to_be_added)
    db.add(new_push_notifications)
    db.commit()
    db.refresh(new_push_notifications)
    push_notifications_inserted_record = new_push_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "push_notifications_inserted_record": push_notifications_inserted_record
        },
    }
    return res


async def put_push_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPushNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.PushNotifications)
    query = query.filter(and_(models.PushNotifications.id == id))
    push_notifications_edited_record = query.first()

    if push_notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "read_at_dt": read_at_dt,
            "sent_at_dt": sent_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(push_notifications_edited_record, key, value)

        db.commit()

        db.refresh(push_notifications_edited_record)

        push_notifications_edited_record = (
            push_notifications_edited_record.to_dict()
            if hasattr(push_notifications_edited_record, "to_dict")
            else vars(push_notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"push_notifications_edited_record": push_notifications_edited_record},
    }
    return res


async def delete_push_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PushNotifications)
    query = query.filter(and_(models.PushNotifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        push_notifications_deleted = record_to_delete.to_dict()
    else:
        push_notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"push_notifications_deleted": push_notifications_deleted},
    }
    return res


async def get_singers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Singers)
    query = query.filter(and_(models.Singers.id == id))

    singers_one = query.first()

    singers_one = (
        (
            singers_one.to_dict()
            if hasattr(singers_one, "to_dict")
            else vars(singers_one)
        )
        if singers_one
        else singers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singers_one": singers_one},
    }
    return res


async def post_singers(
    request: Request,
    db: Session,
    raw_data: schemas.PostSingers,
):
    youtube_channel_id: str = raw_data.youtube_channel_id
    channel_handle: str = raw_data.channel_handle
    name: str = raw_data.name
    bio: str = raw_data.bio
    banner_url: str = raw_data.banner_url
    avatar_url: str = raw_data.avatar_url
    subscriber_count: Union[int, float] = raw_data.subscriber_count
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "name": name,
        "avatar_url": avatar_url,
        "banner_url": banner_url,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "channel_handle": channel_handle,
        "subscriber_count": subscriber_count,
        "youtube_channel_id": youtube_channel_id,
    }
    new_singers = models.Singers(**record_to_be_added)
    db.add(new_singers)
    db.commit()
    db.refresh(new_singers)
    singers_inserted_record = new_singers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singers_inserted_record": singers_inserted_record},
    }
    return res


async def put_singers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSingersId,
):
    id: str = raw_data.id
    youtube_channel_id: str = raw_data.youtube_channel_id
    channel_handle: str = raw_data.channel_handle
    name: str = raw_data.name
    bio: str = raw_data.bio
    banner_url: str = raw_data.banner_url
    avatar_url: str = raw_data.avatar_url
    subscriber_count: Union[int, float] = raw_data.subscriber_count
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Singers)
    query = query.filter(and_(models.Singers.id == id))
    singers_edited_record = query.first()

    if singers_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "name": name,
            "avatar_url": avatar_url,
            "banner_url": banner_url,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "channel_handle": channel_handle,
            "subscriber_count": subscriber_count,
            "youtube_channel_id": youtube_channel_id,
        }.items():
            setattr(singers_edited_record, key, value)

        db.commit()

        db.refresh(singers_edited_record)

        singers_edited_record = (
            singers_edited_record.to_dict()
            if hasattr(singers_edited_record, "to_dict")
            else vars(singers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singers_edited_record": singers_edited_record},
    }
    return res


async def delete_singers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Singers)
    query = query.filter(and_(models.Singers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        singers_deleted = record_to_delete.to_dict()
    else:
        singers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singers_deleted": singers_deleted},
    }
    return res


async def get_songs(
    request: Request,
    db: Session,
):

    query = db.query(models.Songs)

    songs_all = query.all()
    songs_all = (
        [new_data.to_dict() for new_data in songs_all] if songs_all else songs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"songs_all": songs_all},
    }
    return res


async def get_songs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Songs)
    query = query.filter(and_(models.Songs.id == id))

    songs_one = query.first()

    songs_one = (
        (songs_one.to_dict() if hasattr(songs_one, "to_dict") else vars(songs_one))
        if songs_one
        else songs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"songs_one": songs_one},
    }
    return res


async def post_songs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSongs,
):
    youtube_id: str = raw_data.youtube_id
    title: str = raw_data.title
    singer_name: str = raw_data.singer_name
    singer_id: Union[int, float] = raw_data.singer_id
    channel_id: str = raw_data.channel_id
    thumbnail_url: str = raw_data.thumbnail_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    play_count: Union[int, float] = raw_data.play_count
    is_featured: Union[int, float] = raw_data.is_featured
    is_trending: Union[int, float] = raw_data.is_trending
    is_preloaded: Union[int, float] = raw_data.is_preloaded
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "singer_id": singer_id,
        "channel_id": channel_id,
        "play_count": play_count,
        "youtube_id": youtube_id,
        "is_featured": is_featured,
        "is_trending": is_trending,
        "singer_name": singer_name,
        "is_preloaded": is_preloaded,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "duration_seconds": duration_seconds,
    }
    new_songs = models.Songs(**record_to_be_added)
    db.add(new_songs)
    db.commit()
    db.refresh(new_songs)
    songs_inserted_record = new_songs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"songs_inserted_record": songs_inserted_record},
    }
    return res


async def put_songs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSongsId,
):
    id: str = raw_data.id
    youtube_id: str = raw_data.youtube_id
    title: str = raw_data.title
    singer_name: str = raw_data.singer_name
    singer_id: Union[int, float] = raw_data.singer_id
    channel_id: str = raw_data.channel_id
    thumbnail_url: str = raw_data.thumbnail_url
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    play_count: Union[int, float] = raw_data.play_count
    is_featured: Union[int, float] = raw_data.is_featured
    is_trending: Union[int, float] = raw_data.is_trending
    is_preloaded: Union[int, float] = raw_data.is_preloaded
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Songs)
    query = query.filter(and_(models.Songs.id == id))
    songs_edited_record = query.first()

    if songs_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "singer_id": singer_id,
            "channel_id": channel_id,
            "play_count": play_count,
            "youtube_id": youtube_id,
            "is_featured": is_featured,
            "is_trending": is_trending,
            "singer_name": singer_name,
            "is_preloaded": is_preloaded,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(songs_edited_record, key, value)

        db.commit()

        db.refresh(songs_edited_record)

        songs_edited_record = (
            songs_edited_record.to_dict()
            if hasattr(songs_edited_record, "to_dict")
            else vars(songs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"songs_edited_record": songs_edited_record},
    }
    return res


async def get_playlist_songs(
    request: Request,
    db: Session,
):

    query = db.query(models.PlaylistSongs)

    playlist_songs_all = query.all()
    playlist_songs_all = (
        [new_data.to_dict() for new_data in playlist_songs_all]
        if playlist_songs_all
        else playlist_songs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_songs_all": playlist_songs_all},
    }
    return res


async def delete_songs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Songs)
    query = query.filter(and_(models.Songs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        songs_deleted = record_to_delete.to_dict()
    else:
        songs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"songs_deleted": songs_deleted},
    }
    return res


async def get_playlist_songs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistSongs)
    query = query.filter(and_(models.PlaylistSongs.id == id))

    playlist_songs_one = query.first()

    playlist_songs_one = (
        (
            playlist_songs_one.to_dict()
            if hasattr(playlist_songs_one, "to_dict")
            else vars(playlist_songs_one)
        )
        if playlist_songs_one
        else playlist_songs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_songs_one": playlist_songs_one},
    }
    return res


async def post_playlist_songs(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlaylistSongs,
):
    playlist_id: Union[int, float] = raw_data.playlist_id
    song_id: Union[int, float] = raw_data.song_id
    position: Union[int, float] = raw_data.position
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "song_id": song_id,
        "position": position,
        "added_at_dt": added_at_dt,
        "playlist_id": playlist_id,
    }
    new_playlist_songs = models.PlaylistSongs(**record_to_be_added)
    db.add(new_playlist_songs)
    db.commit()
    db.refresh(new_playlist_songs)
    playlist_songs_inserted_record = new_playlist_songs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_songs_inserted_record": playlist_songs_inserted_record},
    }
    return res


async def put_playlist_songs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlaylistSongsId,
):
    id: str = raw_data.id
    playlist_id: Union[int, float] = raw_data.playlist_id
    song_id: Union[int, float] = raw_data.song_id
    position: Union[int, float] = raw_data.position
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.PlaylistSongs)
    query = query.filter(and_(models.PlaylistSongs.id == id))
    playlist_songs_edited_record = query.first()

    if playlist_songs_edited_record:
        for key, value in {
            "id": id,
            "song_id": song_id,
            "position": position,
            "added_at_dt": added_at_dt,
            "playlist_id": playlist_id,
        }.items():
            setattr(playlist_songs_edited_record, key, value)

        db.commit()

        db.refresh(playlist_songs_edited_record)

        playlist_songs_edited_record = (
            playlist_songs_edited_record.to_dict()
            if hasattr(playlist_songs_edited_record, "to_dict")
            else vars(playlist_songs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_songs_edited_record": playlist_songs_edited_record},
    }
    return res


async def delete_playlist_songs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlaylistSongs)
    query = query.filter(and_(models.PlaylistSongs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        playlist_songs_deleted = record_to_delete.to_dict()
    else:
        playlist_songs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"playlist_songs_deleted": playlist_songs_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    photo_url: str = raw_data.photo_url
    audio_mode_enabled: Union[int, float] = raw_data.audio_mode_enabled
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    favorite_singers: str = raw_data.favorite_singers
    total_songs_played: Union[int, float] = raw_data.total_songs_played
    total_hours_listened: float = raw_data.total_hours_listened
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "photo_url": photo_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "favorite_singers": favorite_singers,
        "audio_mode_enabled": audio_mode_enabled,
        "total_songs_played": total_songs_played,
        "total_hours_listened": total_hours_listened,
        "notifications_enabled": notifications_enabled,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    photo_url: str = raw_data.photo_url
    audio_mode_enabled: Union[int, float] = raw_data.audio_mode_enabled
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    favorite_singers: str = raw_data.favorite_singers
    total_songs_played: Union[int, float] = raw_data.total_songs_played
    total_hours_listened: float = raw_data.total_hours_listened
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "photo_url": photo_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "favorite_singers": favorite_singers,
            "audio_mode_enabled": audio_mode_enabled,
            "total_songs_played": total_songs_played,
            "total_hours_listened": total_hours_listened,
            "notifications_enabled": notifications_enabled,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_related_singers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RelatedSingers)
    query = query.filter(and_(models.RelatedSingers.id == id))

    related_singers_one = query.first()

    related_singers_one = (
        (
            related_singers_one.to_dict()
            if hasattr(related_singers_one, "to_dict")
            else vars(related_singers_one)
        )
        if related_singers_one
        else related_singers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"related_singers_one": related_singers_one},
    }
    return res


async def post_related_singers(
    request: Request,
    db: Session,
    raw_data: schemas.PostRelatedSingers,
):
    singer_id: Union[int, float] = raw_data.singer_id
    related_singer_id: Union[int, float] = raw_data.related_singer_id
    relevance_score: float = raw_data.relevance_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "singer_id": singer_id,
        "created_at_dt": created_at_dt,
        "relevance_score": relevance_score,
        "related_singer_id": related_singer_id,
    }
    new_related_singers = models.RelatedSingers(**record_to_be_added)
    db.add(new_related_singers)
    db.commit()
    db.refresh(new_related_singers)
    related_singers_inserted_record = new_related_singers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"related_singers_inserted_record": related_singers_inserted_record},
    }
    return res


async def put_related_singers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRelatedSingersId,
):
    id: str = raw_data.id
    singer_id: Union[int, float] = raw_data.singer_id
    related_singer_id: Union[int, float] = raw_data.related_singer_id
    relevance_score: float = raw_data.relevance_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RelatedSingers)
    query = query.filter(and_(models.RelatedSingers.id == id))
    related_singers_edited_record = query.first()

    if related_singers_edited_record:
        for key, value in {
            "id": id,
            "singer_id": singer_id,
            "created_at_dt": created_at_dt,
            "relevance_score": relevance_score,
            "related_singer_id": related_singer_id,
        }.items():
            setattr(related_singers_edited_record, key, value)

        db.commit()

        db.refresh(related_singers_edited_record)

        related_singers_edited_record = (
            related_singers_edited_record.to_dict()
            if hasattr(related_singers_edited_record, "to_dict")
            else vars(related_singers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"related_singers_edited_record": related_singers_edited_record},
    }
    return res


async def delete_related_singers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RelatedSingers)
    query = query.filter(and_(models.RelatedSingers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        related_singers_deleted = record_to_delete.to_dict()
    else:
        related_singers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"related_singers_deleted": related_singers_deleted},
    }
    return res


async def get_singer_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.SingerFollows)

    singer_follows_all = query.all()
    singer_follows_all = (
        [new_data.to_dict() for new_data in singer_follows_all]
        if singer_follows_all
        else singer_follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singer_follows_all": singer_follows_all},
    }
    return res


async def get_singer_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SingerFollows)
    query = query.filter(and_(models.SingerFollows.id == id))

    singer_follows_one = query.first()

    singer_follows_one = (
        (
            singer_follows_one.to_dict()
            if hasattr(singer_follows_one, "to_dict")
            else vars(singer_follows_one)
        )
        if singer_follows_one
        else singer_follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singer_follows_one": singer_follows_one},
    }
    return res


async def post_singer_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostSingerFollows,
):
    user_id: Union[int, float] = raw_data.user_id
    singer_id: Union[int, float] = raw_data.singer_id
    followed_at_dt: str = convert_to_datetime(raw_data.followed_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "singer_id": singer_id,
        "followed_at_dt": followed_at_dt,
    }
    new_singer_follows = models.SingerFollows(**record_to_be_added)
    db.add(new_singer_follows)
    db.commit()
    db.refresh(new_singer_follows)
    singer_follows_inserted_record = new_singer_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singer_follows_inserted_record": singer_follows_inserted_record},
    }
    return res


async def put_singer_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSingerFollowsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    singer_id: Union[int, float] = raw_data.singer_id
    followed_at_dt: str = convert_to_datetime(raw_data.followed_at_dt)

    query = db.query(models.SingerFollows)
    query = query.filter(and_(models.SingerFollows.id == id))
    singer_follows_edited_record = query.first()

    if singer_follows_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "singer_id": singer_id,
            "followed_at_dt": followed_at_dt,
        }.items():
            setattr(singer_follows_edited_record, key, value)

        db.commit()

        db.refresh(singer_follows_edited_record)

        singer_follows_edited_record = (
            singer_follows_edited_record.to_dict()
            if hasattr(singer_follows_edited_record, "to_dict")
            else vars(singer_follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singer_follows_edited_record": singer_follows_edited_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ6YWlkcGFoYXQ5OTUzQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImY4Zjg2OGY4ZmNjMTQ3N2VhZjQ1ZDM4NGM4MTgwYTkxIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk1kLlphaWQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIwMTczOTUsICJleHBpcnlfdGltZSI6IDE3ODIwMTczOTV9cCnn48NGj2s2kXMJhhEFayBqVdr8DjsGR91Mf_fnAR7PCPrhGcVcQ34WTY2AAC6LTjNQfaOUt8Gw65qCF91lAA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_3433d8ecde994773b77ad51acb60e19d",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_favorites(
    request: Request,
    db: Session,
):

    query = db.query(models.Favorites)

    favorites_all = query.all()
    favorites_all = (
        [new_data.to_dict() for new_data in favorites_all]
        if favorites_all
        else favorites_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_all": favorites_all},
    }
    return res


async def get_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    favorites_one = query.first()

    favorites_one = (
        (
            favorites_one.to_dict()
            if hasattr(favorites_one, "to_dict")
            else vars(favorites_one)
        )
        if favorites_one
        else favorites_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_one": favorites_one},
    }
    return res


async def post_favorites(
    request: Request,
    db: Session,
    raw_data: schemas.PostFavorites,
):
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "song_id": song_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_favorites = models.Favorites(**record_to_be_added)
    db.add(new_favorites)
    db.commit()
    db.refresh(new_favorites)
    favorites_inserted_record = new_favorites.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_inserted_record": favorites_inserted_record},
    }
    return res


async def put_favorites_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFavoritesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))
    favorites_edited_record = query.first()

    if favorites_edited_record:
        for key, value in {
            "id": id,
            "song_id": song_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(favorites_edited_record, key, value)

        db.commit()

        db.refresh(favorites_edited_record)

        favorites_edited_record = (
            favorites_edited_record.to_dict()
            if hasattr(favorites_edited_record, "to_dict")
            else vars(favorites_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_edited_record": favorites_edited_record},
    }
    return res


async def delete_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Favorites)
    query = query.filter(and_(models.Favorites.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        favorites_deleted = record_to_delete.to_dict()
    else:
        favorites_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"favorites_deleted": favorites_deleted},
    }
    return res


async def get_watch_history(
    request: Request,
    db: Session,
):

    query = db.query(models.WatchHistory)

    watch_history_all = query.all()
    watch_history_all = (
        [new_data.to_dict() for new_data in watch_history_all]
        if watch_history_all
        else watch_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watch_history_all": watch_history_all},
    }
    return res


async def get_watch_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WatchHistory)
    query = query.filter(and_(models.WatchHistory.id == id))

    watch_history_one = query.first()

    watch_history_one = (
        (
            watch_history_one.to_dict()
            if hasattr(watch_history_one, "to_dict")
            else vars(watch_history_one)
        )
        if watch_history_one
        else watch_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watch_history_one": watch_history_one},
    }
    return res


async def post_watch_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostWatchHistory,
):
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    watched_at_dt: str = convert_to_datetime(raw_data.watched_at_dt)
    playback_mode: str = raw_data.playback_mode
    completion_rate: float = raw_data.completion_rate

    record_to_be_added = {
        "song_id": song_id,
        "user_id": user_id,
        "playback_mode": playback_mode,
        "watched_at_dt": watched_at_dt,
        "completion_rate": completion_rate,
    }
    new_watch_history = models.WatchHistory(**record_to_be_added)
    db.add(new_watch_history)
    db.commit()
    db.refresh(new_watch_history)
    watch_history_inserted_record = new_watch_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watch_history_inserted_record": watch_history_inserted_record},
    }
    return res


async def put_watch_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWatchHistoryId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    song_id: Union[int, float] = raw_data.song_id
    watched_at_dt: str = convert_to_datetime(raw_data.watched_at_dt)
    playback_mode: str = raw_data.playback_mode
    completion_rate: float = raw_data.completion_rate

    query = db.query(models.WatchHistory)
    query = query.filter(and_(models.WatchHistory.id == id))
    watch_history_edited_record = query.first()

    if watch_history_edited_record:
        for key, value in {
            "id": id,
            "song_id": song_id,
            "user_id": user_id,
            "playback_mode": playback_mode,
            "watched_at_dt": watched_at_dt,
            "completion_rate": completion_rate,
        }.items():
            setattr(watch_history_edited_record, key, value)

        db.commit()

        db.refresh(watch_history_edited_record)

        watch_history_edited_record = (
            watch_history_edited_record.to_dict()
            if hasattr(watch_history_edited_record, "to_dict")
            else vars(watch_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watch_history_edited_record": watch_history_edited_record},
    }
    return res


async def delete_watch_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WatchHistory)
    query = query.filter(and_(models.WatchHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        watch_history_deleted = record_to_delete.to_dict()
    else:
        watch_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"watch_history_deleted": watch_history_deleted},
    }
    return res


async def delete_singer_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SingerFollows)
    query = query.filter(and_(models.SingerFollows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        singer_follows_deleted = record_to_delete.to_dict()
    else:
        singer_follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"singer_follows_deleted": singer_follows_deleted},
    }
    return res


async def delete_search_queries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SearchQueries)
    query = query.filter(and_(models.SearchQueries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        search_queries_deleted = record_to_delete.to_dict()
    else:
        search_queries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"search_queries_deleted": search_queries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """VYTbaSVhCiW3UMW0FFJImLvG_iQZw33IiSyh5EV1FgE="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """VYTbaSVhCiW3UMW0FFJImLvG_iQZw33IiSyh5EV1FgE=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
