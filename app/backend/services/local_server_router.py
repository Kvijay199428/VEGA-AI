"""
Local Server Router - Multi-Server LLM Management
Supports: Ollama, LM Studio, LocalAI, vLLM
"""

import json
import os
import asyncio
import aiohttp
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path


class LocalServerRouter:
    """
    Route requests to local LLM servers on different ports.
    Supports multiple server types with different API formats.
    """
    
    def __init__(self, storage_path: str = "data/local_servers.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.servers: List[Dict[str, Any]] = []
        self.load_servers()
    
    def load_servers(self) -> None:
        """Load registered servers from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.servers = json.load(f)
            except Exception as e:
                print(f"Error loading servers: {e}")
                self.servers = []
        else:
            self.servers = []
    
    def save_servers(self) -> None:
        """Save servers to storage"""
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.servers, f, indent=2)
        except Exception as e:
            print(f"Error saving servers: {e}")
    
    def register_server(
        self,
        name: str,
        url: str,
        server_type: str,
        description: str = ""
    ) -> Dict[str, Any]:
        """
        Register a new local server
        
        Args:
            name: Friendly name for server
            url: Full URL with port (e.g., http://localhost:14027)
            server_type: ollama, lm-studio, localai, vllm, other
            description: Optional description
        
        Returns:
            Dict[str, Any]: Complete server object with all fields
        """
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            raise ValueError("URL must start with http:// or https://")
        
        # NOTE: Allow duplicate URLs - registration is per-model, not per-URL
        # Users can register the same server multiple times for different models
        
        server_id = f"local-{int(datetime.now().timestamp() * 1000)}"
        
        new_server = {
            "id": server_id,
            "name": name,
            "url": url.rstrip('/'),  # Remove trailing slash
            "type": server_type,
            "description": description,
            "addedAt": datetime.now().isoformat(),
            "status": "unknown",
            "modelCount": 0,
            "registeredModels": [],  # Track which models are registered from this server
            "lastChecked": None
        }
        
        self.servers.append(new_server)
        self.save_servers()
        
        return new_server
    
    def get_server(self, server_id: str) -> Optional[Dict[str, Any]]:
        """Get server by ID"""
        return next((s for s in self.servers if s['id'] == server_id), None)
    
    def get_all_servers(self) -> List[Dict[str, Any]]:
        """Get all registered servers"""
        return self.servers
    
    def delete_server(self, server_id: str) -> bool:
        """Delete a server"""
        initial_count = len(self.servers)
        self.servers = [s for s in self.servers if s['id'] != server_id]
        
        if len(self.servers) < initial_count:
            self.save_servers()
            return True
        return False
    
    async def test_connection(self, server_id: str) -> Dict[str, Any]:
        """
        Test connection to a server
        
        Returns:
            {
                "status": "healthy" | "error",
                "message": str,
                "responseTime": float,
                "modelCount": int
            }
        """
        server = self.get_server(server_id)
        if not server:
            return {"status": "error", "message": "Server not found"}
        
        start_time = datetime.now()
        
        try:
            if server['type'] == 'ollama':
                result = await self._test_ollama(server['url'])
            elif server['type'] == 'lm-studio':
                result = await self._test_lm_studio(server['url'])
            elif server['type'] == 'localai':
                result = await self._test_localai(server['url'])
            elif server['type'] == 'vllm':
                result = await self._test_vllm(server['url'])
            else:
                result = await self._test_generic(server['url'])
            
            response_time = (datetime.now() - start_time).total_seconds()
            
            # Update server status
            server['status'] = result['status']
            server['modelCount'] = result.get('modelCount', 0)
            server['lastChecked'] = datetime.now().isoformat()
            self.save_servers()
            
            return {
                **result,
                "responseTime": response_time
            }
        
        except Exception as e:
            server['status'] = 'error'
            server['lastChecked'] = datetime.now().isoformat()
            self.save_servers()
            
            return {
                "status": "error",
                "message": f"Connection failed: {str(e)}",
                "responseTime": (datetime.now() - start_time).total_seconds()
            }
    
    async def test_connection_without_save(
        self,
        url: str,
        server_type: str
    ) -> Dict[str, Any]:
        """
        Test connection to a server WITHOUT saving it to storage
        Used by wizard to test before final registration
        
        Args:
            url: Server URL
            server_type: Server type (ollama, lm-studio, etc.)
        
        Returns:
            {
                "status": "healthy" | "error",
                "message": str,
                "responseTime": float,
                "modelCount": int
            }
        """
        start_time = datetime.now()
        
        try:
            if server_type == 'ollama':
                result = await self._test_ollama(url)
            elif server_type == 'lm-studio':
                result = await self._test_lm_studio(url)
            elif server_type == 'localai':
                result = await self._test_localai(url)
            elif server_type == 'vllm':
                result = await self._test_vllm(url)
            else:
                result = await self._test_generic(url)
            
            response_time = (datetime.now() - start_time).total_seconds()
            
            return {
                **result,
                "responseTime": response_time
            }
        
        except Exception as e:
            return {
                "status": "error",
                "message": f"Connection failed: {str(e)}",
                "responseTime": (datetime.now() - start_time).total_seconds()
            }

    
    async def _test_ollama(self, url: str) -> Dict[str, Any]:
        """Test Ollama server connection"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/api/tags", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models = data.get('models', [])
                    return {
                        "status": "healthy",
                        "message": f"✅ Ollama server responding ({len(models)} models)",
                        "modelCount": len(models)
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"HTTP {resp.status}"
                    }
    
    async def _test_lm_studio(self, url: str) -> Dict[str, Any]:
        """Test LM Studio server connection"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/v1/models", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models = data.get('data', [])
                    return {
                        "status": "healthy",
                        "message": f"✅ LM Studio responding ({len(models)} models)",
                        "modelCount": len(models)
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"HTTP {resp.status}"
                    }
    
    async def _test_localai(self, url: str) -> Dict[str, Any]:
        """Test LocalAI server connection"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/v1/models", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models = data.get('data', [])
                    return {
                        "status": "healthy",
                        "message": f"✅ LocalAI responding ({len(models)} models)",
                        "modelCount": len(models)
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"HTTP {resp.status}"
                    }
    
    async def _test_vllm(self, url: str) -> Dict[str, Any]:
        """Test vLLM server connection"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/v1/models", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    models = data.get('data', [])
                    return {
                        "status": "healthy",
                        "message": f"✅ vLLM responding ({len(models)} models)",
                        "modelCount": len(models)
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"HTTP {resp.status}"
                    }
    
    async def _test_generic(self, url: str) -> Dict[str, Any]:
        """Test generic server connection"""
        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as resp:
                return {
                    "status": "healthy" if resp.status == 200 else "error",
                    "message": f"Server responding (HTTP {resp.status})"
                }
    
    async def detect_models(self, server_id: str) -> Dict[str, Any]:
        """
        Detect all available models on a server
        
        Returns:
            {
                "status": "success" | "error",
                "models": [
                    {
                        "id": str,
                        "name": str,
                        "size": str (optional),
                        "modified": str (optional)
                    }
                ]
            }
        """
        server = self.get_server(server_id)
        if not server:
            return {"status": "error", "message": "Server not found"}
        
        try:
            if server['type'] == 'ollama':
                models = await self._detect_ollama_models(server['url'])
            elif server['type'] == 'lm-studio':
                models = await self._detect_lm_studio_models(server['url'])
            elif server['type'] == 'localai':
                models = await self._detect_localai_models(server['url'])
            elif server['type'] == 'vllm':
                models = await self._detect_vllm_models(server['url'])
            else:
                return {"status": "error", "message": "Model detection not supported for this server type"}
            
            server['modelCount'] = len(models)
            self.save_servers()
            
            return {
                "status": "success",
                "models": models,
                "count": len(models)
            }
        
        except Exception as e:
            return {
                "status": "error",
                "message": f"Detection failed: {str(e)}"
            }
    
    async def detect_models_from_config(
        self,
        url: str,
        server_type: str
    ) -> Dict[str, Any]:
        """
        Detect models from server config WITHOUT requiring server_id
        Used by wizard before server is permanently registered
        
        Args:
            url: Server URL  
            server_type: Server type (ollama, lm-studio, etc.)
        
        Returns:
            {
                "status": "success" | "error",
                "models": [model objects],
                "count": int
            }
        """
        try:
            if server_type == 'ollama':
                models = await self._detect_ollama_models(url)
            elif server_type == 'lm-studio':
                models = await self._detect_lm_studio_models(url)
            elif server_type == 'localai':
                models = await self._detect_localai_models(url)
            elif server_type == 'vllm':
                models = await self._detect_vllm_models(url)
            else:
                return {"status": "error", "message": "Model detection not supported for this server type"}
            
            return {
                "status": "success",
                "models": models,
                "count": len(models)
            }
        
        except Exception as e:
            return {
                "status": "error",
                "message": f"Detection failed: {str(e)}"
            }

    
    async def _detect_ollama_models(self, url: str) -> List[Dict[str, Any]]:
        """Detect models from Ollama server"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/api/tags", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return [
                        {
                            "id": model['name'],
                            "name": model['name'].split(':')[0],
                            "fullName": model['name'],
                            "size": model.get('size', 'Unknown'),
                            "modified": model.get('modified_at', '')
                        }
                        for model in data.get('models', [])
                    ]
                return []
    
    async def _detect_lm_studio_models(self, url: str) -> List[Dict[str, Any]]:
        """Detect models from LM Studio server"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/v1/models", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return [
                        {
                            "id": model['id'],
                            "name": model['id'],
                            "fullName": model['id'],
                            "owned_by": model.get('owned_by', '')
                        }
                        for model in data.get('data', [])
                    ]
                return []
    
    async def _detect_localai_models(self, url: str) -> List[Dict[str, Any]]:
        """Detect models from LocalAI server"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/v1/models", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return [
                        {
                            "id": model['id'],
                            "name": model['id'],
                            "fullName": model['id']
                        }
                        for model in data.get('data', [])
                    ]
                return []
    
    async def _detect_vllm_models(self, url: str) -> List[Dict[str, Any]]:
        """Detect models from vLLM server"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{url}/v1/models", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return [
                        {
                            "id": model['id'],
                            "name": model['id'],
                            "fullName": model['id']
                        }
                        for model in data.get('data', [])
                    ]
                return []
    
    def register_models(self, server_id: str, model_ids: List[str]) -> bool:
        """
        Register selected models for a server
        
        Args:
            server_id: Server ID
            model_ids: List of model IDs to register
        
        Returns:
            True if successful
        """
        server = self.get_server(server_id)
        if not server:
            return False
        
        # Convert to new structure: [{"id": model_id, "enabled": True}, ...]
        models = [{"id": model_id, "enabled": True} for model_id in model_ids]
        server['registeredModels'] = models
        self.save_servers()
        return True
    
    def _normalize_models(self, models):
        """Normalize models to new structure for backward compatibility"""
        if not models:
            return []
        # If old format (list of strings), convert to new format
        if isinstance(models[0], str):
            return [{"id": model_id, "enabled": True} for model_id in models]
        return models
    
    def toggle_model(self, server_id: str, model_id: str, enabled: bool) -> bool:
        """
        Toggle a model's enabled state
        
        Args:
            server_id: Server ID
            model_id: Model ID to toggle
            enabled: New enabled state
        
        Returns:
            True if successful
        """
        server = self.get_server(server_id)
        if not server:
            return False
        
        # Normalize to new structure
        models = self._normalize_models(server.get('registeredModels', []))
        
        # Find and update the model
        for model in models:
            if model['id'] == model_id:
                model['enabled'] = enabled
                break
        
        server['registeredModels'] = models
        self.save_servers()
        return True
    
    def get_all_registered_models(self) -> List[Dict[str, str]]:
        """
        Get all registered models across all servers
        
        Returns:
            List of {server_id, server_url, model_id, enabled}
        """
        registered = []
        for server in self.servers:
            models = self._normalize_models(server.get('registeredModels', []))
            for model in models:
                registered.append({
                    "server_id": server['id'],
                    "server_url": server['url'],
                    "model_id": model['id'],
                    "enabled": model.get('enabled', True)
                })
        return registered
    
    async def generate(
        self,
        server_id: str,
        model_id: str,
        prompt: str,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Generate response from local model
        
        Args:
            server_id: ID of registered server
            model_id: Model identifier
            prompt: User prompt
            stream: Whether to stream response
        
        Returns:
            Generated response or error
        """
        server = self.get_server(server_id)
        if not server:
            return {"error": "Server not found"}
        
        try:
            if server['type'] == 'ollama':
                return await self._generate_ollama(server['url'], model_id, prompt, stream)
            elif server['type'] == 'lm-studio':
                return await self._generate_lm_studio(server['url'], model_id, prompt)
            elif server['type'] == 'localai':
                return await self._generate_localai(server['url'], model_id, prompt)
            elif server['type'] == 'vllm':
                return await self._generate_vllm(server['url'], model_id, prompt)
            else:
                return {"error": "Generation not supported for this server type"}
        
        except Exception as e:
            return {"error": f"Generation failed: {str(e)}"}
    
    async def _generate_ollama(
        self,
        url: str,
        model_id: str,
        prompt: str,
        stream: bool
    ) -> Dict[str, Any]:
        """Generate with Ollama"""
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": model_id,
                "prompt": prompt,
                "stream": stream
            }
            
            async with session.post(
                f"{url}/api/generate",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=300)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        "response": data.get('response', ''),
                        "model": model_id,
                        "server": url
                    }
                else:
                    return {"error": f"HTTP {resp.status}"}
    
    async def _generate_lm_studio(
        self,
        url: str,
        model_id: str,
        prompt: str
    ) -> Dict[str, Any]:
        """Generate with LM Studio"""
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": model_id,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 4096
            }
            
            async with session.post(
                f"{url}/v1/chat/completions",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=300)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        "response": data['choices'][0]['message']['content'],
                        "model": model_id,
                        "server": url
                    }
                else:
                    return {"error": f"HTTP {resp.status}"}
    
    async def _generate_localai(
        self,
        url: str,
        model_id: str,
        prompt: str
    ) -> Dict[str, Any]:
        """Generate with LocalAI"""
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": model_id,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 4096
            }
            
            async with session.post(
                f"{url}/v1/chat/completions",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=300)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        "response": data['choices'][0]['message']['content'],
                        "model": model_id,
                        "server": url
                    }
                else:
                    return {"error": f"HTTP {resp.status}"}
    
    async def _generate_vllm(
        self,
        url: str,
        model_id: str,
        prompt: str
    ) -> Dict[str, Any]:
        """Generate with vLLM"""
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": model_id,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 4096
            }
            
            async with session.post(
                f"{url}/v1/chat/completions",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=300)
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return {
                        "response": data['choices'][0]['message']['content'],
                        "model": model_id,
                        "server": url
                    }
                else:
                    return {"error": f"HTTP {resp.status}"}


# Global instance
_router_instance = None

def get_router() -> LocalServerRouter:
    """Get global router instance"""
    global _router_instance
    if _router_instance is None:
        _router_instance = LocalServerRouter()
    return _router_instance
