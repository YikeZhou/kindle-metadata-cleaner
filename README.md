# Kindle Metadata Cleaner

This Python script helps you identify and clean up redundant metadata directories that Kindle creates but doesn't automatically delete when you remove ebooks.

## Features

- **Smart Matching**: Uses longest common substring algorithm to match ebooks with metadata directories (handles version updates and naming variations)
- **Multiple Format Support**: Scans for ebook files with extensions: `.azw3`, `.azw`, `.pdf`, `.txt`, `.kfx`, `.mobi`
- **Interactive Cleanup**: Safely delete orphaned metadata directories with user confirmation
- **Safety First**: Distinguishes between empty and non-empty orphaned directories
- **Beautiful Output**: Rich, colored interface with tables and progress indicators
- **Multiple Metadata Support**: Handles cases where one ebook has multiple metadata directories

## Installation

1. Install the required dependency:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Make sure you have a `documents` directory in the same location as the script (or modify the path in the script)
2. Run the script:
   ```bash
   ./kindle-metadata-cleaner.py
   ```

## Output

The script will display:
- **Ebook Files**: A table showing all ebook files with ✅ if they have corresponding metadata, ❌ if they don't, and metadata count
- **Orphaned Metadata Summary**: Count of orphaned directories found
- **Other Files and Directories**: Any other items in the documents folder
- **Summary**: Counts of all categories
- **Interactive Cleanup**: Option to delete orphaned directories with safety confirmations

## Example Output

```
┌─ Kindle Cleanup Report ─┐
└─────────────────────────┘

┌─ Ebook Files ──────────────────────────────┐
│ Status │ Filename        │ Extension │ Count │
├────────┼─────────────────┼───────────┼───────┤
│ ✅     │ my_book         │ .azw3     │   2   │
│ ❌     │ another_book    │ .pdf      │   0   │
│ ✅     │ third_book      │ .mobi     │   1   │
└────────┴─────────────────┴───────────┴───────┘

Found 3 orphaned metadata directories (see cleanup options below)

Other Files and Directories:
  📁 some_folder
  📄 readme.txt

┌─ Summary ──────────────────────────────────┐
│ Total ebooks: 3 | Metadata directories: 6 │
│ Orphaned metadata: 3 | Other items: 2     │
└─────────────────────────────────────────────┘

┌─ Cleanup Options ─┐
└───────────────────┘

⚠️  Non-empty orphaned directories (may contain data):
  • deleted_book.sdr

Empty orphaned directories (safe to delete):
  • old_book.sdr
  • unused_book.sdr

Do you want to delete orphaned metadata directories? (y/N)
```

## Safety Features

- **Double Confirmation**: Requires user confirmation before any deletion
- **Empty vs Non-empty**: Clearly distinguishes between safe-to-delete empty directories and potentially data-containing non-empty ones
- **Flexible Options**: Choose to delete only empty directories or all orphaned directories
- **Error Handling**: Gracefully handles permission errors and locked files
- **Progress Feedback**: Shows real-time deletion progress and results

## How It Works

1. **Smart Matching**: Uses longest common substring algorithm with 50% threshold to match ebooks with metadata directories
2. **Comprehensive Scan**: Identifies all ebook files and metadata directories in the documents folder
3. **Orphan Detection**: Finds metadata directories that don't match any existing ebooks
4. **Interactive Cleanup**: Provides safe deletion options with multiple confirmation steps

## Requirements

- Python 3.6+
- Rich library (for beautiful terminal output)
