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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    last_login_at_dt: str = convert_to_datetime(raw_data.last_login_at_dt)

    record_to_be_added = {"user_id": user_id, "last_login_at_dt": last_login_at_dt}
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def get_contact_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ContactMessages)

    contact_messages_all = query.all()
    contact_messages_all = (
        [new_data.to_dict() for new_data in contact_messages_all]
        if contact_messages_all
        else contact_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_all": contact_messages_all},
    }
    return res


async def get_contact_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactMessages)
    query = query.filter(and_(models.ContactMessages.id == id))

    contact_messages_one = query.first()

    contact_messages_one = (
        (
            contact_messages_one.to_dict()
            if hasattr(contact_messages_one, "to_dict")
            else vars(contact_messages_one)
        )
        if contact_messages_one
        else contact_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_one": contact_messages_one},
    }
    return res


async def post_contact_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostContactMessages,
):
    sender_name: str = raw_data.sender_name
    sender_email: str = raw_data.sender_email
    message_body: str = raw_data.message_body
    read_status: Union[int, float] = raw_data.read_status
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)

    record_to_be_added = {
        "read_status": read_status,
        "sender_name": sender_name,
        "message_body": message_body,
        "sender_email": sender_email,
        "submitted_at_dt": submitted_at_dt,
    }
    new_contact_messages = models.ContactMessages(**record_to_be_added)
    db.add(new_contact_messages)
    db.commit()
    db.refresh(new_contact_messages)
    contact_messages_inserted_record = new_contact_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_inserted_record": contact_messages_inserted_record},
    }
    return res


async def put_contact_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutContactMessagesId,
):
    id: str = raw_data.id
    sender_name: str = raw_data.sender_name
    sender_email: str = raw_data.sender_email
    message_body: str = raw_data.message_body
    read_status: Union[int, float] = raw_data.read_status
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)

    query = db.query(models.ContactMessages)
    query = query.filter(and_(models.ContactMessages.id == id))
    contact_messages_edited_record = query.first()

    if contact_messages_edited_record:
        for key, value in {
            "id": id,
            "read_status": read_status,
            "sender_name": sender_name,
            "message_body": message_body,
            "sender_email": sender_email,
            "submitted_at_dt": submitted_at_dt,
        }.items():
            setattr(contact_messages_edited_record, key, value)

        db.commit()

        db.refresh(contact_messages_edited_record)

        contact_messages_edited_record = (
            contact_messages_edited_record.to_dict()
            if hasattr(contact_messages_edited_record, "to_dict")
            else vars(contact_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_edited_record": contact_messages_edited_record},
    }
    return res


async def get_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.Settings)

    settings_all = query.all()
    settings_all = (
        [new_data.to_dict() for new_data in settings_all]
        if settings_all
        else settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_all": settings_all},
    }
    return res


async def get_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Settings)
    query = query.filter(and_(models.Settings.id == id))

    settings_one = query.first()

    settings_one = (
        (
            settings_one.to_dict()
            if hasattr(settings_one, "to_dict")
            else vars(settings_one)
        )
        if settings_one
        else settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_one": settings_one},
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


async def get_social_links(
    request: Request,
    db: Session,
):

    query = db.query(models.SocialLinks)

    social_links_all = query.all()
    social_links_all = (
        [new_data.to_dict() for new_data in social_links_all]
        if social_links_all
        else social_links_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_links_all": social_links_all},
    }
    return res


async def get_social_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SocialLinks)
    query = query.filter(and_(models.SocialLinks.id == id))

    social_links_one = query.first()

    social_links_one = (
        (
            social_links_one.to_dict()
            if hasattr(social_links_one, "to_dict")
            else vars(social_links_one)
        )
        if social_links_one
        else social_links_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_links_one": social_links_one},
    }
    return res


async def post_social_links(
    request: Request,
    db: Session,
    raw_data: schemas.PostSocialLinks,
):
    profile_id: Union[int, float] = raw_data.profile_id
    platform_name: str = raw_data.platform_name
    url: str = raw_data.url
    icon_identifier: str = raw_data.icon_identifier
    display_sequence: Union[int, float] = raw_data.display_sequence
    active_status: Union[int, float] = raw_data.active_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "url": url,
        "profile_id": profile_id,
        "active_status": active_status,
        "created_at_dt": created_at_dt,
        "platform_name": platform_name,
        "updated_at_dt": updated_at_dt,
        "icon_identifier": icon_identifier,
        "display_sequence": display_sequence,
    }
    new_social_links = models.SocialLinks(**record_to_be_added)
    db.add(new_social_links)
    db.commit()
    db.refresh(new_social_links)
    social_links_inserted_record = new_social_links.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_links_inserted_record": social_links_inserted_record},
    }
    return res


async def put_social_links_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSocialLinksId,
):
    id: str = raw_data.id
    profile_id: Union[int, float] = raw_data.profile_id
    platform_name: str = raw_data.platform_name
    url: str = raw_data.url
    icon_identifier: str = raw_data.icon_identifier
    display_sequence: Union[int, float] = raw_data.display_sequence
    active_status: Union[int, float] = raw_data.active_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SocialLinks)
    query = query.filter(and_(models.SocialLinks.id == id))
    social_links_edited_record = query.first()

    if social_links_edited_record:
        for key, value in {
            "id": id,
            "url": url,
            "profile_id": profile_id,
            "active_status": active_status,
            "created_at_dt": created_at_dt,
            "platform_name": platform_name,
            "updated_at_dt": updated_at_dt,
            "icon_identifier": icon_identifier,
            "display_sequence": display_sequence,
        }.items():
            setattr(social_links_edited_record, key, value)

        db.commit()

        db.refresh(social_links_edited_record)

        social_links_edited_record = (
            social_links_edited_record.to_dict()
            if hasattr(social_links_edited_record, "to_dict")
            else vars(social_links_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_links_edited_record": social_links_edited_record},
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
    name: str = raw_data.name
    title: str = raw_data.title
    bio: str = raw_data.bio
    tagline: str = raw_data.tagline
    avatar_url: str = raw_data.avatar_url
    theme_accent_color: str = raw_data.theme_accent_color
    published_status: Union[int, float] = raw_data.published_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "name": name,
        "title": title,
        "tagline": tagline,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "published_status": published_status,
        "theme_accent_color": theme_accent_color,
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
    name: str = raw_data.name
    title: str = raw_data.title
    bio: str = raw_data.bio
    tagline: str = raw_data.tagline
    avatar_url: str = raw_data.avatar_url
    theme_accent_color: str = raw_data.theme_accent_color
    published_status: Union[int, float] = raw_data.published_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "name": name,
            "title": title,
            "tagline": tagline,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "published_status": published_status,
            "theme_accent_color": theme_accent_color,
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


async def post_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    booking_url: str = raw_data.booking_url
    contact_email: str = raw_data.contact_email
    visibility_status: Union[int, float] = raw_data.visibility_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "booking_url": booking_url,
        "contact_email": contact_email,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "visibility_status": visibility_status,
    }
    new_settings = models.Settings(**record_to_be_added)
    db.add(new_settings)
    db.commit()
    db.refresh(new_settings)
    settings_inserted_record = new_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_inserted_record": settings_inserted_record},
    }
    return res


async def put_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    booking_url: str = raw_data.booking_url
    contact_email: str = raw_data.contact_email
    visibility_status: Union[int, float] = raw_data.visibility_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Settings)
    query = query.filter(and_(models.Settings.id == id))
    settings_edited_record = query.first()

    if settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "booking_url": booking_url,
            "contact_email": contact_email,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "visibility_status": visibility_status,
        }.items():
            setattr(settings_edited_record, key, value)

        db.commit()

        db.refresh(settings_edited_record)

        settings_edited_record = (
            settings_edited_record.to_dict()
            if hasattr(settings_edited_record, "to_dict")
            else vars(settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_edited_record": settings_edited_record},
    }
    return res


async def delete_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Settings)
    query = query.filter(and_(models.Settings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        settings_deleted = record_to_delete.to_dict()
    else:
        settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"settings_deleted": settings_deleted},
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
            """7Igx14EuDB_9ZuWbr5Njkh9Onsm2IEn7VY-DUWxA4js=""",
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


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    last_login_at_dt: str = convert_to_datetime(raw_data.last_login_at_dt)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "last_login_at_dt": last_login_at_dt,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def delete_social_links_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SocialLinks)
    query = query.filter(and_(models.SocialLinks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        social_links_deleted = record_to_delete.to_dict()
    else:
        social_links_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"social_links_deleted": social_links_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyYWh1bC5rYXRoYXlhdCsxMUBub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiYTM1MDE4MjdhZjNhNDRiOGIyZjI2Njg3NWRkMTFlN2MiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExMyIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiYTM1MDE4MjdhZjNhNDRiOGIyZjI2Njg3NWRkMTFlN2MiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIxMjQ4NTQsICJleHBpcnlfdGltZSI6IDE3ODIxMjQ4NTR9XlRM-4JVTqGPqexlPXgXV5qGp0TarF0pnkAzokXS7yunUufvyY32Cyqvr5i3ZXTBBRnxUxt3ujjPG1WxWj_PAg",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_33b9bbee04ab4c61b946d562ee789a21",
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

    secret_key = """7Igx14EuDB_9ZuWbr5Njkh9Onsm2IEn7VY-DUWxA4js="""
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


async def delete_contact_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ContactMessages)
    query = query.filter(and_(models.ContactMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        contact_messages_deleted = record_to_delete.to_dict()
    else:
        contact_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"contact_messages_deleted": contact_messages_deleted},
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

    secret_key = """7Igx14EuDB_9ZuWbr5Njkh9Onsm2IEn7VY-DUWxA4js="""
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
