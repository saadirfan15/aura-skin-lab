"""Pydantic models describing the JSON the AI must return (structured output).

Number ranges are written in the field descriptions so the schema stays
inside the subset the Claude API accepts.
"""

from typing import List, Literal

from pydantic import BaseModel, Field


def score(what: str):
    return Field(description=f"{what}, an integer from 0 to 100")


# ---------------------------------------------------------------- skin scan

class Metrics(BaseModel):
    """Each metric is 0-100 where HIGHER is ALWAYS BETTER."""
    hydration: int = score("Hydration level; higher is better hydrated")
    oil_balance: int = score("Oil balance; 100 is ideally balanced, lower means too oily or too dry")
    texture: int = score("Texture smoothness; higher is smoother")
    pores: int = score("Pore clarity; higher means less visible pores")
    redness: int = score("Calmness; higher means less redness or irritation")
    pigmentation: int = score("Tone evenness; higher means fewer spots")
    clarity: int = score("Blemish clarity; higher means fewer active breakouts")
    firmness: int = score("Firmness; higher means fewer visible fine lines")


class Concern(BaseModel):
    name: str = Field(description='e.g. "Post-acne marks", "Dehydration"')
    severity: Literal["mild", "moderate", "significant"]
    area: str = Field(description='Where on the face, e.g. "T-zone", "cheeks"')
    explanation: str = Field(description="One or two plain sentences on what is seen and why it happens")


class Recommendation(BaseModel):
    title: str
    detail: str = Field(description="Specific, actionable advice in 1-2 sentences")
    priority: Literal["high", "medium", "low"]


class IngredientTip(BaseModel):
    name: str
    why: str


class SkinAnalysis(BaseModel):
    image_quality: Literal["good", "fair", "poor"]
    image_quality_note: str = Field(description="One short sentence; empty string if quality is good")
    is_face_visible: bool = Field(description="False if no human facial skin is visible")
    overall_score: int = score("Overall skin health score; higher is healthier")
    skin_type: Literal["oily", "dry", "combination", "normal", "sensitive"]
    skin_type_confidence: Literal["low", "medium", "high"]
    estimated_skin_age_range: str = Field(description='e.g. "25-30"; "unknown" if not assessable')
    headline: str = Field(description="A warm one-sentence summary of the skin's current state")
    metrics: Metrics
    concerns: List[Concern] = Field(description="Up to 5 visible concerns, most important first")
    strengths: List[str] = Field(description="2-4 positive observations")
    recommendations: List[Recommendation] = Field(description="3-6 recommendations, most impactful first")
    hero_ingredients: List[IngredientTip] = Field(description="3-5 ingredients that would help most")
    ingredients_to_avoid: List[IngredientTip] = Field(description="0-4 ingredients to avoid")
    see_dermatologist: bool = Field(description="True if anything visible needs an in-person dermatologist")
    dermatologist_reason: str = Field(description="Why; empty string otherwise")


# ---------------------------------------------------------------- routine

class RoutineStep(BaseModel):
    step: str = Field(description='Step name, e.g. "Gentle cleanser"')
    product_type: str = Field(description='Generic product type, e.g. "Low-pH gel cleanser"')
    key_ingredients: List[str] = Field(description="1-3 key ingredients to look for")
    how_to: str = Field(description="How to apply, one sentence")
    why: str = Field(description="Why this step helps this person, one sentence")
    frequency: str = Field(description='e.g. "Daily", "Alternate nights", "2x per week"')
    budget_pick: str = Field(description="A widely available affordable product suggestion")


class Phase(BaseModel):
    week: str = Field(description='e.g. "Week 1-2"')
    focus: str


class Routine(BaseModel):
    title: str = Field(description='Short name, e.g. "Barrier Repair Ritual"')
    summary: str = Field(description="2 sentences describing the strategy")
    morning: List[RoutineStep]
    evening: List[RoutineStep]
    weekly: List[RoutineStep] = Field(description="0-3 weekly treatments")
    introduction_plan: List[Phase] = Field(description="How to introduce actives gradually, 3-4 phases")
    lifestyle_tips: List[str] = Field(description="3-5 diet, sleep or habit tips")
    warnings: List[str] = Field(description="Patch testing, conflicts, pregnancy notes")
    expected_timeline: str = Field(description="When results can realistically be expected")


# ---------------------------------------------------------------- ingredients

class IngredientRating(BaseModel):
    name: str
    function: str = Field(description='Short role, e.g. "Humectant"')
    rating: Literal["beneficial", "neutral", "caution", "avoid"] = Field(description="Rating for THIS user")
    comedogenic: int = Field(description="Comedogenic rating 0-5; 0 if unknown")
    note: str = Field(description="One short sentence on why it matters for this user")


class Flag(BaseModel):
    label: str = Field(description='e.g. "Contains fragrance", "Pregnancy caution"')
    level: Literal["info", "warning", "danger"]


class IngredientReport(BaseModel):
    product_guess: str = Field(description='e.g. "Hydrating serum"')
    suitability_score: int = score("How suitable this product is for THIS user")
    verdict: Literal["great match", "good match", "use with caution", "not recommended"]
    verdict_summary: str = Field(description="2 sentences explaining the verdict")
    ingredients: List[IngredientRating] = Field(description="Every ingredient, in original order")
    highlights: List[str] = Field(description="2-4 best things about the formula")
    flags: List[Flag]
    conflicts: List[str] = Field(description="Conflicts with the user's current products; empty if none")
    how_to_use: str = Field(description="Where it fits in the routine and how often")
