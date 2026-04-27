from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Devices(BaseModel):
    ip_address: Optional[str]=None
    mac_address: Optional[str]=None
    hostname: Optional[str]=None
    is_trusted: Optional[Union[int, float]]=None
    last_seen_dt: Optional[Any]=None


class ReadDevices(BaseModel):
    ip_address: Optional[str]=None
    mac_address: Optional[str]=None
    hostname: Optional[str]=None
    is_trusted: Optional[Union[int, float]]=None
    last_seen_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TrafficSnapshots(BaseModel):
    device_id: Optional[Union[int, float]]=None
    bytes_sent: Optional[Union[int, float]]=None
    bytes_received: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None


class ReadTrafficSnapshots(BaseModel):
    device_id: Optional[Union[int, float]]=None
    bytes_sent: Optional[Union[int, float]]=None
    bytes_received: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AlertRules(BaseModel):
    name: Optional[str]=None
    rule_type: Optional[str]=None
    threshold_value: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadAlertRules(BaseModel):
    name: Optional[str]=None
    rule_type: Optional[str]=None
    threshold_value: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AlertEvents(BaseModel):
    alert_rule_id: Optional[Union[int, float]]=None
    device_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    triggered_at_dt: Optional[Any]=None


class ReadAlertEvents(BaseModel):
    alert_rule_id: Optional[Union[int, float]]=None
    device_id: Optional[Union[int, float]]=None
    message: Optional[str]=None
    triggered_at_dt: Optional[Any]=None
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



class PostDevices(BaseModel):
    ip_address: Optional[str]=None
    mac_address: Optional[str]=None
    hostname: Optional[str]=None
    is_trusted: Optional[int]=None
    last_seen_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDevicesId(BaseModel):
    id: int = Field(...)
    ip_address: Optional[str]=None
    mac_address: Optional[str]=None
    hostname: Optional[str]=None
    is_trusted: Optional[int]=None
    last_seen_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: int = Field(...)
    email: Optional[str]=None
    password: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAlertEvents(BaseModel):
    alert_rule_id: Optional[int]=None
    device_id: Optional[int]=None
    message: Optional[str]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAlertEventsId(BaseModel):
    id: int = Field(...)
    alert_rule_id: Optional[int]=None
    device_id: Optional[int]=None
    message: Optional[str]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAlertRules(BaseModel):
    name: Optional[str]=None
    rule_type: Optional[str]=None
    threshold_value: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAlertRulesId(BaseModel):
    id: int = Field(...)
    name: Optional[str]=None
    rule_type: Optional[str]=None
    threshold_value: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrafficSnapshots(BaseModel):
    device_id: Optional[int]=None
    bytes_sent: Optional[int]=None
    bytes_received: Optional[int]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTrafficSnapshotsId(BaseModel):
    id: int = Field(...)
    device_id: Optional[int]=None
    bytes_sent: Optional[int]=None
    bytes_received: Optional[int]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDevicesIdQueryParams(BaseModel):
    """Query parameter validation for get_devices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDevicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_devices_id"""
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


class GetAlertEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_alert_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlertEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_alert_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAlertRulesIdQueryParams(BaseModel):
    """Query parameter validation for get_alert_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAlertRulesIdQueryParams(BaseModel):
    """Query parameter validation for delete_alert_rules_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTrafficSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_traffic_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTrafficSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_traffic_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
