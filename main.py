from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel
from typing import List
from book_db import books

# FastAPI instance = ASGI application
# It handles routing, validation, serialization, and OpenAPI schema generation
app = FastAPI()


# Pydantic model = request/response schema + runtime validation layer
# Also used by FastAPI to auto-generate OpenAPI docs (/docs)
class Book(BaseModel):
    id: int
    title: str
    author: str
    publisher: str
    published_date: str
    page_count: int
    language: str


# Separate model for PATCH:
# This reflects REST principle: update payload ≠ full resource representation
# (though here it's still "full-ish"; could be optional fields for true PATCH semantics)
class BookUpdateModel(BaseModel):
    title: str
    author: str
    publisher: str
    page_count: int
    language: str


@app.get('/books', response_model=List[Book])
async def get_all_books():
    # response_model enforces output schema + filters extra fields
    # Even if books contain extra keys, only Book fields are returned
    return books


@app.post('/books', status_code=status.HTTP_201_CREATED)
async def create_book(book_data: Book):
    # FastAPI automatically:
    # - parses JSON body
    # - validates against Book schema
    # - injects as Python object (book_data)

    # model_dump() converts Pydantic model → plain dict (for storage)
    new_book = book_data.model_dump()

    # In-memory persistence (no DB → no guarantees like uniqueness or durability)
    books.append(new_book)

    # Returning dict → FastAPI serializes to JSON response
    return new_book


@app.get('/books/{book_id}')
async def get_book(book_id: int):
    # Path parameter is type-casted + validated by FastAPI
    # If invalid (e.g., string), request never reaches this function

    for book in books:
        if book['id'] == book_id:
            return book

    # HTTPException short-circuits request lifecycle → returns structured error response
    raise HTTPException(status_code=404, detail="Book not found")


@app.patch('/books/{book_id}')
async def update_book(book_id: int, book_update_data: BookUpdateModel):
    # PATCH = partial update semantics
    # But current model requires all fields → behaves closer to PUT
    # For true PATCH, fields should be Optional

    for book in books:
        if book['id'] == book_id:
            # Direct mutation of in-memory store
            # No transactional safety / concurrency handling
            book['title'] = book_update_data.title
            book['author'] = book_update_data.author
            book['publisher'] = book_update_data.publisher
            book['page_count'] = book_update_data.page_count
            book['language'] = book_update_data.language

            return book

    raise HTTPException(status_code=404, detail="Book not found")


@app.delete('/books/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int):
    # DELETE should be idempotent in REST:
    # Repeated deletes ideally return same result (here: 404 after first delete)

    for book in books:
        if book['id'] == book_id:
            books.remove(book)

            # 204 = successful deletion with no response body
            # Returning None is appropriate here
            return

    raise HTTPException(status_code=404, detail="Book not found")
