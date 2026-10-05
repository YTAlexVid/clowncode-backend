from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/auth", tags=["auth"])

NOT_IMPLEMENTED = "Not implemented yet"


@router.post("/register", status_code=status.HTTP_501_NOT_IMPLEMENTED)
def register():
    # TODO (SCRUM-55): регистрация через UserService.create_user
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)


@router.post("/login", status_code=status.HTTP_501_NOT_IMPLEMENTED)
def login():
    # TODO (SCRUM-55): проверка пароля и выдача JWT
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=NOT_IMPLEMENTED)
