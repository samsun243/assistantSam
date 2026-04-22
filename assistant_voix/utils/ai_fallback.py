"""Utilities to call an optional language model for command inference."""
import logging
from typing import Dict, Tuple, Optional

logger = logging.getLogger(__name__)

_cached_pipeline = None


def _get_pipeline(model_name: str):
    global _cached_pipeline
    if _cached_pipeline is not None:
        return _cached_pipeline
    try:
        from transformers import pipeline
        import torch
    except ImportError:
        logger.warning("torch or transformers package not installed; AI fallback unavailable")
        return None

    try:
        # Use 'text-generation' as it's more universal for small decoder models
        pipe = pipeline('text-generation', model=model_name)
    except Exception as exc:
        logger.warning(f"failed to load model {model_name}: {exc}")
        return None

    _cached_pipeline = pipe
    return _cached_pipeline


def is_available(model_name: str) -> bool:
    """Return True if an AI model can be used (transformers installed and model loadable)."""
    return _get_pipeline(model_name) is not None


def suggest_command(
    phrase: str, commands: Dict[str, str], model_name: str
) -> Optional[Tuple[str, str]]:
    """Ask the language model to suggest a command template.

    The prompt asks the model to either output "NONE" or return a line of the
    form <template> || <args_command>.  The returned template should be one of
    the keys of ``commands`` or a new shell command string.  If the model
    suggests "NONE" or can't be parsed we return None.
    """
    pipe = _get_pipeline(model_name)
    if pipe is None:
        return None

    # build prompt with examples to steer the model
    prompt = (
        "Tu es un assistant qui traduit une phrase française en commande shell. "
        "Si tu ne peux pas proposer de commande, répond exactement NONE.\n"
        "Format de sortie : <template> || <commande_avec_{arg}>\n"
        "Exemples:\n"
        "ouvrir youtube || xdg-open https://www.youtube.com/\n"
        "lire un fichier || cat {arg}\n"
        "phrase: "
        + phrase
        + "\n"
    )
    try:
        # For text-generation, we might need to strip the prompt from the output
        result = pipe(prompt, max_new_tokens=50, do_sample=False)
        text = result[0].get('generated_text', '').strip()
        
        # Strip prompt if present (common in text-generation pipelines)
        if text.startswith(prompt):
            text = text[len(prompt):].strip()
            
    except Exception as exc:
        logger.warning(f"model inference failed: {exc}")
        return None

    if not text or text.upper().startswith('NONE'):
        return None

    # parse output into template and action
    if '||' in text:
        tpl, action = text.split('||', 1)
        tpl = tpl.strip()
        action = action.strip()
        if tpl and action:
            return tpl, action
    return None
