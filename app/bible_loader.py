import re
from pathlib import Path

from .db import db
from .models import Book, Chapter, Verse


OLD_TESTAMENT = [
    ("genesis", "Genesis"),
    ("exodus", "Exodus"),
    ("leviticus", "Leviticus"),
    ("numbers", "Numbers"),
    ("deuteronomy", "Deuteronomy"),
    ("joshua", "Joshua"),
    ("judges", "Judges"),
    ("ruth", "Ruth"),
    ("1_samuel", "1 Samuel"),
    ("2_samuel", "2 Samuel"),
    ("1_kings", "1 Kings"),
    ("2_kings", "2 Kings"),
    ("1_chronicles", "1 Chronicles"),
    ("2_chronicles", "2 Chronicles"),
    ("ezra", "Ezra"),
    ("nehemiah", "Nehemiah"),
    ("esther", "Esther"),
    ("job", "Job"),
    ("psalms", "Psalms"),
    ("proverbs", "Proverbs"),
    ("ecclesiastes", "Ecclesiastes"),
    ("song_of_solomon", "Song of Solomon"),
    ("isaiah", "Isaiah"),
    ("jeremiah", "Jeremiah"),
    ("lamentations", "Lamentations"),
    ("ezekiel", "Ezekiel"),
    ("daniel", "Daniel"),
    ("hosea", "Hosea"),
    ("joel", "Joel"),
    ("amos", "Amos"),
    ("obadiah", "Obadiah"),
    ("jonah", "Jonah"),
    ("micah", "Micah"),
    ("nahum", "Nahum"),
    ("habakkuk", "Habakkuk"),
    ("zephaniah", "Zephaniah"),
    ("haggai", "Haggai"),
    ("zechariah", "Zechariah"),
    ("malachi", "Malachi"),
]

NEW_TESTAMENT = [
    ("matthew", "Matthew"),
    ("mark", "Mark"),
    ("luke", "Luke"),
    ("john", "John"),
    ("acts", "Acts"),
    ("romans", "Romans"),
    ("1_corinthians", "1 Corinthians"),
    ("2_corinthians", "2 Corinthians"),
    ("galatians", "Galatians"),
    ("ephesians", "Ephesians"),
    ("philippians", "Philippians"),
    ("colossians", "Colossians"),
    ("1_thessalonians", "1 Thessalonians"),
    ("2_thessalonians", "2 Thessalonians"),
    ("1_timothy", "1 Timothy"),
    ("2_timothy", "2 Timothy"),
    ("titus", "Titus"),
    ("philemon", "Philemon"),
    ("hebrews", "Hebrews"),
    ("james", "James"),
    ("1_peter", "1 Peter"),
    ("2_peter", "2 Peter"),
    ("1_john", "1 John"),
    ("2_john", "2 John"),
    ("3_john", "3 John"),
    ("jude", "Jude"),
    ("revelation", "Revelation"),
]


def fallback_book_name(slug):
    return " ".join(part if part.isdigit() else part.capitalize() for part in slug.split("_"))


def chapter_number_from_path(path):
    match = re.search(r"_ch(\d+)\.txt$", path.name, re.IGNORECASE)
    if not match:
        return None
    return int(match.group(1))


def looks_like_heading(line):
    line = line.strip()
    if not line:
        return True

    if re.match(r"^[A-Za-z0-9_'\- ]+(?:Chapter\s+)?\d+$", line, re.IGNORECASE):
        return True

    return False



def parse_verses(raw_text):
    """
    Handles common plain-text Bible formats:

    1 In the beginning...
    1. In the beginning...
    1|In the beginning...
    Genesis 1:1 In the beginning...

    Also handles files where all verses are on one line:
    1|Text... 2|Text... 3|Text...
    """
    text = raw_text.replace("\ufeff", "").replace("\xa0", " ").strip()

    if not text:
        return []

    pipe_marker_re = re.compile(r"(?<!\S)(\d{1,3})\s*\|\s*")
    pipe_matches = list(pipe_marker_re.finditer(text))

    if pipe_matches:
        verses = []

        for index, match in enumerate(pipe_matches):
            verse_number = int(match.group(1))
            verse_start = match.end()
            verse_end = pipe_matches[index + 1].start() if index + 1 < len(pipe_matches) else len(text)
            verse_text = text[verse_start:verse_end].strip()

            if verse_text:
                verses.append((verse_number, " ".join(verse_text.split())))

        merged = {}

        for number, verse_text in verses:
            if number in merged:
                merged[number] = f"{merged[number]} {verse_text}".strip()
            else:
                merged[number] = verse_text

        return sorted(merged.items(), key=lambda item: item[0])

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    verse_re = re.compile(
        r"^\s*(?:(?:[1-3]\s*)?[A-Za-z]+(?:\s+of\s+[A-Za-z]+)?\s+\d+:)?(\d+)[\.\)\|]?\s+(.+)$"
    )

    verses = []
    current_number = None
    current_parts = []

    def flush():
        nonlocal current_number, current_parts

        if current_number is not None and current_parts:
            verse_text = " ".join(part.strip() for part in current_parts if part.strip()).strip()

            if verse_text:
                verses.append((current_number, verse_text))

        current_number = None
        current_parts = []

    for line in lines:
        if looks_like_heading(line):
            continue

        match = verse_re.match(line)

        if match:
            flush()
            current_number = int(match.group(1))
            current_parts = [match.group(2).strip()]
        else:
            if current_number is None:
                current_number = 1
                current_parts = [line]
            else:
                current_parts.append(line)

    flush()

    if not verses:
        return [(1, text)]

    merged = {}

    for number, verse_text in verses:
        if number in merged:
            merged[number] = f"{merged[number]} {verse_text}".strip()
        else:
            merged[number] = verse_text

    return sorted(merged.items(), key=lambda item: item[0])

def ordered_book_entries(root_path, testament_folder, canonical_books):
    testament_path = root_path / testament_folder
    if not testament_path.exists():
        return []

    entries = []
    used = set()

    for slug, name in canonical_books:
        book_path = testament_path / slug
        if book_path.is_dir():
            entries.append((slug, name, book_path))
            used.add(slug)

    for book_path in sorted(testament_path.iterdir()):
        if not book_path.is_dir():
            continue
        if book_path.name.startswith("__"):
            continue
        if book_path.name in used:
            continue
        entries.append((book_path.name, fallback_book_name(book_path.name), book_path))

    return entries


def import_bible_from_files(root, reset=False):
    root_path = Path(root).resolve()

    if not root_path.exists():
        raise FileNotFoundError(f"Bible root folder not found: {root_path}")

    if reset:
        Verse.query.delete()
        Chapter.query.delete()
        Book.query.delete()
        db.session.commit()

    imported_books = 0
    imported_chapters = 0
    imported_verses = 0
    sort_order = 1

    testament_groups = [
        ("old_testament", OLD_TESTAMENT),
        ("new_testament", NEW_TESTAMENT),
    ]

    for testament_folder, canonical_books in testament_groups:
        for slug, name, book_path in ordered_book_entries(root_path, testament_folder, canonical_books):
            chapter_files = []
            for path in book_path.glob("*.txt"):
                number = chapter_number_from_path(path)
                if number is not None:
                    chapter_files.append((number, path))

            chapter_files.sort(key=lambda item: item[0])

            if not chapter_files:
                continue

            book = Book.query.filter_by(slug=slug).first()
            if book is None:
                book = Book(
                    testament=testament_folder,
                    name=name,
                    slug=slug,
                    folder=str(book_path.relative_to(root_path)),
                    sort_order=sort_order,
                )
                db.session.add(book)
                db.session.flush()
            else:
                book.testament = testament_folder
                book.name = name
                book.folder = str(book_path.relative_to(root_path))
                book.sort_order = sort_order

                Verse.query.filter_by(book_id=book.id).delete()
                Chapter.query.filter_by(book_id=book.id).delete()
                db.session.flush()

            imported_books += 1

            for chapter_number, path in chapter_files:
                raw_text = path.read_text(encoding="utf-8", errors="replace")

                chapter = Chapter(
                    book_id=book.id,
                    number=chapter_number,
                    source_path=str(path.relative_to(root_path)),
                    raw_text=raw_text,
                )
                db.session.add(chapter)
                db.session.flush()

                imported_chapters += 1

                for verse_number, verse_text in parse_verses(raw_text):
                    verse = Verse(
                        book_id=book.id,
                        chapter_id=chapter.id,
                        chapter_number=chapter_number,
                        verse_number=verse_number,
                        text=verse_text,
                    )
                    db.session.add(verse)
                    imported_verses += 1

            sort_order += 1

    db.session.commit()

    return {
        "books": imported_books,
        "chapters": imported_chapters,
        "verses": imported_verses,
    }
