from datetime import datetime

from .db import db


class Book(db.Model):
    __tablename__ = "books"

    id = db.Column(db.Integer, primary_key=True)
    testament = db.Column(db.String(32), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    slug = db.Column(db.String(120), nullable=False, unique=True, index=True)
    folder = db.Column(db.String(160), nullable=False)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    chapters = db.relationship(
        "Chapter",
        back_populates="book",
        cascade="all, delete-orphan",
        order_by="Chapter.number",
    )

    verses = db.relationship(
        "Verse",
        back_populates="book",
        cascade="all, delete-orphan",
    )

    def testament_label(self):
        return "Old Testament" if self.testament == "old_testament" else "New Testament"


class Chapter(db.Model):
    __tablename__ = "chapters"

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(
        db.Integer,
        db.ForeignKey("books.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    number = db.Column(db.Integer, nullable=False, index=True)
    source_path = db.Column(db.String(500), nullable=False)
    raw_text = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    book = db.relationship("Book", back_populates="chapters")

    verses = db.relationship(
        "Verse",
        back_populates="chapter",
        cascade="all, delete-orphan",
        order_by="Verse.verse_number",
    )

    __table_args__ = (
        db.UniqueConstraint("book_id", "number", name="uq_chapters_book_number"),
    )


class Verse(db.Model):
    __tablename__ = "verses"

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(
        db.Integer,
        db.ForeignKey("books.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chapter_id = db.Column(
        db.Integer,
        db.ForeignKey("chapters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chapter_number = db.Column(db.Integer, nullable=False, index=True)
    verse_number = db.Column(db.Integer, nullable=False, index=True)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    book = db.relationship("Book", back_populates="verses")
    chapter = db.relationship("Chapter", back_populates="verses")

    note = db.relationship(
        "Note",
        back_populates="verse",
        cascade="all, delete-orphan",
        uselist=False,
    )

    __table_args__ = (
        db.UniqueConstraint("chapter_id", "verse_number", name="uq_verses_chapter_verse"),
        db.Index("ix_verses_reference", "book_id", "chapter_number", "verse_number"),
    )

    def reference(self):
        return f"{self.book.name} {self.chapter_number}:{self.verse_number}"


class Note(db.Model):
    __tablename__ = "notes"

    id = db.Column(db.Integer, primary_key=True)

    verse_id = db.Column(
        db.Integer,
        db.ForeignKey("verses.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    body = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    verse = db.relationship("Verse", back_populates="note")
