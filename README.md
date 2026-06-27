# Open Source Bible

Open Source Bible is a simple Flask, HTML, and PostgreSQL Bible app built for serious Bible study, textual comparison, and note-taking.

It is built around the conviction that Scripture should be studied from a faithful textual foundation, with the English tradition tested against the underlying Hebrew and Greek instead of treated as untouchable.

The New Testament side of this project is designed around the historic Textus Receptus tradition rather than the modern Alexandrian-heavy critical text used by many newer Bible translations. The Textus Receptus represents the preserved Greek text tradition that stood behind the Reformation-era Bibles, including the Geneva Bible and the King James Version.

At the same time, this project is not KJV-only. The King James Version is one of the most important and widely used English Bibles in history, but it is not perfect. The original 1611 KJV contained hundreds of known printer errors, commonly counted at about 351 in the first edition, and the translators themselves included thousands of marginal notes showing alternate renderings, textual questions, and places where the English wording was not absolute.

Open Source Bible is built to respect the KJV tradition while also correcting known KJV-era problems, translation issues, and later textual additions where the evidence demands it. One major example is the Comma Johanneum in 1 John 5:7–8, a later Trinitarian expansion that entered the printed Greek tradition and then the KJV, but is absent from the earliest and strongest Greek manuscript evidence. This app treats passages like that honestly instead of pretending every inherited English phrase is equal to the original inspired text.

## What This App Does

Open Source Bible imports plain-text Bible chapter files into a PostgreSQL database and provides a clean web interface for reading, searching, and studying Scripture.

It supports:

- Old Testament and New Testament organization
- Book and chapter navigation
- Plain-text Bible file imports
- Searchable Scripture text
- Personal study notes
- Verse-level interaction

## Textual Position

Open Source Bible favors the historic Textus Receptus tradition for the New Testament over the modern Alexandrian critical-text approach.

That means this project is generally aligned with the textual stream behind:

- The King James Version
- The Geneva Bible
- The New King James Version
- Other Reformation-era Received Text Bibles

However, this project does not blindly defend every reading that appeared in the KJV or every later printed TR edition. Where a reading is clearly a later addition, a printer mistake, or a translation issue, the app is designed to document and correct it.


## Why Not Just Use the KJV?

The KJV is historically valuable and has had a massive impact on the English-speaking world. But the KJV is an English translation, not the original text itself.

Known issues include:

- Hundreds of printer errors
- Archaic English words that no longer mean what modern readers think they mean
- Translation choices that can obscure the underlying Hebrew or Greek
- Later textual additions such as the Comma Johanneum and a false narrative of a "trinity"

Open Source Bible treats the KJV as important, but not final. The final authority is the inspired Scripture itself.

## File Import Structure

Open Source Bible imports plain-text Bible chapter files from this structure:

```text
bible/
  old_testament/
    genesis/
      genesis_ch1.txt
      genesis_ch2.txt
  new_testament/
    john/
      john_ch1.txt
      john_ch2.txt