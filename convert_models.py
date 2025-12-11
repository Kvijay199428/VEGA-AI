"""
Convert Python model files to JavaScript format for frontend
"""
import json
import sys
sys.path.insert(0, 'app/backend/config')

from openrouter_free_models import OPENROUTER_FREE_MODELS
from openrouter_paid_models import OPENROUTER_PAID_MODELS

# Convert to JSON first
free_json = json.dumps(OPENROUTER_FREE_MODELS, indent=4)
paid_json = json.dumps(OPENROUTER_PAID_MODELS, indent=4)

# Create JavaScript file content
js_content = f'''// OpenRouter Models - Complete Collection
// Auto-generated from backend Python config
// Total: 59 FREE + 57 PAID MODELS

export const OPENROUTER_FREE_MODELS = {free_json};

export const OPENROUTER_PAID_MODELS = {paid_json};

export const TIER_INFO = {{
    frontier: {{
        title: "Frontier",
        subtitle: "Most Powerful & Latest",
        icon: "🚀"
    }},
    balanced: {{
        title: "Balanced",
        subtitle: "General Purpose",
        icon: "⚡"
    }},
    lightweight: {{
        title: "Lightweight",
        subtitle: "Ultra Fast",
        icon: "💨"
    }},
    specialized_reasoning: {{
        title: "Specialized Reasoning",
        subtitle: "Advanced Problem Solving",
        icon: "🧠"
    }},
    vision_multimodal: {{
        title: "Vision & Multimodal",
        subtitle: "Image Understanding",
        icon: "👁️"
    }},
    coding_specialized: {{
        title: "Coding",
        subtitle: "Code Generation",
        icon: "💻"
    }},
    open_source: {{
        title: "Open Source",
        subtitle: "Community Models",
        icon: "🌟"
    }},
    chinese_models: {{
        title: "Chinese Language",
        subtitle: "Multilingual",
        icon: "🇨🇳"
    }},
    experimental: {{
        title: "Experimental",
        subtitle: "Cutting Edge",
        icon: "🔬"
    }},
    flagship: {{
        title: "Flagship",
        subtitle: "Top-Tier Paid",
        icon: "💎"
    }},
    premium: {{
        title: "Premium",
        subtitle: "High Quality Paid",
        icon: "⭐"
    }},
    advanced_reasoning: {{
        title: "Advanced Reasoning",
        subtitle: "Extended Thinking",
        icon: "🎯"
    }},
    multimodal: {{
        title: "Multimodal",
        subtitle: "Vision + Language",
        icon: "🖼️"
    }},
    large_language: {{
        title: "Large Language",
        subtitle: "70B+ Parameters",
        icon: "🏔️"
    }},
    capable_general: {{
        title: "Capable General",
        subtitle: "Versatile Paid",
        icon: "🎪"
    }},
    efficient: {{
        title: "Efficient",
        subtitle: "Balanced Paid",
        icon: "⚙️"
    }},
    specialized: {{
        title: "Specialized",
        subtitle: "Specific Use Cases",
        icon: "🎨"
    }}
}};

export function getAllFreeModels() {{
    const all = [];
    Object.entries(OPENROUTER_FREE_MODELS).forEach(([tier, models]) => {{
        models.forEach(model => all.push({{ ...model, tier, is_free: true }}));
    }});
    return all;
}}

export function getAllPaidModels() {{
    const all = [];
    Object.entries(OPENROUTER_PAID_MODELS).forEach(([tier, models]) => {{
        models.forEach(model => all.push({{ ...model, tier, is_free: false }}));
    }});
    return all;
}}

export function getAllModels() {{
    return [...getAllFreeModels(), ...getAllPaidModels()];
}}

export function getRecommendedModelIds() {{
    return getAllFreeModels().filter(m => m.recommended).map(m => m.id);
}}

export function getModelsByTier(tier) {{
    return getAllModels().filter(m => m.tier === tier);
}}
'''

# Write to output file
with open('app/frontend/src/config/models.js', 'w', encoding='utf-8') as f:
    f.write(js_content)

print("✅ Successfully converted Python models to JavaScript!")
print(f"📊 Free models: {len([m for tier in OPENROUTER_FREE_MODELS.values() for m in tier])}")
print(f"📊 Paid models: {len([m for tier in OPENROUTER_PAID_MODELS.values() for m in tier])}")
