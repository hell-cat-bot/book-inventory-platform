from fastapi import APIRouter, Depends, status
from fastapi.exceptions import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
import uuid

from src.db.main import get_session
from src.db.models import User
from src.books.schemas import BookSchema
from src.auth.dependencies import RoleChecker
from .service import TagService
from .schemas import TagListModel, CreateTagModel, TagAddModel, TagModel


tag_router = APIRouter()

tag_service = TagService()

admin_role_checker = RoleChecker(["admin"])
admin_user_role_checker = RoleChecker(["user","admin"])


# public
@tag_router.get("/", response_model=TagListModel)
async def all_tags(session: AsyncSession = Depends(get_session)):

    tags = await tag_service.get_all_tags(session)

    return {"tags": tags}


# Only Admins 
@tag_router.post("/", response_model=TagModel, status_code=status.HTTP_201_CREATED)
async def create_new_tag(
    tag_name: CreateTagModel,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(admin_role_checker),
):

    tag = await tag_service.create_tag(tag_data=tag_name, session=session)

    return tag


# Admin + User
@tag_router.post("/book/{book_uid}", response_model=BookSchema)
async def add_tags(
    book_uid: uuid.UUID,
    tags_data: TagAddModel,
    session: AsyncSession = Depends(get_session),
    _ : User = Depends(admin_user_role_checker)
):

    book = await tag_service.add_tags_to_book(
        book_uid=book_uid, tags_data=tags_data, session=session
    )

    return book

# Admin + User
@tag_router.put("/book/{book_uid}", response_model=BookSchema)
async def update_tags(
    book_uid: uuid.UUID,
    updated_tags_data: TagAddModel,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(admin_user_role_checker)
):

    book = await tag_service.update_tags_of_book(
        book_uid=book_uid, updated_tags=updated_tags_data, session=session
    )

    return book

# onlt admins
@tag_router.delete("/{tag_uid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(
    tag_uid: uuid.UUID,
    session: AsyncSession = Depends(get_session),
    _: User = Depends(admin_role_checker),
):

    await tag_service.delete_tag(tag_uid=tag_uid, session=session)
