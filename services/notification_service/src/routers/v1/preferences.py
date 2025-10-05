from fastapi import APIRouter

router = APIRouter(
    prefix="/notifications/preferences", tags=["Notification Preferences"]
)


@router.get("")
async def get_preferences():
    return {"message": "get preferences"}


@router.put("")
async def update_preferences():
    return {"message": "update preferences"}


@router.put("/email")
async def update_email_pref():
    return {"message": "update email preferences"}


@router.put("/push")
async def update_push_pref():
    return {"message": "update push preferences"}


@router.put("/sms")
async def update_sms_pref():
    return {"message": "update sms preferences"}
