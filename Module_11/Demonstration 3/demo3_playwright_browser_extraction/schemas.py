from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class Product(BaseModel):
    """A single catalogue item extracted from a competitor's storefront."""

    title: str = Field(description="Product title exactly as shown")
    price: float = Field(description="Numeric price, currency symbol stripped")
    availability: Optional[str] = Field(
        default=None, description="Stock/availability text if present"
    )
    rating: Optional[str] = Field(
        default=None, description="Star rating text if shown, e.g. 'Three'"
    )


class CatalogSnapshot(BaseModel):
    """The structured result of one extraction run."""

    source_url: str = Field(description="Page the data was extracted from")
    product_count: int = Field(description="Number of products captured")
    products: List[Product] = Field(description="Extracted products")
    notes: Optional[str] = Field(
        default=None, description="Anything notable, e.g. pagination present"
    )
