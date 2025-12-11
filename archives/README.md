# Archives Folder

This folder contains unused, deprecated, or replaced scripts that have been moved out of the active codebase.

## Archive Date
December 11, 2025

## Folder Structure

### `/backend` - Old Backend Files
Contains backend scripts that have been replaced or are no longer in use:

- **`server.py`** (48KB, 1295 lines)
  - **Reason:** Replaced by `server_new.py`
  - **Details:** Large monolithic server file with all routes in one place. The new modular architecture splits routes into separate files (`ai_routes.py`, `settings_routes.py`)
  
- **`server_mongodb_backup.py`** (20KB)
  - **Reason:** Database migration
  - **Details:** Old version using MongoDB. The app now uses SQLite database
  
- **`utills.py`** (1.8KB)
  - **Reason:** Likely a typo/old version
  - **Details:** Utilities file with misspelled name, functionality likely moved to `utils/` folder
  
- **`openrouter_example.py`** (6.9KB)
  - **Reason:** Test/example file
  - **Details:** Example script for testing OpenRouter API integration, not needed in production
  
- **`server_main.txt`** (590 bytes)
  - **Reason:** Old documentation/notes
  - **Details:** Text file containing old server notes or configuration

### `/fix-scripts` - Temporary Fix Scripts
Contains one-time fix scripts used during development:

- **`cleanup_models.py`** (1KB)
  - **Reason:** One-time cleanup script
  - **Details:** Used to clean up model-related data, no longer needed
  
- **`fix_escape_sequences.py`** (997 bytes)
  - **Reason:** One-time fix script
  - **Details:** Fixed escape sequence issues in code
  
- **`fix_models_closing.py`** (906 bytes)
  - **Reason:** One-time fix script
  - **Details:** Fixed model closing issues
  
- **`fix_models_jsx.py`** (1.3KB)
  - **Reason:** One-time fix script
  - **Details:** Fixed JSX syntax issues in Models component
  
- **`fix-generator.ps1`** (382 bytes)
  - **Reason:** One-time fix script
  - **Details:** PowerShell script for fixing generator issues

### `/old-launchers` - Deprecated Launcher Scripts
Contains old launcher/startup scripts that have been replaced:

- **`repair-frontend.py`** (3KB)
  - **Reason:** Replaced by current serve scripts
  - **Details:** Old frontend repair utility
  
- **`start-frontend.py`** (5.4KB)
  - **Reason:** Replaced by `serve-production.py`
  - **Details:** Old frontend launcher script
  
- **`start-fullstack.py`** (5.4KB)
  - **Reason:** Replaced by separate backend/frontend launchers
  - **Details:** Old combined fullstack launcher

## Current Active Scripts

For reference, here are the current active scripts you should use:

### Backend
- `app/backend/server_new.py` - Main modular server
- `app/backend/routes/ai_routes.py` - AI endpoints
- `app/backend/routes/settings_routes.py` - Settings endpoints
- `app/backend/database.py` - SQLite database handler

### Frontend
- `app/serve-production.py` - Production frontend server (port 9992)

### Launchers
Run the backend and frontend separately:
```bash
# Backend
python .\app\backend\server_new.py

# Frontend
python .\app\serve-production.py
```

## Restoration

If you need to restore any of these files:
1. Copy the file from the archives folder back to its original location
2. Check the file paths and dependencies
3. Update any imports or references in other files

## Notes

- These files are kept for reference and potential rollback purposes
- Do not delete without team approval
- If restoring a file, ensure it's compatible with the current codebase
