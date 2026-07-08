from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg
from typing import List, Optional
from datetime import datetime, date, timezone
import uuid


"""
Previously we simply created out database connection & table using a lifespan event, But we need a way to perform migrations in our database (Alembic)
(alembic allows us to make changes to our database without having to drop any tables or modify or delete anything in our database)
"""


class User(SQLModel, table=True):
    __tablename__ = "users"

    uid: uuid.UUID = Field(
        sa_column=Column(pg.UUID, nullable=False, primary_key=True, default=uuid.uuid4)
    )
    username: str = Field(
        sa_column=Column(pg.VARCHAR(255), unique=True, index=True, nullable=False)
    )
    email: str = Field(
        sa_column=Column(pg.VARCHAR(255), unique=True, index=True, nullable=False)
    )
    first_name: str = Field(sa_column=Column(pg.VARCHAR(255), nullable=False))
    last_name: str = Field(sa_column=Column(pg.VARCHAR(255), nullable=False))
    role: str = Field(
        sa_column=Column(pg.VARCHAR, nullable=False, server_default="user")
    )
    is_verified: bool = False  # False initialy
    password_hash: str = Field(
        exclude=True
    )  # exclude = True , while Serializaion it omits this field
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True),
            default=lambda: datetime.now(timezone.utc),
            onupdate=lambda: datetime.now(timezone.utc),
        )
    )

    # Since a user can have a list of books // use Quotes in "Book" (cuz its not defined yet, forward reference)
    books: List["Book"] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )  # lazyloading

    reviews: List["Review"] = Relationship(
        back_populates="user", sa_relationship_kwargs={"lazy": "selectin"}
    )  # lazyloading

    def __repr__(self):
        return f"<User {self.username}>"


# book_tags table


class BookTag(SQLModel, table=True):
    __tablename__ = "book_tags"
    book_uid: uuid.UUID = Field(
        default=None, foreign_key="books.uid", primary_key=True, ondelete="CASCADE"
    )
    tag_uid: uuid.UUID = Field(
        default=None, foreign_key="tags.uid", primary_key=True, ondelete="CASCADE"
    )


"""
Use default_factory: Here's a function that creates a value. Inside a field() but inside column use default
"""


class Book(SQLModel, table=True):
    __tablename__ = "books"

    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,  # In my python code its a UUID obj but in database store this column as PosgreSQL's native UUID
            nullable=False,
            primary_key=True,
            default=uuid.uuid4,
        )
    )
    title: str = Field(sa_column=Column(pg.VARCHAR(255), index=True, nullable=False))
    author: str = Field(sa_column=Column(pg.VARCHAR(255), nullable=False))
    genre: str = Field(sa_column=Column(pg.VARCHAR(100), nullable=False))
    published_year: date
    language: str = Field(sa_column=Column(pg.VARCHAR(50), nullable=False))
    pagecount: int
    user_uid: Optional[uuid.UUID] = Field(
        default=None, foreign_key="users.uid", ondelete="SET NULL"
    )  # to do it in "SQLAlchemy" way: from sqlalchemy import ForeignKey , ForeignKey("user.uid")
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
        )
    )
    updated_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True),
            default=lambda: datetime.now(timezone.utc),
            onupdate=lambda: datetime.now(timezone.utc),
        )
    )

    # Lazy loading - "Left Outer Join" - to avoid a N+1 Query
    user: Optional["User"] = Relationship(
        back_populates="books", sa_relationship_kwargs={"lazy": "joined"}
    )

    # Use "selectin" for one-to-many relationships (like reviews in Book)
    reviews: List["Review"] = Relationship(
        back_populates="book", sa_relationship_kwargs={"lazy": "selectin"}
    )

    tags: List["Tag"] = Relationship(
        link_model=BookTag,
        back_populates="books",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    # Representation method
    def __repr__(self):
        return f"<Book {self.title}>"


# Reviews Table


class Review(SQLModel, table=True):
    __tablename__ = "reviews"

    uid: uuid.UUID = Field(
        sa_column=Column(pg.UUID, nullable=False, primary_key=True, default=uuid.uuid4)
    )
    rating: int = Field(le=5, ge=1)
    review_text: str = Field(max_length=1000)
    user_uid: Optional[uuid.UUID] = Field(
        default=None, foreign_key="users.uid", ondelete="CASCADE"
    )
    book_uid: Optional[uuid.UUID] = Field(
        default=None, foreign_key="books.uid", ondelete="CASCADE"
    )
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc)
        )
    )

    user: Optional["User"] = Relationship(back_populates="reviews")
    book: Optional["Book"] = Relationship(back_populates="reviews")

    def __repr__(self):
        return f"<Review for {self.book_uid} by {self.user_uid}>"


# tags table


class Tag(SQLModel, table=True):
    __tablename__ = "tags"

    uid: uuid.UUID = Field(
        sa_column=Column(pg.UUID, nullable=False, primary_key=True, default=uuid.uuid4)
    )

    name: str = Field(
        sa_column=Column(pg.VARCHAR(100), nullable=False, unique=True, index=True)
    )
    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True),
            nullable=False,
            default=lambda: datetime.now(timezone.utc),
        )
    )
    books: List[Book] = Relationship(
        back_populates="tags",
        link_model=BookTag,
        sa_relationship_kwargs={"lazy": "noload"},
    )

    def __repr__(self):
        return f"<Tag {self.name}>"


""" Use pagination for 'one-to-many' relationships

GET /tags/{tag_id}/books?page=1&page_size=20

stmt = (
    select(Book)
    .join(BookTag)
    .where(BookTag.tag_id == tag_id)
    .offset(offset)
    .limit(limit)
)

books = session.exec(stmt).all()

"""


"""

 Stor Time in UTC

# Import timezone from datetime
from datetime import datetime, timezone

# Use timezone-aware UTC datetime
created_at: datetime = Field(
    sa_column=Column(pg.TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc))
)

----------------- if i want database to set the time------------------------------------------------------

from sqlalchemy import func

created_at: datetime = Field(
    sa_column=Column(
        pg.TIMESTAMP(timezone=True),
        server_default=func.now(),
    )
)

"""

'''
The only time onupdate runs is when the Book row itself is updated.
Not when we make changes to a relationp like books:, tags:
'''