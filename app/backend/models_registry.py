"""
OpenRouter Models Registry - Centralized Model Management
Imports comprehensive model data from config files
"""

# Import model data from config files
from config.openrouter_free_models import OPENROUTER_FREE_MODELS
from config.openrouter_paid_models import OPENROUTER_PAID_MODELS

# Helper functions to work with models

def get_all_free_models():
    """Get flat list of all FREE models with tier information"""
    all_models = []
    for tier, models in OPENROUTER_FREE_MODELS.items():
        for model in models:
            model_copy = model.copy()  # Don't mutate original
            model_copy["tier"] = tier
            model_copy["is_free"] = True
            all_models.append(model_copy)
    return all_models

def get_all_paid_models():
    """Get flat list of all PAID models with tier information"""
    all_models = []
    for tier, models in OPENROUTER_PAID_MODELS.items():
        for model in models:
            model_copy = model.copy()  # Don't mutate original
            model_copy["tier"] = tier
            model_copy["is_free"] = False
            all_models.append(model_copy)
    return all_models

def get_all_models():
    """Get ALL models (free + paid) as a combined list"""
    return get_all_free_models() + get_all_paid_models()

def get_recommended_models():
    """Get list of recommended FREE model IDs"""
    recommended = []
    for tier, models in OPENROUTER_FREE_MODELS.items():
        for model in models:
            if model.get("recommended", False):
                recommended.append(model["id"])
    return recommended

def get_model_by_id(model_id):
    """Get model details by ID - searches both free and paid"""
    for model in get_all_models():
        if model["id"] == model_id:
            return model
    return None

def get_all_model_ids():
    """Get list of ALL model IDs (free + paid)"""
    return [model["id"] for model in get_all_models()]

def get_free_model_ids():
    """Get list of FREE model IDs only"""
    return [model["id"] for model in get_all_free_models()]

def get_paid_model_ids():
    """Get list of PAID model IDs only"""
    return [model["id"] for model in get_all_paid_models()]

def get_models_by_tier(tier, is_free=True):
    """Get models from a specific tier"""
    source = OPENROUTER_FREE_MODELS if is_free else OPENROUTER_PAID_MODELS
    return source.get(tier, [])

def get_models_by_capability(capability, is_free=None):
    """
    Get models that have a specific capability
    
    Args:
        capability (str): Capability to filter by (e.g., 'vision', 'coding', 'reasoning')
        is_free (bool, optional): Filter by free/paid. None = both
    
    Returns:
        list: Models with the specified capability
    """
    models = []
    
    if is_free is None or is_free:
        models.extend(get_all_free_models())
    if is_free is None or not is_free:
        models.extend(get_all_paid_models())
    
    return [m for m in models if capability in m.get("capabilities", [])]

def get_model_count_summary():
    """Get summary of model counts"""
    free_models = get_all_free_models()
    paid_models = get_all_paid_models()
    
    return {
        "total": len(free_models) + len(paid_models),
        "free": len(free_models),
        "paid": len(paid_models),
        "recommended_free": len(get_recommended_models()),
        "free_tiers": len(OPENROUTER_FREE_MODELS),
        "paid_tiers": len(OPENROUTER_PAID_MODELS)
    }
