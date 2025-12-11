# Model Preferences Migration Fix

## Date: December 11, 2025

## Problem

The `/api/settings/model-preferences` endpoint is returning **old model IDs** that don't exist in the new comprehensive model configuration.

### Example Mismatches

**Database (Old IDs):**
```json
{
  "enabled_models": [
    "qwen/qwen-3-14b:free",        // ❌ Doesn't exist
    "qwen/qwen-3-32b:free",         // ❌ Doesn't exist  
    "google/gemma-3-4b-it:free",    // ❌ Old format
    "google/gemini-2.0-flash:free", // ❌ Missing "-exp"
    "rekaai/reka-flash-3:free",     // ❌ Doesn't exist
    ...
  ]
}
```

**New Configuration (Correct IDs):**
```python
{
  "qwen/qwen3-8b:free",              // ✅ Exists
  "qwen/qwen3-32b:free",             // ✅ Exists
  "google/gemma-3-4b-it:free",       // ✅ Exists (same)
  "google/gemini-2.0-flash-exp:free", // ✅ Correct format
  ...
}
```

## Root Cause

When updating from the old `models.js` (30 models) to the new comprehensive configuration (116 models), the model IDs changed:
- Old config used naming like `qwen-3-14b`
- New config uses `qwen3-8b`, `qwen3-30b-a3b`, etc.
- Some models renamed: `gemini-2.0-flash` → `gemini-2.0-flash-exp`

The database still has the old IDs saved from previous user selections.

## Impact

- ❌ Frontend displays "enabled" toggle for non-existent models
- ❌ Backend would try to use invalid model IDs
- ❌ User's actual model preferences don't match UI state
- ❌ Recommended models aren't properly pre-selected

## Solution

### Option 1: Clear Preferences (Recommended) ✅

**Created:** `migrate_model_preferences.py`

This script:
1. Connects to SQLite database
2. Shows current preferences
3. Asks for user confirmation
4. Clears all `model_preferences` table
5. Users re-select from new 116-model list

**Advantages:**
- ✅ Clean slate with correct model IDs
- ✅ Users see all 116 new models
- ✅ Can select from improved categorization
- ✅ Simple and safe migration

**Disadvantages:**
- ⚠️ Users need to re-select their models (5-10 minutes)

### Option 2: Map Old to New IDs

Create a mapping dictionary to convert old IDs to new ones.

**Advantages:**
- ✅ Preserves user selections
- ✅ No user action required

**Disadvantages:**
- ❌ Complex mapping (many don't have 1:1 equivalents)
- ❌ User may have wanted different models
- ❌ Doesn't expose new models to user

**Verdict:** Option 1 is better because:
1. Model ecosystem changed significantly (30→116 models)
2. New categories and capabilities
3.  Clean migration is more reliable

## Migration Script Usage

### Step 1: Run Migration Script
```bash
python migrate_model_preferences.py
```

**Output:**
```
============================================================
Model Preferences Migration Script
============================================================

This script will clear all saved model preferences.
Users will need to re-select their models from the new list.

Do you want to continue? (yes/no): yes

📊 Found 1 old preference record(s)
   User: default, Models: 31

✅ Successfully cleared old model preferences
ℹ️  Users will need to re-select their preferred models from the new list

============================================================
Migration completed successfully!
============================================================

Next steps:
1. Restart the backend server (if running)
2. Hard reload the frontend (Ctrl+Shift+R)
3. Go to Models page and select your preferred models
```

### Step 2: Restart Backend
The backend typically auto-reloads, but if needed:
```bash
# Stop current server (Ctrl+C)
python app/backend/server_new.py
```

### Step 3: Hard Reload Frontend
In browser:
- **Windows/Linux:** `Ctrl + Shift + R`
- **Mac:** `Cmd + Shift + R`

### Step 4: Re-select Models
1. Navigate to `http://localhost:9992/models`
2. Click "Free Models" tab
3. Choose from 3 modes:
   - **Recommended Only** (32 models) - Best starting point
   - **Enable All** (59 models) - Use everything
   - **User Preferences** - Manually toggle individual models

## Verification

### Before Migration
```bash
curl http://localhost:9991/api/settings/model-preferences
```

**Response:**
```json
{
  "enabled_models": [
    "qwen/qwen-3-14b:free",  // ❌ Old ID
    ...  
  ]
}
```

### After Migration
```bash
curl http://localhost:9991/api/settings/model-preferences  
```

**Response:**
```json
{
  "enabled_models": []  // ✅ Empty - ready for fresh selection
}
```

### After User Re-selects
```json
{
  "enabled_models": [
    "meta-llama/llama-3.3-70b-instruct:free",  // ✅ Valid ID
    "deepseek/deepseek-r1:free",               // ✅ Valid ID
    "qwen/qwen3-8b:free",                      // ✅ Valid ID
    ...
  ]
}
```

## Database Schema

**Table:** `model_preferences`

| Column | Type | Description |
|--------|------|-------------|
| user_id | TEXT | Primary key (default: "default") |
| enabled_models | TEXT | JSON array of model IDs |
| updated_at | TEXT | ISO timestamp |

**Migration Impact:**
- ✅ Table structure unchanged
- ✅ Only data cleared, not schema
- ✅ Safe to rollback (backup first!)

## Backup (Optional but Recommended)

Before running migration:
```bash
# Backup database
Copy-Item -Path "app\backend\DB\vegaAIagent.db" -Destination "app\backend\DB\vegaAIagent.db.backup"
```

To restore if needed:
```bash
# Restore from backup
Copy-Item -Path "app\backend\DB\vegaAIagent.db.backup" -Destination "app\backend\DB\vegaAIagent.db" -Force
```

## Alternative: Manual SQL

If you prefer SQL directly:
```sql
-- Check current preferences
SELECT * FROM model_preferences;

-- Clear preferences
DELETE FROM model_preferences;

-- Verify cleared
SELECT * FROM model_preferences;
```

## Summary

| Item | Status |
|------|--------|
| **Migration Script** | ✅ Created: `migrate_model_preferences.py` |
| **User Action Required** | ⚠️ Run script + re-select models |
| **Estimated Time** | 5-10 minutes |
| **Risk Level** | 🟢 Low (only preference data, reversible) |
| **Backup Recommended** | ✅ Yes (copy database file) |

## Files Created

- `migrate_model_preferences.py` - Migration script
- This documentation

## Next Steps

1. ✅ **Backup database** (optional but recommended)
2. 🔄 **Run migration script** (`python migrate_model_preferences.py`)
3. 🔄 **Type "yes" when prompted**
4. 🔄 **Hard reload browser** (Ctrl+Shift+R)
5. 🔄 **Go to Models page** and select preferred models
6. ✅ **Test** - preferences should now save correctly with new IDs

The migration will give users a fresh start with the complete 116-model catalog! 🚀
