from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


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


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJpdHptZS53b3JrQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImI0YjQ3MDU2ZDc4ODQ4NGY4MDI5OTlmYTM4NGEzMzMwIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIml0em1lIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc3ODY3NTA5LCAiZXhwaXJ5X3RpbWUiOiAxNzc3ODY3NTA5fayRpVuhvEI9SWAikmkWiAXDmgqXoxTO1toEU_XDbmw3XqLVvb674y_j6nyjL9L7jJJErJrXSpDyc-PVgOmsgQw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c23c28d8d0eb4d83b3786207ad00a389",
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

    secret_key = """0uV1u5GwqcGtTF2zIVeX2QSwfEjgk65NUkC7Q4s9WJY="""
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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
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

    secret_key = """0uV1u5GwqcGtTF2zIVeX2QSwfEjgk65NUkC7Q4s9WJY="""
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


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization").replace("Bearer ", "")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """0uV1u5GwqcGtTF2zIVeX2QSwfEjgk65NUkC7Q4s9WJY=""",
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


async def get_devices(request: Request, db: Session):

    query = db.query(models.Devices)

    devices_all = query.all()
    devices_all = (
        [new_data.to_dict() for new_data in devices_all] if devices_all else devices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_all": devices_all},
    }
    return res


async def get_devices_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Devices)
    query = query.filter(and_(models.Devices.id == id))

    devices_one = query.first()

    devices_one = (
        (
            devices_one.to_dict()
            if hasattr(devices_one, "to_dict")
            else vars(devices_one)
        )
        if devices_one
        else devices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_one": devices_one},
    }
    return res


async def post_devices(
    request: Request,
    db: Session,
    raw_data: schemas.PostDevices,
):
    ip_address: str = raw_data.ip_address
    mac_address: str = raw_data.mac_address
    hostname: str = raw_data.hostname
    is_trusted: Union[int, float] = raw_data.is_trusted
    last_seen_dt: str = convert_to_datetime(raw_data.last_seen_dt)

    record_to_be_added = {
        "hostname": hostname,
        "ip_address": ip_address,
        "is_trusted": is_trusted,
        "mac_address": mac_address,
        "last_seen_dt": last_seen_dt,
    }
    new_devices = models.Devices(**record_to_be_added)
    db.add(new_devices)
    db.commit()
    db.refresh(new_devices)
    devices_inserted_record = new_devices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_inserted_record": devices_inserted_record},
    }
    return res


async def put_devices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDevicesId,
):
    id: Union[int, float] = raw_data.id
    ip_address: str = raw_data.ip_address
    mac_address: str = raw_data.mac_address
    hostname: str = raw_data.hostname
    is_trusted: Union[int, float] = raw_data.is_trusted
    last_seen_dt: str = convert_to_datetime(raw_data.last_seen_dt)

    query = db.query(models.Devices)
    query = query.filter(and_(models.Devices.id == id))
    devices_edited_record = query.first()

    if devices_edited_record:
        for key, value in {
            "id": id,
            "hostname": hostname,
            "ip_address": ip_address,
            "is_trusted": is_trusted,
            "mac_address": mac_address,
            "last_seen_dt": last_seen_dt,
        }.items():
            setattr(devices_edited_record, key, value)

        db.commit()

        db.refresh(devices_edited_record)

        devices_edited_record = (
            devices_edited_record.to_dict()
            if hasattr(devices_edited_record, "to_dict")
            else vars(devices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_edited_record": devices_edited_record},
    }
    return res


async def delete_devices_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Devices)
    query = query.filter(and_(models.Devices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        devices_deleted = record_to_delete.to_dict()
    else:
        devices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"devices_deleted": devices_deleted},
    }
    return res


async def get_users(request: Request, db: Session):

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


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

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
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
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
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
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


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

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


async def get_alert_events(request: Request, db: Session):

    query = db.query(models.AlertEvents)

    alert_events_all = query.all()
    alert_events_all = (
        [new_data.to_dict() for new_data in alert_events_all]
        if alert_events_all
        else alert_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_events_all": alert_events_all},
    }
    return res


async def get_alert_events_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.AlertEvents)
    query = query.filter(and_(models.AlertEvents.id == id))

    alert_events_one = query.first()

    alert_events_one = (
        (
            alert_events_one.to_dict()
            if hasattr(alert_events_one, "to_dict")
            else vars(alert_events_one)
        )
        if alert_events_one
        else alert_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_events_one": alert_events_one},
    }
    return res


async def post_alert_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlertEvents,
):
    alert_rule_id: Union[int, float] = raw_data.alert_rule_id
    device_id: Union[int, float] = raw_data.device_id
    message: str = raw_data.message
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    record_to_be_added = {
        "message": message,
        "device_id": device_id,
        "alert_rule_id": alert_rule_id,
        "triggered_at_dt": triggered_at_dt,
    }
    new_alert_events = models.AlertEvents(**record_to_be_added)
    db.add(new_alert_events)
    db.commit()
    db.refresh(new_alert_events)
    alert_events_inserted_record = new_alert_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_events_inserted_record": alert_events_inserted_record},
    }
    return res


async def put_alert_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlertEventsId,
):
    id: Union[int, float] = raw_data.id
    alert_rule_id: Union[int, float] = raw_data.alert_rule_id
    device_id: Union[int, float] = raw_data.device_id
    message: str = raw_data.message
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    query = db.query(models.AlertEvents)
    query = query.filter(and_(models.AlertEvents.id == id))
    alert_events_edited_record = query.first()

    if alert_events_edited_record:
        for key, value in {
            "id": id,
            "message": message,
            "device_id": device_id,
            "alert_rule_id": alert_rule_id,
            "triggered_at_dt": triggered_at_dt,
        }.items():
            setattr(alert_events_edited_record, key, value)

        db.commit()

        db.refresh(alert_events_edited_record)

        alert_events_edited_record = (
            alert_events_edited_record.to_dict()
            if hasattr(alert_events_edited_record, "to_dict")
            else vars(alert_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_events_edited_record": alert_events_edited_record},
    }
    return res


async def delete_alert_events_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.AlertEvents)
    query = query.filter(and_(models.AlertEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alert_events_deleted = record_to_delete.to_dict()
    else:
        alert_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_events_deleted": alert_events_deleted},
    }
    return res


async def get_alert_rules(request: Request, db: Session):

    query = db.query(models.AlertRules)

    alert_rules_all = query.all()
    alert_rules_all = (
        [new_data.to_dict() for new_data in alert_rules_all]
        if alert_rules_all
        else alert_rules_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_rules_all": alert_rules_all},
    }
    return res


async def get_alert_rules_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.AlertRules)
    query = query.filter(and_(models.AlertRules.id == id))

    alert_rules_one = query.first()

    alert_rules_one = (
        (
            alert_rules_one.to_dict()
            if hasattr(alert_rules_one, "to_dict")
            else vars(alert_rules_one)
        )
        if alert_rules_one
        else alert_rules_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_rules_one": alert_rules_one},
    }
    return res


async def post_alert_rules(
    request: Request,
    db: Session,
    raw_data: schemas.PostAlertRules,
):
    name: str = raw_data.name
    rule_type: str = raw_data.rule_type
    threshold_value: float = raw_data.threshold_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "rule_type": rule_type,
        "created_at_dt": created_at_dt,
        "threshold_value": threshold_value,
    }
    new_alert_rules = models.AlertRules(**record_to_be_added)
    db.add(new_alert_rules)
    db.commit()
    db.refresh(new_alert_rules)
    alert_rules_inserted_record = new_alert_rules.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_rules_inserted_record": alert_rules_inserted_record},
    }
    return res


async def put_alert_rules_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAlertRulesId,
):
    id: Union[int, float] = raw_data.id
    name: str = raw_data.name
    rule_type: str = raw_data.rule_type
    threshold_value: float = raw_data.threshold_value
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AlertRules)
    query = query.filter(and_(models.AlertRules.id == id))
    alert_rules_edited_record = query.first()

    if alert_rules_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rule_type": rule_type,
            "created_at_dt": created_at_dt,
            "threshold_value": threshold_value,
        }.items():
            setattr(alert_rules_edited_record, key, value)

        db.commit()

        db.refresh(alert_rules_edited_record)

        alert_rules_edited_record = (
            alert_rules_edited_record.to_dict()
            if hasattr(alert_rules_edited_record, "to_dict")
            else vars(alert_rules_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_rules_edited_record": alert_rules_edited_record},
    }
    return res


async def delete_alert_rules_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.AlertRules)
    query = query.filter(and_(models.AlertRules.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        alert_rules_deleted = record_to_delete.to_dict()
    else:
        alert_rules_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"alert_rules_deleted": alert_rules_deleted},
    }
    return res


async def get_traffic_snapshots(request: Request, db: Session):

    query = db.query(models.TrafficSnapshots)

    traffic_snapshots_all = query.all()
    traffic_snapshots_all = (
        [new_data.to_dict() for new_data in traffic_snapshots_all]
        if traffic_snapshots_all
        else traffic_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"traffic_snapshots_all": traffic_snapshots_all},
    }
    return res


async def get_traffic_snapshots_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.TrafficSnapshots)
    query = query.filter(and_(models.TrafficSnapshots.id == id))

    traffic_snapshots_one = query.first()

    traffic_snapshots_one = (
        (
            traffic_snapshots_one.to_dict()
            if hasattr(traffic_snapshots_one, "to_dict")
            else vars(traffic_snapshots_one)
        )
        if traffic_snapshots_one
        else traffic_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"traffic_snapshots_one": traffic_snapshots_one},
    }
    return res


async def post_traffic_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrafficSnapshots,
):
    device_id: Union[int, float] = raw_data.device_id
    bytes_sent: Union[int, float] = raw_data.bytes_sent
    bytes_received: Union[int, float] = raw_data.bytes_received
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "device_id": device_id,
        "bytes_sent": bytes_sent,
        "bytes_received": bytes_received,
        "recorded_at_dt": recorded_at_dt,
    }
    new_traffic_snapshots = models.TrafficSnapshots(**record_to_be_added)
    db.add(new_traffic_snapshots)
    db.commit()
    db.refresh(new_traffic_snapshots)
    traffic_snapshots_inserted_record = new_traffic_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "traffic_snapshots_inserted_record": traffic_snapshots_inserted_record
        },
    }
    return res


async def put_traffic_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTrafficSnapshotsId,
):
    id: Union[int, float] = raw_data.id
    device_id: Union[int, float] = raw_data.device_id
    bytes_sent: Union[int, float] = raw_data.bytes_sent
    bytes_received: Union[int, float] = raw_data.bytes_received
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.TrafficSnapshots)
    query = query.filter(and_(models.TrafficSnapshots.id == id))
    traffic_snapshots_edited_record = query.first()

    if traffic_snapshots_edited_record:
        for key, value in {
            "id": id,
            "device_id": device_id,
            "bytes_sent": bytes_sent,
            "bytes_received": bytes_received,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(traffic_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(traffic_snapshots_edited_record)

        traffic_snapshots_edited_record = (
            traffic_snapshots_edited_record.to_dict()
            if hasattr(traffic_snapshots_edited_record, "to_dict")
            else vars(traffic_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"traffic_snapshots_edited_record": traffic_snapshots_edited_record},
    }
    return res


async def delete_traffic_snapshots_id(
    request: Request, db: Session, id: Union[int, float]
):

    query = db.query(models.TrafficSnapshots)
    query = query.filter(and_(models.TrafficSnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        traffic_snapshots_deleted = record_to_delete.to_dict()
    else:
        traffic_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"traffic_snapshots_deleted": traffic_snapshots_deleted},
    }
    return res
