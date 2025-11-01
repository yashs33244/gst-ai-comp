"""GSTN API client for fetching GSTR data."""
import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import asyncio

from app.config import settings
from app.lib.logger import get_logger

logger = get_logger(__name__)


class GSTNClient:
    """Client for GSTN API integration."""

    def __init__(self):
        """Initialize GSTN client."""
        self.base_url = settings.gstn_sandbox_base_url
        self.client_id = settings.gstn_client_id
        self.client_secret = settings.gstn_client_secret
        self.username = settings.gstn_username
        self.password = settings.gstn_password
        self.timeout = settings.gstn_api_timeout
        
        self._access_token: Optional[str] = None
        self._token_expiry: Optional[datetime] = None

    async def _get_access_token(self) -> str:
        """
        Get or refresh access token.
        
        Returns:
            Access token string
        """
        # Check if we have a valid token
        if self._access_token and self._token_expiry:
            if datetime.now() < self._token_expiry:
                return self._access_token
        
        # Authenticate to get new token
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                auth_url = f"{self.base_url}/authenticate"
                
                # Note: Actual GSTN auth flow may differ, this is a generic OAuth-like flow
                auth_data = {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "grant_type": "password",
                    "username": self.username,
                    "password": self.password
                }
                
                response = await client.post(auth_url, json=auth_data)
                response.raise_for_status()
                
                data = response.json()
                self._access_token = data.get("access_token")
                
                # Token typically expires in 1 hour
                expires_in = data.get("expires_in", 3600)
                self._token_expiry = datetime.now() + timedelta(seconds=expires_in - 60)
                
                logger.info("gstn_token_obtained", expires_in=expires_in)
                return self._access_token
                
        except Exception as e:
            logger.error("gstn_authentication_failed", error=str(e))
            raise

    async def fetch_gstr_2a(
        self, 
        gstin: str, 
        return_period: str
    ) -> Dict[str, Any]:
        """
        Fetch GSTR-2A data for a given GSTIN and period.
        
        Args:
            gstin: 15-digit GSTIN
            return_period: Return period in MMYYYY format
            
        Returns:
            Dictionary with GSTR-2A data
        """
        try:
            token = await self._get_access_token()
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.base_url}/returns/gstr2a"
                
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                params = {
                    "gstin": gstin,
                    "ret_period": return_period
                }
                
                response = await client.get(url, headers=headers, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                logger.info(
                    "gstr2a_fetched",
                    gstin=gstin,
                    period=return_period,
                    records=len(data.get("b2b", []))
                )
                
                return data
                
        except httpx.HTTPStatusError as e:
            logger.error(
                "gstr2a_fetch_failed",
                gstin=gstin,
                period=return_period,
                status_code=e.response.status_code,
                error=str(e)
            )
            raise
        except Exception as e:
            logger.error("gstr2a_fetch_error", gstin=gstin, period=return_period, error=str(e))
            raise

    async def fetch_gstr_2b(
        self, 
        gstin: str, 
        return_period: str
    ) -> Dict[str, Any]:
        """
        Fetch GSTR-2B data for a given GSTIN and period.
        
        Args:
            gstin: 15-digit GSTIN
            return_period: Return period in MMYYYY format
            
        Returns:
            Dictionary with GSTR-2B data
        """
        try:
            token = await self._get_access_token()
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.base_url}/returns/gstr2b"
                
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                params = {
                    "gstin": gstin,
                    "ret_period": return_period
                }
                
                response = await client.get(url, headers=headers, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                logger.info(
                    "gstr2b_fetched",
                    gstin=gstin,
                    period=return_period,
                    records=len(data.get("docdata", {}).get("b2b", []))
                )
                
                return data
                
        except httpx.HTTPStatusError as e:
            logger.error(
                "gstr2b_fetch_failed",
                gstin=gstin,
                period=return_period,
                status_code=e.response.status_code,
                error=str(e)
            )
            raise
        except Exception as e:
            logger.error("gstr2b_fetch_error", gstin=gstin, period=return_period, error=str(e))
            raise

    async def verify_gstin(self, gstin: str) -> Dict[str, Any]:
        """
        Verify GSTIN and get taxpayer details.
        
        Args:
            gstin: 15-digit GSTIN
            
        Returns:
            Dictionary with taxpayer information
        """
        try:
            token = await self._get_access_token()
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.base_url}/taxpayers/{gstin}"
                
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                
                data = response.json()
                
                logger.info("gstin_verified", gstin=gstin, trade_name=data.get("trade_name"))
                return data
                
        except httpx.HTTPStatusError as e:
            logger.error(
                "gstin_verification_failed",
                gstin=gstin,
                status_code=e.response.status_code,
                error=str(e)
            )
            raise
        except Exception as e:
            logger.error("gstin_verification_error", gstin=gstin, error=str(e))
            raise


# Singleton instance
_gstn_client: Optional[GSTNClient] = None


def get_gstn_client() -> GSTNClient:
    """Get GSTN client singleton instance."""
    global _gstn_client
    if _gstn_client is None:
        _gstn_client = GSTNClient()
    return _gstn_client

