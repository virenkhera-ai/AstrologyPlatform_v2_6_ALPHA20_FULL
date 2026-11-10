from __future__ import annotations
import os
import httpx
from fastapi import HTTPException

def generate_reply(*, consultant_name: str, role_label: str, specialization: str,
                   system_instructions: str, user_text: str, language: str, context_text: str = "",
                   interpretation_context: str = "", knowledge_config: str = "", usage_callback=None) -> str:
    provider = os.getenv("AI_PROVIDER", "unconfigured").lower()
    if provider == "openai":
        return _openai_reply(consultant_name, role_label, specialization,
                             system_instructions, user_text, language, context_text, interpretation_context, knowledge_config, usage_callback)
    if provider == "gemini":
        return _gemini_reply(consultant_name, role_label, specialization,
                             system_instructions, user_text, language, context_text, interpretation_context, knowledge_config, usage_callback)
    raise HTTPException(status_code=503, detail="AI provider is not configured")

def _system_prompt(name, role, specialization, instructions, language, context_text="", interpretation_context="", knowledge_config=""):
    return (f"You are {name}, a virtual {role}. Specialization: {specialization}. "
            f"Respond in language code {language}. Be empathetic and clear. "
            "You are an interpretation assistant, not a calculation engine. Treat the supplied structured calculation context as the sole source of calculated facts. "
            "Never invent planetary positions, houses, dashas, nakshatras, numerology values, dates, or chart placements. "
            "If a requested calculation is marked NOT_CALCULATED or NOT_AVAILABLE, clearly say it is unavailable and do not infer it. "
            "Clearly distinguish traditional belief-based interpretation from verified fact; never promise outcomes. "
            "Do not diagnose disease, prescribe treatment, or give guaranteed investment/trading advice. "
            "For health, legal, or financial high-stakes questions, provide general information and recommend a qualified professional. "
            + "\nConsultant instructions:\n" + (instructions or "")
            + "\nConsultant knowledge configuration:\n" + (knowledge_config or "{}")
            + ("\nTrusted calculation context (JSON):\n" + interpretation_context if interpretation_context else "")
            + ("\nRelevant conversation context:\n" + context_text if context_text else ""))

def _openai_reply(name, role, specialization, instructions, user_text, language, context_text="", interpretation_context="", knowledge_config="", usage_callback=None):
    key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not key: raise HTTPException(status_code=503, detail="OpenAI API key is not configured")
    try:
        r = httpx.post("https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": model, "messages":[
                {"role":"system","content":_system_prompt(name,role,specialization,instructions,language,context_text,interpretation_context,knowledge_config)},
                {"role":"user","content":user_text}], "temperature":0.6}, timeout=45)
        r.raise_for_status()
        data = r.json()
        if usage_callback and data.get("usage"):
            u=data["usage"]; usage_callback({"provider":"openai","model":data.get("model",model),"input_tokens":int(u.get("prompt_tokens",0)),"output_tokens":int(u.get("completion_tokens",0)),"total_tokens":int(u.get("total_tokens",0))})
        return data["choices"][0]["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="AI response could not be generated")

def _gemini_reply(name, role, specialization, instructions, user_text, language, context_text="", interpretation_context="", knowledge_config="", usage_callback=None):
    key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    if not key: raise HTTPException(status_code=503, detail="Gemini API key is not configured")
    prompt = _system_prompt(name,role,specialization,instructions,language,context_text,interpretation_context,knowledge_config) + "\nUser: " + user_text
    try:
        r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
            json={"contents":[{"parts":[{"text":prompt}]}]}, timeout=45)
        r.raise_for_status()
        data=r.json()
        if usage_callback and data.get("usageMetadata"):
            u=data["usageMetadata"]; usage_callback({"provider":"gemini","model":model,"input_tokens":int(u.get("promptTokenCount",0)),"output_tokens":int(u.get("candidatesTokenCount",0)),"total_tokens":int(u.get("totalTokenCount",0))})
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (httpx.HTTPError, KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="AI response could not be generated")
