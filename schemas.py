from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ContactMessages(BaseModel):
    sender_name: str
    sender_email: str
    message_body: str
    read_status: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[Any]=None


class ReadContactMessages(BaseModel):
    sender_name: str
    sender_email: str
    message_body: str
    read_status: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    title: Optional[str]=None
    bio: Optional[str]=None
    tagline: Optional[str]=None
    avatar_url: Optional[str]=None
    theme_accent_color: Optional[str]=None
    published_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    title: Optional[str]=None
    bio: Optional[str]=None
    tagline: Optional[str]=None
    avatar_url: Optional[str]=None
    theme_accent_color: Optional[str]=None
    published_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Settings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    booking_url: Optional[str]=None
    contact_email: Optional[str]=None
    visibility_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    booking_url: Optional[str]=None
    contact_email: Optional[str]=None
    visibility_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SocialLinks(BaseModel):
    profile_id: Optional[Union[int, float]]=None
    platform_name: str
    url: str
    icon_identifier: Optional[str]=None
    display_sequence: Optional[Union[int, float]]=None
    active_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSocialLinks(BaseModel):
    profile_id: Optional[Union[int, float]]=None
    platform_name: str
    url: str
    icon_identifier: Optional[str]=None
    display_sequence: Optional[Union[int, float]]=None
    active_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    last_login_at_dt: Optional[Any]=None


class ReadUserPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    last_login_at_dt: Optional[Any]=None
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




class PostUserPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    last_login_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostContactMessages(BaseModel):
    sender_name: str = Field(..., max_length=100)
    sender_email: str = Field(..., max_length=255)
    message_body: str = Field(..., max_length=100)
    read_status: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutContactMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    sender_name: str = Field(..., max_length=100)
    sender_email: str = Field(..., max_length=255)
    message_body: str = Field(..., max_length=100)
    read_status: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[str]=None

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



class PostSocialLinks(BaseModel):
    profile_id: Optional[Union[int, float]]=None
    platform_name: str = Field(..., max_length=50)
    url: str = Field(..., max_length=100)
    icon_identifier: Optional[str]=None
    display_sequence: Optional[Union[int, float]]=None
    active_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSocialLinksId(BaseModel):
    id: str = Field(..., max_length=100)
    profile_id: Optional[Union[int, float]]=None
    platform_name: str = Field(..., max_length=50)
    url: str = Field(..., max_length=100)
    icon_identifier: Optional[str]=None
    display_sequence: Optional[Union[int, float]]=None
    active_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    title: Optional[str]=None
    bio: Optional[str]=None
    tagline: Optional[str]=None
    avatar_url: Optional[str]=None
    theme_accent_color: Optional[str]=None
    published_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    title: Optional[str]=None
    bio: Optional[str]=None
    tagline: Optional[str]=None
    avatar_url: Optional[str]=None
    theme_accent_color: Optional[str]=None
    published_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSettings(BaseModel):
    user_id: Optional[Union[int, float]]=None
    booking_url: Optional[str]=None
    contact_email: Optional[str]=None
    visibility_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    booking_url: Optional[str]=None
    contact_email: Optional[str]=None
    visibility_status: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    last_login_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetContactMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_contact_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_settings_id"""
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


class GetSocialLinksIdQueryParams(BaseModel):
    """Query parameter validation for get_social_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSocialLinksIdQueryParams(BaseModel):
    """Query parameter validation for delete_social_links_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteContactMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_contact_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
