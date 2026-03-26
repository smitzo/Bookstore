from pydantic import BaseModel

# Pydantic model = request/response schema + runtime validation layer
# Also used by FastAPI to auto-generate OpenAPI docs (/docs)
class BookSchema(BaseModel):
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
class BookUpdateSchema(BaseModel):
    title: str
    author: str
    publisher: str
    page_count: int
    language: str
