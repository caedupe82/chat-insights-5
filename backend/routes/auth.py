from fastapi import APIRouter, HTTPException, status, Depends
from models.user import UserCreate, UserLogin, User, UserResponse, TokenResponse
from core.auth import create_access_token, get_password_hash, verify_password, get_current_user
from core.database import get_db
from utils.audit import create_audit_log

router = APIRouter(prefix="/auth", tags=["Autenticação"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Registra novo usuário"""
    db = await get_db()
    
    # Verifica se email já existe
    existing_user = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email já cadastrado"
        )
    
    # Verifica se nickname já existe
    existing_nickname = await db.users.find_one({"nickname": user_data.nickname}, {"_id": 0})
    if existing_nickname:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apelido já está em uso"
        )
    
    # Cria usuário
    user = User(
        **user_data.model_dump(exclude={"password"}),
        password_hash=get_password_hash(user_data.password)
    )
    
    await db.users.insert_one(user.model_dump())
    
    # Log de auditoria
    await create_audit_log(
        event_type="user_registered",
        user_id=user.id,
        details={"email": user.email, "nickname": user.nickname}
    )
    
    return UserResponse(**user.model_dump())

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Faz login e retorna token JWT"""
    db = await get_db()
    
    # Busca usuário
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    # Verifica senha
    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos"
        )
    
    # Cria token
    access_token = create_access_token(data={"sub": user["id"]})
    
    return TokenResponse(
        access_token=access_token,
        user=UserResponse(**user)
    )

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Retorna dados do usuário atual"""
    return UserResponse(**current_user)

@router.put("/profile", response_model=UserResponse)
async def update_profile(
    full_name: str = None,
    phone: str = None,
    current_user: dict = Depends(get_current_user)
):
    """Atualiza perfil do usuário"""
    db = await get_db()
    
    update_data = {}
    if full_name:
        update_data["full_name"] = full_name
    if phone:
        update_data["phone"] = phone
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nenhum dado para atualizar"
        )
    
    await db.users.update_one(
        {"id": current_user["id"]},
        {"$set": update_data}
    )
    
    # Busca usuário atualizado
    updated_user = await db.users.find_one({"id": current_user["id"]}, {"_id": 0})
    
    return UserResponse(**updated_user)