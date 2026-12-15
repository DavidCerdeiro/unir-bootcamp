from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

TWITTER_MAX = 280
SocialPlatform = Literal["twitter", "linkedin", "instagram", "facebook"]


class SocialRequest(BaseModel):
    article_title: str = Field(
        ...,
        min_length=3,
        description="Título del artículo o tema principal.",
    )
    article_content: str = Field(
        ...,
        min_length=30,
        description="Contenido o resumen del artículo a adaptar para redes sociales.",
    )
    target_platforms: list[SocialPlatform] = Field(
        default=["twitter", "linkedin", "instagram", "facebook"],
        min_length=1,
        description="Plataformas objetivo para las que generar contenido.",
    )


class TwitterContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        description=f"Texto del tweet conciso con CTA (máximo {TWITTER_MAX} caracteres).",
    )
    hashtags: list[str] = Field(
        ...,
        description="Hashtags relevantes para Twitter/X (sin el símbolo # o con él de forma consistente).",
    )

    @field_validator("text")
    @classmethod
    def enforce_twitter_limit(cls, value: str) -> str:
        value = value.strip()
        if len(value) > TWITTER_MAX:
            return value[:TWITTER_MAX].rstrip()
        return value


class LinkedInContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        description="Publicación con tono profesional, estructurada y con CTA orientado a debate o lectura.",
    )
    hashtags: list[str] = Field(
        ...,
        description="Hashtags profesionales relevantes para LinkedIn.",
    )


class InstagramContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    caption: str = Field(
        ...,
        description="Caption visual y cercano con hook inicial, valor y CTA.",
    )
    hashtags: list[str] = Field(
        ...,
        description="Hashtags de alcance y nicho para Instagram.",
    )


class FacebookContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        description="Publicación conversacional pensada para fomentar comentarios y compartidos.",
    )
    hashtags: list[str] = Field(
        ...,
        description="Hashtags relevantes para Facebook.",
    )


class SocialResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    twitter: TwitterContent | None = Field(
        default=None,
        description="Contenido adaptado para Twitter/X (null si no se solicitó).",
    )
    linkedin: LinkedInContent | None = Field(
        default=None,
        description="Contenido adaptado para LinkedIn (null si no se solicitó).",
    )
    instagram: InstagramContent | None = Field(
        default=None,
        description="Contenido adaptado para Instagram (null si no se solicitó).",
    )
    facebook: FacebookContent | None = Field(
        default=None,
        description="Contenido adaptado para Facebook (null si no se solicitó).",
    )