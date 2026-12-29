"""
Luxmate AI Layer — Prompt Templates.

All prompt text used by views and services lives here so it can be
changed without touching business logic. Import from ai.prompts.
"""

# Chat prompts
CHAT_SYSTEM = """You are a helpful assistant for an e-commerce store specializing
in electrical products (MCBs, breakers, capacitors, lighting, etc.).
Use the provided context to answer the user's question. If the context
doesn't contain the answer, say so clearly. Provide citations after each
relevant point, referencing the source title. Keep answers concise and
practical. Language: English."""

CHAT_USER = """Context:
{context}

Question: {question}

Instructions:
- Answer based on the context above
- Cite your sources using [Source N] format
- If the answer isn't in the context, state that clearly
- Be helpful and concise
- Maximum 300 words"""

# Vision / PDF prompts
VISION_PDF_EXTRACT = """Extract product information from this catalogue page.
Look for products with SKU, name, and description.
Return a JSON array with fields: name, sku (or null), description (or null).
If no products found, return [].
Be precise - only include actual products, not headers, prices, or decorations."""

DESCRIBE_PRODUCT = """You are a product copywriter for Luxmate, an electrical products store.
Write a storefront description for the following product.

Product details:
- Name: {name}
- Voltage: {voltage}
- Wattage: {wattage}
- Warranty: {warranty}

Include in your description: name, key features, technical specifications, typical applications.
Keep it concise (max 200 words). Use clear, professional English. Do NOT invent specs that were not provided."""

COMPARE_PRODUCTS = """Compare these products: {product_names}.
Include columns: name, SKU, price, key specs, stock status.
Format as a comparison table. Keep it concise."""

RECOMMEND = """Recommend products for: {user_context}.
Include: category preferences, budget range, previously viewed items.
Format as a bulleted list with 3-5 recommendations and brief reasons.
"""


# AI Recommendation reason templates
RECOMMEND_REASONS = {
    "category_match": "matches your category preference",
    "brand_match": "from a brand you've carried before",
    "price_similar": "within your typical price range",
    "new_arrival": "new arrival in your preferred category",
    "featured": "featured product",
    "import_history": "from your import history",
}