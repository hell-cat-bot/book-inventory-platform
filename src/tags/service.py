from fastapi import status
from fastapi.exceptions import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
import uuid
import logging
from typing import List

from .schemas import CreateTagModel, TagModel, TagAddModel
from src.db.models import Tag, BookTag, Book
from src.books.service import BookService


book_service = BookService()


class TagService:
    
    async def create_tag(self, tag_data: CreateTagModel, session: AsyncSession) -> Tag:
        """Creates a new tag"""
        try:
            new_tag = Tag(**tag_data.model_dump())

            session.add(new_tag)

            await session.commit()

            return new_tag
        except Exception as e:
            logging.exception(e)
            
            session.rollback()
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Oops... Something went wrong",
            )

    
    async def get_all_tags(self, session: AsyncSession) -> List[Tag]:
        statement = select(Tag)

        result = await session.exec(statement)

        tags = result.all()

        return tags

    

    async def add_tags_to_book(
        self, book_uid: uuid.UUID, tags_data: TagAddModel, session: AsyncSession
    ) -> Book:
        """adds a list of tags to a book"""

        # fetch the book
        book = book_service.get_book(book_uid=book_uid, session=session)

        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Book not found'
            )
        
        # fetching all tags here to avoid extra db hits when comparing if tag exist
        all_tags = await self.get_all_tags(session=session) 

        all_tags_names = {tag.name for tag in all_tags}

        for tag in tags_data.tags:
            # only append the tags that are in Tags table
            if tag.name in all_tags_names:
                book.tags.append(tag)
        
        await session.commit()

        # await session.refresh(book)  --> dont need it cuz no book rows are updated (it inserts into BookTag)

        return book

    
    async def update_tags_of_book(
        self, book_uid: uuid.UUID, updated_tags: TagAddModel, session: AsyncSession
    ) -> Book:
        book = book_service.get_book(book_uid=book_uid, session=session)

        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={'message': 'Book not found'}
            )
        
        desired_tag_names = {tag_name for tag_name in updated_tags.model_dump()}

        statement = select(Tag).where(Tag.name.in_(desired_tag_names))

        result = await session.exec(statement)

        desired_tags = result.all()

        found_tag_names = {tag.name for tag in desired_tags}

        missing = desired_tag_names - found_tag_names
        
        if missing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    'message':'Some tags do not exist',
                    'missing_tags': missing
                }
            )

        book.tags = desired_tags

        await session.commit()

        return book


    
    async def delete_tag(
        self, tag_uid: uuid.UUID, session: AsyncSession
    ):
        # statement = select(Tag).where(Tag.name == tag_name)     
        # tag = await session.exec(statement).first()

        
        # for "primary-key" lookup more efficient, uses direct P/K lookup("identity map" lookup, saving a db trip)
        # to use .get() on a table with multiple primary keys, we pass a "tuple of all primary keys"
        tag = await session.get(Tag, tag_uid)      

        if not tag:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={'message':'Tag not found'}
            )

        try:
            await session.delete(tag)

            await session.commit()

        except Exception as e:
            logging.exception(f'Unhandled db session error: {e}', exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={'message': 'Oops... internal server error'}
            )
            session.rollback()








            

            



