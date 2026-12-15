"""Logica de negocio: prompts especificos + llamadas al SDK de OpenAI.

Patron recomendado: una funcion generica que llame a
``client.chat.completions.parse(model=..., messages=[...], response_format=<ModeloPydantic>)``
para obtener salidas estructuradas ya validadas, y una funcion por endpoint que
construya su prompt especifico y delegue en la generica. Funciona igual con
``OpenAI`` y con ``AzureOpenAI`` (gpt-4o / gpt-4o-mini de Azure for students).
"""

from typing import TypeVar
import json
from pydantic import BaseModel

from app.config import OPENAI_MODEL, get_client
from app.models.articles import ArticleRequest, ArticleResponse
from app.models.faqs import FAQExtractionResult, FAQRequest, FAQResponse
from app.models.keywords import KeywordRequest, KeywordResponse
from app.models.metadata import (
    META_DESCRIPTION_MAX,
    META_TITLE_MAX,
    MetadataRequest,
    MetadataResponse,
)
from app.models.social import TWITTER_MAX, SocialRequest, SocialResponse
T = TypeVar("T", bound=BaseModel)


def _generate(system_prompt: str, user_prompt: str, response_model: type[T]) -> T:
    """Llama a Azure OpenAI con salida estructurada y devuelve el modelo validado."""
    client = get_client()
    completion = client.chat.completions.parse(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=response_model,
    )

    message = completion.choices[0].message
    if message.refusal:
        raise ValueError(f"El modelo rechazó la solicitud: {message.refusal}")
    if message.parsed is None:
        raise ValueError("La respuesta del modelo no pudo parsearse al esquema esperado.")

    return message.parsed


def generate_keywords(request: KeywordRequest) -> KeywordResponse:
    """Genera keywords semilla, long-tail, preguntas y clasificación por intención."""
    system_prompt = (
        "Eres un especialista senior en SEO y keyword research. "
        "Genera palabras clave relevantes, naturales y con potencial real de búsqueda. "
        "Clasifica cada keyword generada (semilla y long-tail) con precisión en "
        "'informacional' o 'transaccional'. Responde estrictamente en el idioma solicitado."
    )
    user_prompt = (
        f"Tema principal: {request.topic}\n"
        f"Industria/Sector: {request.industry}\n"
        f"Idioma de salida: {request.language}\n\n"
        "Genera:\n"
        "- Entre 5 y 8 seed_keywords (keywords semilla de alto nivel).\n"
        "- Entre 8 y 12 long_tail_keywords (más específicas y orientadas a nicho).\n"
        "- Entre 5 y 8 questions (preguntas reales que harían los usuarios en buscadores).\n"
        "- intent_classification: clasifica las keywords generadas indicando si su "
        "intención es 'informacional' o 'transaccional'."
    )
    return _generate(system_prompt, user_prompt, KeywordResponse)


def generate_article(request: ArticleRequest) -> ArticleResponse:
    """Genera un artículo estructurado SEO con H1/H2/H3, densidad natural y CTAs."""
    secondary_str = (
        ", ".join(request.secondary_keywords)
        if request.secondary_keywords
        else "Ninguna especificada"
    )
    system_prompt = (
        "Eres un redactor SEO experto. Redactas artículos profundos, útiles y bien "
        "estructurados con jerarquía semántica válida (un H1 principal y secciones H2/H3 "
        "coherentes). Integras las palabras clave de forma natural manteniendo una densidad "
        "saludable (aprox. 1% - 2.5%), evitando siempre el keyword stuffing. "
        "Incluyes llamadas a la acción (CTAs) persuasivas y alineadas con el contenido."
    )
    user_prompt = (
        f"Keyword principal: {request.main_keyword}\n"
        f"Keywords secundarias: {secondary_str}\n"
        f"Longitud objetivo aproximada: {request.word_count} palabras\n"
        f"Tono de redacción: {request.tone}\n\n"
        "Requisitos:\n"
        "- El campo 'title' debe ser el H1 e incluir la keyword principal.\n"
        "- Organiza 'sections' con encabezados H2 principales y subsecciones H3 donde aporte claridad.\n"
        "- Calcula una estimación realista de 'keyword_density' en porcentaje (ej. 1.6).\n"
        "- Incluye entre 2 y 4 'call_to_actions' relevantes al tema del artículo."
    )
    return _generate(system_prompt, user_prompt, ArticleResponse)


def generate_metadata(request: MetadataRequest) -> MetadataResponse:
    """Genera 3-5 variantes de meta titles y meta descriptions optimizadas para CTR."""
    system_prompt = (
        "Eres un especialista en SEO on-page y copywriting orientado a CTR. "
        "Creas metadatos persuasivos que incluyen la palabra clave principal y respetan "
        "estrictamente los límites de caracteres de Google."
    )
    user_prompt = (
        f"Título del artículo: {request.article_title}\n"
        f"Keyword principal: {request.main_keyword}\n"
        f"Extracto del artículo: {request.article_excerpt}\n\n"
        "Genera:\n"
        f"- Entre 3 y 5 variantes en 'meta_titles' (máximo ESTRICTO de {META_TITLE_MAX} caracteres cada una).\n"
        f"- Entre 3 y 5 variantes en 'meta_descriptions' (máximo ESTRICTO de {META_DESCRIPTION_MAX} caracteres cada una).\n"
        "- Todas las variantes deben incluir la keyword principal y usar lenguaje persuasivo para maximizar clics.\n"
        "- Indica en 'char_count' la longitud exacta de cada texto."
    )
    return _generate(system_prompt, user_prompt, MetadataResponse)


def extract_faqs(request: FAQRequest) -> FAQResponse:
    """Extrae FAQs del artículo y construye el esquema JSON-LD FAQPage en el servidor."""
    system_prompt = (
        "Eres un experto en SEO técnico y datos estructurados. "
        "Extraes preguntas frecuentes naturales y relevantes directamente del contenido "
        "proporcionado, redactando respuestas claras, directas y útiles de entre 50 y 150 palabras."
    )
    user_prompt = (
        f"Número máximo de preguntas a extraer: {request.max_questions}\n\n"
        f"Contenido del artículo:\n{request.article_content}\n\n"
        f"Extrae hasta {request.max_questions} preguntas relevantes con respuestas de 50 a 150 palabras."
    )

    extracted = _generate(system_prompt, user_prompt, FAQExtractionResult)
    faqs = extracted.faqs[: request.max_questions]

    json_ld_dict = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": faq.question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": faq.answer,
                },
            }
            for faq in faqs
        ],
    }

    return FAQResponse(
        faqs=faqs,
        json_ld_schema=json.dumps(json_ld_dict, ensure_ascii=False, indent=2),
    )


def generate_social(request: SocialRequest) -> SocialResponse:
    """Genera contenido adaptado por plataforma solicitada y deja a None el resto."""
    platforms_str = ", ".join(request.target_platforms)
    system_prompt = (
        "Eres un Social Media Manager experto en distribución de contenidos. "
        "Adaptas un mismo artículo al tono, formato, longitud, hashtags y CTA óptimos "
        "de cada red social:\n"
        f"- Twitter/X: conciso, directo, con gancho y CTA, máximo ESTRICTO de {TWITTER_MAX} caracteres.\n"
        "- LinkedIn: tono profesional, estructurado en párrafos cortos, orientado a aportar valor y abrir debate.\n"
        "- Instagram: cercano y visual, con hook inicial llamativo, cuerpo escaneable y CTA.\n"
        "- Facebook: conversacional y cercano, diseñado para fomentar comentarios y compartidos.\n"
        "Devuelve null (None) para cualquier plataforma que no esté en la lista solicitada."
    )
    user_prompt = (
        f"Título del artículo: {request.article_title}\n"
        f"Plataformas solicitadas: {platforms_str}\n\n"
        f"Contenido del artículo:\n{request.article_content}\n\n"
        "Genera contenido únicamente para las plataformas solicitadas e incluye hashtags "
        "relevantes y un CTA específico en cada una."
    )

    result = _generate(system_prompt, user_prompt, SocialResponse)

    # Garantía defensiva: forzar a None las plataformas no solicitadas
    requested = set(request.target_platforms)
    return SocialResponse(
        twitter=result.twitter if "twitter" in requested else None,
        linkedin=result.linkedin if "linkedin" in requested else None,
        instagram=result.instagram if "instagram" in requested else None,
        facebook=result.facebook if "facebook" in requested else None,
    )