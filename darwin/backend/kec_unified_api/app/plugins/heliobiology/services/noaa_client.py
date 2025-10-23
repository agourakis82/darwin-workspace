"""
NOAA/NASA Solar & Geomagnetic Data Client
Real-time and historical data from space weather APIs
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import httpx
from loguru import logger

from ..config import (
    NOAA_BASE_URL,
    NOAA_GOES_URL,
    NASA_DONKI_URL,
    NASA_API_KEY,
    HELIO_SOLAR_DATA,
    HELIO_GEOMAGNETIC_DATA,
    HELIO_CACHE
)


class NOAAClient:
    """
    Client for NOAA Space Weather Prediction Center (SWPC) and NASA DONKI APIs

    Data sources:
    - NOAA GOES satellite data (solar X-rays, protons)
    - NOAA Kp index (geomagnetic activity)
    - NASA DONKI (Space Weather Database Of Notifications, Knowledge, Information)
    - Geomagnetic storms, solar flares, CMEs
    """

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.cache_dir = HELIO_CACHE
        self.solar_data_dir = HELIO_SOLAR_DATA
        self.geomagnetic_data_dir = HELIO_GEOMAGNETIC_DATA
        logger.info("🌞 NOAA/NASA client initialized")

    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()

    async def get_current_kp_index(self) -> Dict:
        """
        Get current Kp index (planetary geomagnetic activity)

        Kp scale:
        0-2: Quiet
        3-4: Unsettled
        5-6: Active/Minor storm
        7-8: Moderate storm
        9: Major storm
        """
        try:
            url = f"{NOAA_BASE_URL}/planetary_k_index_1m.json"
            response = await self.client.get(url)
            response.raise_for_status()

            data = response.json()

            if not data:
                return {"error": "No data available"}

            latest = data[-1]  # Most recent reading

            # Convert kp to float if it's a string
            kp_value = latest.get("kp", 0)
            if isinstance(kp_value, str):
                try:
                    kp_value = float(kp_value)
                except (ValueError, TypeError):
                    kp_value = 0

            return {
                "timestamp": latest.get("time_tag"),
                "kp_index": kp_value,
                "kp_scale": self._interpret_kp(kp_value),
                "source": "NOAA SWPC",
                "data_quality": "real-time"
            }

        except Exception as e:
            logger.error(f"Error fetching Kp index: {e}")
            return {"error": str(e)}

    async def get_kp_history(self, days: int = 7) -> List[Dict]:
        """Get Kp index history for specified days"""
        try:
            url = f"{NOAA_BASE_URL}/planetary_k_index_1m.json"
            response = await self.client.get(url)
            response.raise_for_status()

            data = response.json()

            # Filter by date range (use timezone-aware datetime)
            from datetime import timezone
            cutoff = datetime.now(timezone.utc) - timedelta(days=days)

            history = []
            for reading in data:
                timestamp = datetime.fromisoformat(reading["time_tag"].replace("Z", "+00:00"))
                if timestamp >= cutoff:
                    # Convert kp to float if it's a string
                    kp_value = reading.get("kp", 0)
                    if isinstance(kp_value, str):
                        try:
                            kp_value = float(kp_value)
                        except (ValueError, TypeError):
                            kp_value = 0

                    history.append({
                        "timestamp": reading["time_tag"],
                        "kp_index": kp_value,
                        "kp_scale": self._interpret_kp(kp_value)
                    })

            return history

        except Exception as e:
            logger.error(f"Error fetching Kp history: {e}")
            return []

    async def get_solar_flares(self, start_date: str, end_date: str) -> List[Dict]:
        """
        Get solar flare events from NASA DONKI

        Args:
            start_date: YYYY-MM-DD
            end_date: YYYY-MM-DD
        """
        try:
            url = f"{NASA_DONKI_URL}/FLR"
            params = {
                "startDate": start_date,
                "endDate": end_date,
                "api_key": NASA_API_KEY
            }

            response = await self.client.get(url, params=params)
            response.raise_for_status()

            flares = response.json()

            # Parse and structure data
            structured_flares = []
            for flare in flares:
                structured_flares.append({
                    "flare_id": flare.get("flrID"),
                    "begin_time": flare.get("beginTime"),
                    "peak_time": flare.get("peakTime"),
                    "end_time": flare.get("endTime"),
                    "class_type": flare.get("classType"),
                    "source_location": flare.get("sourceLocation"),
                    "active_region": flare.get("activeRegionNum"),
                    "linked_events": flare.get("linkedEvents", [])
                })

            logger.info(f"Retrieved {len(structured_flares)} solar flares")
            return structured_flares

        except Exception as e:
            logger.error(f"Error fetching solar flares: {e}")
            return []

    async def get_geomagnetic_storms(self, start_date: str, end_date: str) -> List[Dict]:
        """
        Get geomagnetic storm events from NASA DONKI

        Storm scales (Kp-based):
        G1 (Minor): Kp=5
        G2 (Moderate): Kp=6
        G3 (Strong): Kp=7
        G4 (Severe): Kp=8
        G5 (Extreme): Kp=9
        """
        try:
            url = f"{NASA_DONKI_URL}/GST"
            params = {
                "startDate": start_date,
                "endDate": end_date,
                "api_key": NASA_API_KEY
            }

            response = await self.client.get(url, params=params)
            response.raise_for_status()

            storms = response.json()

            # Parse and structure data
            structured_storms = []
            for storm in storms:
                structured_storms.append({
                    "gst_id": storm.get("gstID"),
                    "start_time": storm.get("startTime"),
                    "observed_time": storm.get("allKpIndex", [{}])[0].get("observedTime") if storm.get("allKpIndex") else None,
                    "kp_index": storm.get("allKpIndex", [{}])[0].get("kpIndex") if storm.get("allKpIndex") else None,
                    "linked_events": storm.get("linkedEvents", [])
                })

            logger.info(f"Retrieved {len(structured_storms)} geomagnetic storms")
            return structured_storms

        except Exception as e:
            logger.error(f"Error fetching geomagnetic storms: {e}")
            return []

    async def get_cmes(self, start_date: str, end_date: str) -> List[Dict]:
        """
        Get Coronal Mass Ejection (CME) events from NASA DONKI

        CMEs can trigger geomagnetic storms 1-3 days after eruption
        """
        try:
            url = f"{NASA_DONKI_URL}/CME"
            params = {
                "startDate": start_date,
                "endDate": end_date,
                "api_key": NASA_API_KEY
            }

            response = await self.client.get(url, params=params)
            response.raise_for_status()

            cmes = response.json()

            # Parse and structure data
            structured_cmes = []
            for cme in cmes:
                # Get CME analysis if available
                analysis = cme.get("cmeAnalyses", [{}])[0] if cme.get("cmeAnalyses") else {}

                structured_cmes.append({
                    "activity_id": cme.get("activityID"),
                    "start_time": cme.get("startTime"),
                    "source_location": cme.get("sourceLocation"),
                    "active_region": cme.get("activeRegionNum"),
                    "speed_km_s": analysis.get("speed"),
                    "type": analysis.get("type"),
                    "latitude": analysis.get("latitude"),
                    "longitude": analysis.get("longitude"),
                    "half_angle": analysis.get("halfAngle"),
                    "linked_events": cme.get("linkedEvents", [])
                })

            logger.info(f"Retrieved {len(structured_cmes)} CME events")
            return structured_cmes

        except Exception as e:
            logger.error(f"Error fetching CMEs: {e}")
            return []

    async def get_current_solar_wind(self) -> Dict:
        """Get current solar wind conditions"""
        try:
            url = f"{NOAA_BASE_URL}/plasma_1_day.json"
            response = await self.client.get(url)
            response.raise_for_status()

            data = response.json()

            if not data:
                return {"error": "No data available"}

            latest = data[-1]  # Most recent reading

            return {
                "timestamp": latest.get("time_tag"),
                "density_cm3": latest.get("density"),
                "speed_km_s": latest.get("speed"),
                "temperature_k": latest.get("temperature"),
                "source": "NOAA DSCOVR satellite",
                "data_quality": "real-time"
            }

        except Exception as e:
            logger.error(f"Error fetching solar wind data: {e}")
            return {"error": str(e)}

    async def get_comprehensive_space_weather(self, days: int = 7) -> Dict:
        """
        Get comprehensive space weather report combining multiple sources

        Returns:
            Combined data: Kp index, solar flares, geomagnetic storms, CMEs, solar wind
        """
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        # Fetch all data in parallel
        kp_current_task = self.get_current_kp_index()
        kp_history_task = self.get_kp_history(days)
        flares_task = self.get_solar_flares(start_str, end_str)
        storms_task = self.get_geomagnetic_storms(start_str, end_str)
        cmes_task = self.get_cmes(start_str, end_str)
        solar_wind_task = self.get_current_solar_wind()

        results = await asyncio.gather(
            kp_current_task,
            kp_history_task,
            flares_task,
            storms_task,
            cmes_task,
            solar_wind_task
        )

        return {
            "period": {
                "start": start_str,
                "end": end_str,
                "days": days
            },
            "current_conditions": {
                "kp_index": results[0],
                "solar_wind": results[5]
            },
            "historical_data": {
                "kp_history": results[1],
                "solar_flares": results[2],
                "geomagnetic_storms": results[3],
                "cmes": results[4]
            },
            "summary": self._generate_summary(results)
        }

    def _interpret_kp(self, kp: float) -> str:
        """Interpret Kp index value"""
        if kp < 3:
            return "Quiet"
        elif kp < 5:
            return "Unsettled"
        elif kp < 7:
            return "Active/Minor Storm"
        elif kp < 9:
            return "Moderate Storm"
        else:
            return "Major Storm"

    def _generate_summary(self, results: list) -> Dict:
        """Generate summary from comprehensive data"""
        kp_current = results[0]
        flares = results[2]
        storms = results[3]

        return {
            "current_alert_level": self._determine_alert_level(kp_current.get("kp_index", 0)),
            "recent_flare_count": len(flares),
            "recent_storm_count": len(storms),
            "max_kp_observed": max([r.get("kp_index", 0) for r in results[1] if r.get("kp_index")], default=0),
            "interpretation": self._generate_interpretation(kp_current, flares, storms)
        }

    def _determine_alert_level(self, kp: float) -> str:
        """Determine alert level based on Kp"""
        if kp >= 7:
            return "HIGH"
        elif kp >= 5:
            return "MODERATE"
        elif kp >= 3:
            return "LOW"
        else:
            return "MINIMAL"

    def _generate_interpretation(self, kp_current: Dict, flares: List, storms: List) -> str:
        """Generate human-readable interpretation"""
        kp = kp_current.get("kp_index", 0)

        interpretations = []

        if kp >= 7:
            interpretations.append("STRONG geomagnetic activity - increased correlation with mental state changes expected")
        elif kp >= 5:
            interpretations.append("MODERATE geomagnetic activity - some correlation with mental states may be observable")
        elif kp >= 3:
            interpretations.append("MILD geomagnetic activity - minor effects possible")
        else:
            interpretations.append("QUIET conditions - minimal geomagnetic influence expected")

        if len(flares) > 5:
            interpretations.append(f"HIGH solar flare activity ({len(flares)} events)")
        elif len(flares) > 0:
            interpretations.append(f"Solar flares detected ({len(flares)} events)")

        if len(storms) > 0:
            interpretations.append(f"Geomagnetic storms observed ({len(storms)} events)")

        return " | ".join(interpretations)
