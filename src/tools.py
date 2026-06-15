import json
import os
import urllib.parse

import requests
from langchain_core.tools import tool

# Module-level path so tests can monkeypatch it via src.tools.file_path
file_path = "my_reading_list.json"


@tool
def check_book_database(query: str):
    """
    Searches for books in the Open Library database based on a query.
    Returns the title, author, year, and shopping links.
    """

    print(f"Checking book database for query: {query}")

    base_url = "https://openlibrary.org/search.json"
    params = {
        "q": query,
        "limit": 3,
        "fields": "title,author_name,first_publish_year,first_sentence,key,cover_i",
    }

    try:
        response = requests.get(base_url, params=params, timeout=10)
        data = response.json()
        results = []

        if "docs" in data and len(data["docs"]) > 0:
            for doc in data["docs"]:
                title = doc.get("title", "Unknown Title")
                author_list = doc.get("author_name", ["Unknown Author"])
                author = author_list[0] if author_list else "Unknown Author"
                year = doc.get("first_publish_year", "No Date")

                search_query = urllib.parse.quote_plus(f"{title} {author}")
                shop_url_amazon = f"https://www.amazon.com.tr/s?k={search_query}"
                shop_url_kitapyurdu = f"https://www.kitapyurdu.com/index.php?route=product/search&filter_name={search_query}"

                results.append({
                    "title": title,
                    "authors": author,
                    "year": year,
                    "shop_url_amazon": shop_url_amazon,
                    "shop_url_kitapyurdu": shop_url_kitapyurdu,
                    "key": doc.get("key"),
                })

            return json.dumps(results, ensure_ascii=False)
        else:
            return "No results found."
    except Exception as e:
        return f"An error occurred while searching the book database: {str(e)}"


@tool
def manage_reading_list(action: str, book_title: str = ""):
    """
    Manages the user's reading list.
    Args:
        action: 'add', 'remove', or 'list'.
        book_title: The name of the book (required for add/remove).
    """

    # Normalize inputs: case-insensitive action, stripped book title
    action = action.lower()
    book_title = book_title.strip()

    # Use module-level file_path (allows tests to monkeypatch it)
    if not os.path.exists(file_path):
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump([], f)

    try:
        with open(file_path, encoding="utf-8") as f:
            reading_list = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        reading_list = []

    msg = ""

    if action == "add":
        if book_title and book_title not in reading_list:
            reading_list.append(book_title)
            msg = f"'{book_title}' added to the list."
        elif book_title in reading_list:
            msg = f"'{book_title}' is already in the list."
        else:
            msg = "No book title specified."

    elif action == "remove":
        if book_title in reading_list:
            reading_list.remove(book_title)
            msg = f"'{book_title}' removed from the list."
        else:
            msg = f"'{book_title}' not found in the list."

    elif action == "list":
        if not reading_list:
            msg = "Your reading list is currently empty."
        else:
            items = "\n".join([f"- {item}" for item in reading_list])
            msg = f"**Your Reading List:**\n{items}"

    else:
        msg = "Invalid action."

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(reading_list, f, ensure_ascii=False, indent=4)

    return msg
