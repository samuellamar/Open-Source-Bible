from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for

from .db import db
from .models import Book, Chapter, Verse, Note


main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    old_books = Book.query.filter_by(testament="old_testament").order_by(Book.sort_order).all()
    new_books = Book.query.filter_by(testament="new_testament").order_by(Book.sort_order).all()

    return render_template(
        "index.html",
        old_books=old_books,
        new_books=new_books,
        book_count=Book.query.count(),
        chapter_count=Chapter.query.count(),
        verse_count=Verse.query.count(),
        note_count=Note.query.count(),
    )


@main_bp.route("/testament/<testament>")
def testament(testament):
    if testament not in {"old_testament", "new_testament"}:
        abort(404)

    books = Book.query.filter_by(testament=testament).order_by(Book.sort_order).all()
    label = "Old Testament" if testament == "old_testament" else "New Testament"

    return render_template("testament.html", books=books, label=label)


@main_bp.route("/book/<book_slug>")
def book(book_slug):
    selected_book = Book.query.filter_by(slug=book_slug).first_or_404()
    chapters = Chapter.query.filter_by(book_id=selected_book.id).order_by(Chapter.number).all()

    return render_template("book.html", book=selected_book, chapters=chapters)


@main_bp.route("/book/<book_slug>/<int:chapter_number>")
def chapter(book_slug, chapter_number):
    selected_book = Book.query.filter_by(slug=book_slug).first_or_404()

    selected_chapter = Chapter.query.filter_by(
        book_id=selected_book.id,
        number=chapter_number,
    ).first_or_404()

    verses = (
        Verse.query
        .filter_by(chapter_id=selected_chapter.id)
        .order_by(Verse.verse_number)
        .all()
    )

    notes = (
        Note.query
        .join(Verse)
        .filter(Verse.chapter_id == selected_chapter.id)
        .all()
    )

    notes_by_verse = {note.verse_id: note for note in notes}

    previous_chapter = (
        Chapter.query
        .filter(Chapter.book_id == selected_book.id, Chapter.number < chapter_number)
        .order_by(Chapter.number.desc())
        .first()
    )

    next_chapter = (
        Chapter.query
        .filter(Chapter.book_id == selected_book.id, Chapter.number > chapter_number)
        .order_by(Chapter.number.asc())
        .first()
    )

    return render_template(
        "chapter.html",
        book=selected_book,
        chapter=selected_chapter,
        verses=verses,
        notes_by_verse=notes_by_verse,
        previous_chapter=previous_chapter,
        next_chapter=next_chapter,
    )


@main_bp.route("/search")
def search():
    query = request.args.get("q", "").strip()
    results = []

    if query:
        results = (
            Verse.query
            .join(Book, Verse.book_id == Book.id)
            .filter(Verse.text.ilike(f"%{query}%"))
            .order_by(Book.sort_order, Verse.chapter_number, Verse.verse_number)
            .limit(100)
            .all()
        )

    note_verse_ids = set()

    if results:
        verse_ids = [verse.id for verse in results]
        note_verse_ids = {
            note.verse_id
            for note in Note.query.filter(Note.verse_id.in_(verse_ids)).all()
        }

    return render_template(
        "search.html",
        query=query,
        results=results,
        note_verse_ids=note_verse_ids,
    )


@main_bp.route("/notes")
def notes():
    saved_notes = (
        Note.query
        .join(Verse)
        .join(Book)
        .order_by(Book.sort_order, Verse.chapter_number, Verse.verse_number)
        .all()
    )

    return render_template("notes.html", notes=saved_notes)


@main_bp.route("/notes/save/<int:verse_id>", methods=["POST"])
def save_note(verse_id):
    verse = Verse.query.get_or_404(verse_id)
    body = request.form.get("body", "").strip()

    return_to = request.form.get("return_to") or url_for(
        "main.chapter",
        book_slug=verse.book.slug,
        chapter_number=verse.chapter_number,
        _anchor=f"v{verse.verse_number}",
    )

    if not body:
        flash("Type a note before saving.")
        return redirect(return_to)

    note = Note.query.filter_by(verse_id=verse.id).first()

    if note is None:
        note = Note(verse_id=verse.id, body=body)
        db.session.add(note)
    else:
        note.body = body

    db.session.commit()

    flash(f"Saved note for {verse.reference()}.")
    return redirect(return_to)


@main_bp.route("/notes/delete/<int:note_id>", methods=["POST"])
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)
    reference = note.verse.reference()

    return_to = request.form.get("return_to") or url_for("main.notes")

    db.session.delete(note)
    db.session.commit()

    flash(f"Deleted note for {reference}.")
    return redirect(return_to)


@main_bp.route("/api/books")
def api_books():
    books = Book.query.order_by(Book.sort_order).all()

    return jsonify([
        {
            "id": book.id,
            "name": book.name,
            "slug": book.slug,
            "testament": book.testament,
            "chapters": len(book.chapters),
        }
        for book in books
    ])


@main_bp.route("/api/book/<book_slug>/<int:chapter_number>")
def api_chapter(book_slug, chapter_number):
    selected_book = Book.query.filter_by(slug=book_slug).first_or_404()

    selected_chapter = Chapter.query.filter_by(
        book_id=selected_book.id,
        number=chapter_number,
    ).first_or_404()

    verses = (
        Verse.query
        .filter_by(chapter_id=selected_chapter.id)
        .order_by(Verse.verse_number)
        .all()
    )

    return jsonify({
        "book": selected_book.name,
        "book_slug": selected_book.slug,
        "testament": selected_book.testament,
        "chapter": selected_chapter.number,
        "verses": [
            {
                "verse": verse.verse_number,
                "text": verse.text,
                "reference": verse.reference(),
                "has_note": verse.note is not None,
            }
            for verse in verses
        ],
    })
