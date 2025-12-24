"""
Production-level AI Visa + Living + Culture + Tourism Intelligence Service
Comprehensive LLM-powered platform using LangChain and Groq
Includes complete culture, lifestyle, dining, tourism & social adaptation features
"""

import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
import hashlib
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.text_splitter import RecursiveCharacterTextSplitter
import asyncio

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()


class RiskLevel(Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class DocumentType(Enum):
    PASSPORT = "passport"
    ID_CARD = "id_card"
    RESUME = "resume"
    TRANSCRIPT = "transcript"
    BANK_STATEMENT = "bank_statement"
    VISA = "visa"
    DIPLOMA = "diploma"
    EMPLOYMENT_LETTER = "employment_letter"


class InterviewType(Enum):
    VISA_EMBASSY = "visa_embassy"
    JOB_HR = "job_hr"
    CULTURE_FIT = "culture_fit"


class ScenarioType(Enum):
    OFFICE_FIRST_DAY = "office_first_day"
    HOTEL_CHECKIN = "hotel_checkin"
    POLICE_ENCOUNTER = "police_encounter"
    VISA_INTERVIEW = "visa_interview"
    RESTAURANT = "restaurant"
    PUBLIC_TRANSPORT = "public_transport"
    SHOPPING = "shopping"
    CASUAL_SOCIAL = "casual_social"


class CacheManager:
    """In-memory cache with TTL"""
    def __init__(self, ttl_minutes: int = 60):
        self.cache = {}
        self.ttl = ttl_minutes * 60
    
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            data, timestamp = self.cache[key]
            if (datetime.now() - timestamp).seconds < self.ttl:
                logger.info(f"Cache hit for key: {key}")
                return data
            del self.cache[key]
        return None
    
    def set(self, key: str, value: Any) -> None:
        self.cache[key] = (value, datetime.now())
        logger.info(f"Cached value for key: {key}")
    
    def clear(self) -> None:
        self.cache.clear()


class ExplainabilityTracker:
    """Track reasoning and sources for explainability"""
    def __init__(self):
        self.explanations = []
    
    def add_explanation(self, step: str, reasoning: str, source: str = "LLM") -> None:
        self.explanations.append({
            "timestamp": datetime.now().isoformat(),
            "step": step,
            "reasoning": reasoning,
            "source": source
        })
    
    def get_chain_of_thought(self) -> List[Dict[str, Any]]:
        return self.explanations
    
    def clear(self) -> None:
        self.explanations = []


class AIGlobalMobilityService:
    """
    Complete AI service: Visa + Living + Culture + Tourism + Social Intelligence
    """
    
    def __init__(self, 
                 groq_api_key: Optional[str] = None,
                 model_name: str = "llama-3.3-70b-versatile",
                 temperature: float = 0.3,
                 cache_ttl_minutes: int = 60,
                 max_retries: int = 3):
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY")
        self.model_name = model_name
        self.temperature = temperature
        self.max_retries = max_retries
        
        self.llm = ChatGroq(
            temperature=temperature,
            groq_api_key=self.groq_api_key,
            model_name=model_name,
            max_retries=max_retries
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=4000,
            chunk_overlap=200
        )
        self.cache = CacheManager(ttl_minutes=cache_ttl_minutes)
        self.explainability = ExplainabilityTracker()
        self.user_memory = {}
        
        logger.info(f"AIGlobalMobilityService initialized with model: {model_name}")
    
    def _safe_json_parse(self, response_text: str) -> Dict[str, Any]:
        """Safely parse JSON from LLM response"""
        try:
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1
            
            if json_start == -1 or json_end <= json_start:
                raise ValueError("No JSON found in response")
            
            json_str = response_text[json_start:json_end]
            return json.loads(json_str)
        except Exception as e:
            logger.error(f"JSON parsing error: {e}")
            raise
    
    def _generate_cache_key(self, *args) -> str:
        """Generate cache key from arguments"""
        key_str = "".join(str(arg) for arg in args)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    # ==================== VISA INTELLIGENCE ====================
    
    async def extract_visa_requirements(self, 
                                       text: str, 
                                       country: Optional[str] = None) -> Dict[str, Any]:
        """Extract visa rules with intelligence"""
        cache_key = self._generate_cache_key("visa_req", country, text[:100])
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        prompt = """You are an expert visa consultant. Extract and structure visa requirements.

Text: {text}

Output JSON:
{{
  "country": "Country name",
  "visa_type": "tourist/work/student/business",
  "required_documents": ["doc1", "doc2"],
  "eligibility_rules": {{"rule": "description"}},
  "processing_time": "days/weeks",
  "fees": {{"amount": 0, "currency": "USD"}},
  "restrictions": ["restriction1"],
  "validity_period": "months",
  "summary": "comprehensive summary"
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["text"]
            ))
            result = await asyncio.create_task(chain.ainvoke({"text": text[:6000]}))
            parsed = self._safe_json_parse(result['text'])
            self.cache.set(cache_key, parsed)
            return parsed
        except Exception as e:
            logger.error(f"Visa extraction failed: {e}")
            raise
    
    async def visa_approval_probability(self, 
                                       user_profile: Dict[str, Any],
                                       visa_rules: Dict[str, Any]) -> Dict[str, Any]:
        """🔮 Predict visa approval probability"""
        
        prompt = """Assess visa approval probability based on profile vs rules.

User Profile: {profile}
Visa Rules: {rules}

Output JSON:
{{
  "approval_score": 0.0-1.0,
  "risk_level": "Low/Medium/High/Critical",
  "matching_criteria": ["criterion1"],
  "mismatching_criteria": ["criterion1"],
  "strength_factors": ["factor1"],
  "weakness_factors": ["factor1"],
  "recommendation": "detailed recommendation",
  "confidence": 0.0-1.0
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["profile", "rules"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "profile": json.dumps(user_profile),
                "rules": json.dumps(visa_rules)
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Approval probability failed: {e}")
            raise
    
    # ==================== CULTURE INTELLIGENCE ====================
    # 1️⃣ Deep Cultural Mindset Understanding
    
    async def analyze_cultural_mindset(self,
                                      country: str,
                                      home_country: Optional[str] = None) -> Dict[str, Any]:
        """🧠 Explain WHY people behave this way - deep cultural psychology"""
        
        cache_key = self._generate_cache_key("cultural_mindset", country, home_country)
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        comparison = f"Compare with {home_country}" if home_country else ""
        
        prompt = """You are a cultural anthropologist. Explain deep cultural mindset and psychology.

Country: {country}
{comparison}

Output JSON:
{{
  "country": "{country}",
  "social_values": {{"value": "why it matters"}},
  "hierarchy_system": "how hierarchy works",
  "formality_level": "High/Medium/Low",
  "time_perception": "monochronic/polychronic",
  "personal_space": "distance + cultural meaning",
  "conflict_handling": "direct/indirect/collaborative",
  "communication_style": "high/low context with examples",
  "individualism_vs_collectivism": "cultural scale",
  "attitude_toward_authority": "explanation",
  "attitude_toward_change": "explanation",
  "core_beliefs": ["belief1", "belief2"],
  "what_foreigners_find_shocking": ["shock1", "shock2", "shock3"],
  "cultural_pride_points": ["point1"],
  "sensitivity_areas": ["area1"],
  "common_misconceptions": ["misconception1"],
  "deepest_culture_insight": "most important thing to understand",
  "adaptation_timeline": "weeks to adapt"
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "comparison"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "comparison": comparison
            }))
            parsed = self._safe_json_parse(result['text'])
            self.cache.set(cache_key, parsed)
            return parsed
        except Exception as e:
            logger.error(f"Cultural mindset analysis failed: {e}")
            raise
    
    async def generate_cultural_brief(self,
                                     country: str,
                                     specific_topics: Optional[List[str]] = None) -> Dict[str, Any]:
        """Generate comprehensive cultural brief for a country"""
        
        cache_key = self._generate_cache_key("cultural_brief", country, specific_topics)
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        topics_section = ""
        if specific_topics:
            topics_section = f"\nFocus on these topics: {', '.join(specific_topics)}"
        
        prompt = """Generate a comprehensive cultural brief for {country}.{topics}

Output JSON:
{{
  "country": "{country}",
  "overview": "Brief cultural overview",
  "etiquette": {{
    "greetings": "how to greet",
    "gestures": ["acceptable", "offensive"],
    "gift_giving": "rules and taboos",
    "visiting_homes": "norms and expectations"
  }},
  "social_norms": {{
    "punctuality": "expectations",
    "dress_code": "general guidelines",
    "public_behavior": "what's acceptable",
    "business_etiquette": "professional norms"
  }},
  "communication": {{
    "directness": "direct/indirect",
    "eye_contact": "norms",
    "personal_space": "distance expectations",
    "taboo_topics": ["topic1", "topic2"]
  }},
  "laws_and_rules": {{
    "common_violations": ["violation1"],
    "alcohol_rules": "regulations",
    "smoking_rules": "regulations",
    "photography_rules": "restrictions"
  }},
  "cultural_taboos": ["taboo1", "taboo2"],
  "do_and_dont": {{
    "do": ["do1", "do2"],
    "dont": ["dont1", "dont2"]
  }},
  "festivals_and_events": ["event1", "event2"],
  "religion_and_beliefs": "overview",
  "business_culture": "overview",
  "tipping_culture": "norms and expectations",
  "emergency_contacts": {{
    "police": "number",
    "ambulance": "number",
    "embassy_info": "general info"
  }}
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "topics"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "topics": topics_section
            }))
            parsed = self._safe_json_parse(result['text'])
            self.cache.set(cache_key, parsed)
            return parsed
        except Exception as e:
            logger.error(f"Cultural brief generation failed: {e}")
            raise
    
    # 2️⃣ Living Habitat & Lifestyle Guide
    
    async def generate_lifestyle_guide(self,
                                      country: str,
                                      city: str,
                                      user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized daily life guide"""
        
        budget = user_profile.get("budget", "medium")
        duration = user_profile.get("duration", "long-term")
        
        prompt = """Create comprehensive lifestyle adaptation guide for daily living.

Country: {country}
City: {city}
Budget: {budget}
Duration: {duration}

Output JSON:
{{
  "location": "{city}, {country}",
  "housing": {{
    "types": ["apartment", "house"],
    "rental_culture": "explanation",
    "average_rent": {{"studio": 0, "1bed": 0, "currency": "USD"}},
    "deposit_rules": "explanation",
    "hidden_costs": ["cost1"],
    "neighborhoods": {{"budget": ["area1"], "family": ["area1"]}}
  }},
  "public_transport": {{
    "system_types": ["metro", "bus"],
    "norms": ["norm1"],
    "dos": ["do1"],
    "donts": ["dont1"],
    "monthly_cost": "cost estimate"
  }},
  "grocery_shopping": {{
    "store_types": ["supermarket", "market"],
    "norms": ["norm1"],
    "best_times": "when to shop",
    "bargaining_acceptable": true
  }},
  "utilities": {{
    "providers": ["provider1"],
    "monthly_cost": "cost estimate",
    "setup_time": "days to setup"
  }},
  "waste_disposal": {{
    "rules": ["rule1"],
    "recycling": "how it works",
    "fines": "penalties"
  }},
  "daily_surprises": ["surprise1"],
  "foreigner_mistakes": ["mistake1"],
  "cost_of_living": {{"rent": 0, "food": 0, "transport": 0, "total": 0}},
  "lifestyle_tips": ["tip1"],
  "adaptation_timeline": "weeks/months"
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "city", "budget", "duration"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "city": city,
                "budget": budget,
                "duration": duration
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Lifestyle guide failed: {e}")
            raise
    
    # 3️⃣ Food & Dining Culture
    
    async def get_food_culture_guide(self,
                                    country: str,
                                    cuisine_type: Optional[str] = None) -> Dict[str, Any]:
        """🍽️ Complete food etiquette and dining culture guide"""
        
        cache_key = self._generate_cache_key("food_culture", country)
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        prompt = """Provide comprehensive food and dining culture guide for {country}.

Output JSON:
{{
  "country": "{country}",
  "eating_etiquette": {{
    "utensils": "what to use",
    "table_manners": ["manner1"],
    "proper_posture": "how to sit",
    "pacing": "fast/slow explanation",
    "finishing_signal": "when done",
    "declining_food": "how to refuse politely"
  }},
  "tipping_culture": {{
    "is_expected": true,
    "percentage": "15%-20% or fixed",
    "situations": {{"restaurant": "percent", "delivery": "amount"}},
    "card_vs_cash": "expectations"
  }},
  "ordering_food": {{
    "language_challenges": ["challenge1"],
    "polite_phrases": ["phrase1"],
    "menu_reading": ["tip1"],
    "common_dishes": ["dish1"],
    "avoid_as_foreigner": ["food1"]
  }},
  "dietary_restrictions": {{
    "how_to_communicate": "best approach",
    "common_terms": {{"vegan": "local word"}},
    "vegetarian_acceptance": "High/Medium/Low",
    "allergies_terminology": {{"peanut": "local term"}}
  }},
  "street_food_safety": {{
    "safety_level": "Safe/Caution/Avoid",
    "best_stall_signs": ["indicator1"],
    "hygiene_checks": ["what to look for"],
    "prevention_tips": ["tip1"]
  }},
  "dining_out_culture": {{
    "reservation_needed": true,
    "dress_code": {{"casual": "jeans ok", "formal": "suit required"}},
    "meal_times": "when people eat",
    "social_aspects": ["aspect1"],
    "payment_etiquette": "who pays"
  }},
  "food_not_to_order": {{
    "taboo_foods": ["food1"],
    "reasons": ["reason1"]
  }},
  "food_translation": {{
    "ingredients": {{"ingredient": "local name"}},
    "cooking_methods": {{"boiled": "local term"}},
    "allergies": {{"shellfish": "local term"}}
  }},
  "restaurant_types": ["type1"],
  "local_experiences": ["experience1"],
  "eating_mistakes": ["mistake1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country"]
            ))
            result = await asyncio.create_task(chain.ainvoke({"country": country}))
            parsed = self._safe_json_parse(result['text'])
            self.cache.set(cache_key, parsed)
            return parsed
        except Exception as e:
            logger.error(f"Food culture guide failed: {e}")
            raise
    
    # 4️⃣ Tourism Intelligence
    
    async def get_tourism_intelligence(self,
                                      country: str,
                                      city: str,
                                      interests: List[str]) -> Dict[str, Any]:
        """🧳 Tourism guide with hidden spots, scams, crowd prediction"""
        
        prompt = """Provide tourism intelligence beyond typical guides.

Country: {country}
City: {city}
Interests: {interests}

Output JSON:
{{
  "location": "{city}, {country}",
  "attractions": [
    {{
      "name": "attraction",
      "type": "monument/museum",
      "must_visit": true,
      "best_time": "time of day",
      "crowd_level": "peak times",
      "entry_fee": {{"cost": 0, "currency": "USD"}},
      "duration": "hours needed"
    }}
  ],
  "hidden_local_spots": [
    {{
      "name": "place name",
      "description": "what makes it special",
      "why_locals_love": "explanation",
      "cost": "cost estimate"
    }}
  ],
  "festivals": [
    {{
      "name": "festival",
      "season": "time of year",
      "significance": "cultural meaning",
      "crowds": "expected crowd level"
    }}
  ],
  "best_seasons": {{
    "weather": "description",
    "crowds": "high/medium/low"
  }},
  "scam_alerts": [
    {{
      "scam": "name",
      "how_it_works": "explanation",
      "red_flags": ["flag1"],
      "prevention": "how to avoid"
    }}
  ],
  "tourist_traps": [
    {{
      "trap": "name",
      "why_avoid": "explanation",
      "alternatives": ["alternative1"]
    }}
  ],
  "crowd_prediction": {{
    "peak_hours": "times to avoid",
    "best_times": "times to visit"
  }},
  "travel_routes": [
    {{
      "name": "route",
      "duration": "hours",
      "stops": ["attraction1"],
      "cost": "total cost"
    }}
  ],
  "budget_tips": ["tip1"],
  "safety_zones": {{"safe": ["area1"], "avoid": ["area1"]}},
  "emergency_contacts": {{"police": "", "embassy": "", "hospital": ""}}
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "city", "interests"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "city": city,
                "interests": ", ".join(interests)
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Tourism intelligence failed: {e}")
            raise
    
    # 5️⃣ Social Interaction Coach
    
    async def get_social_interaction_guide(self,
                                          country: str,
                                          context: Optional[str] = None) -> Dict[str, Any]:
        """🎭 Teach users how to blend in socially"""
        
        cache_key = self._generate_cache_key("social_behavior", country)
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        prompt = """Provide social behavior and interaction coaching for blending in.

Country: {country}
Context: {context}

Output JSON:
{{
  "country": "{country}",
  "greetings": {{
    "formal": "how to greet formally",
    "informal": "casual greeting",
    "physical_greeting": "handshake/bow/kiss",
    "timing": "when to use"
  }},
  "eye_contact_norms": {{
    "direct_contact": "ok or not",
    "duration": "how long is comfortable",
    "power_dynamics": "hierarchy considerations"
  }},
  "body_language": {{
    "personal_space": "distance in cm",
    "touching": "acceptable or not",
    "hand_gestures": [
      {{"gesture": "gesture", "meaning": "what it means", "acceptability": "ok/avoid"}}
    ],
    "posture": "what is respectful"
  }},
  "small_talk_topics": {{
    "safe_topics": ["topic1"],
    "avoid_topics": ["topic1"]
  }},
  "humor_boundaries": {{
    "humor_style": "sarcasm/dark/light",
    "what_is_funny": ["type1"],
    "what_is_offensive": ["type1"]
  }},
  "scenario_coaching": {{
    "meeting_locals": "conversation starters",
    "talking_to_shopkeepers": "how to interact",
    "asking_for_help": "best approach"
  }},
  "social_red_flags": [
    {{
      "behavior": "description",
      "why_offensive": "explanation",
      "how_to_correct": "recovery tip"
    }}
  ],
  "friendship_formation": {{
    "how_friendships_start": "process",
    "pace": "fast/slow",
    "commitment_level": "expectations"
  }},
  "conversation_starters": ["opener1"],
  "what_not_to_say": ["phrase1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "context"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "context": context or "general social interactions"
            }))
            parsed = self._safe_json_parse(result['text'])
            self.cache.set(cache_key, parsed)
            return parsed
        except Exception as e:
            logger.error(f"Social interaction guide failed: {e}")
            raise
    
    # 6️⃣ Dress Code & Appearance
    
    async def get_dress_code_guide(self,
                                  country: str,
                                  city: str,
                                  occasions: List[str]) -> Dict[str, Any]:
        """Comprehensive dress code guidance"""
        
        prompt = """Provide dress code and appearance guidance for different situations.

Country: {country}
City: {city}
Occasions: {occasions}

Output JSON:
{{
  "location": "{city}, {country}",
  "cultural_dress_overview": "general dress culture",
  "dress_codes": [
    {{
      "occasion": "occasion",
      "formality": "formal/business/casual",
      "colors_to_wear": ["color1"],
      "colors_to_avoid": ["color1"],
      "clothing_items": ["item1"],
      "forbidden_items": ["item1"],
      "footwear": "shoe type"
    }}
  ],
  "workplace_dress": {{
    "office": "dress code",
    "client_meeting": "dress code",
    "casual_friday": "expectations"
  }},
  "religious_place_rules": {{
    "temples": "requirements",
    "mosques": "requirements",
    "churches": "requirements"
  }},
  "public_place_rules": {{
    "beaches": "what is acceptable",
    "restaurants": "fine dining vs casual",
    "nightclubs": "dress code"
  }},
  "seasonal_clothing": {{
    "summer": "clothing items",
    "winter": "clothing items",
    "rainy_season": "protection"
  }},
  "grooming_expectations": {{
    "hair": "style norms",
    "facial_hair": "acceptable or not",
    "makeup": "cultural norms",
    "piercings_tattoos": "acceptability"
  }},
  "fashion_faux_pas": ["mistake1"],
  "jewelry_norms": ["norm1"],
  "outfit_tips": ["tip1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "city", "occasions"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "city": city,
                "occasions": ", ".join(occasions)
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Dress code guide failed: {e}")
            raise
    
    # 7️⃣ Law & Safety
    
    async def get_legal_safety_guide(self, country: str) -> Dict[str, Any]:
        """🚨 Laws, safety rules, and emergency guide"""
        
        cache_key = self._generate_cache_key("legal_safety", country)
        cached = self.cache.get(cache_key)
        if cached:
            return cached
        
        prompt = """Provide comprehensive legal and safety guide.

Country: {country}

Output JSON:
{{
  "country": "{country}",
  "common_law_violations": [
    {{
      "law": "law description",
      "why_foreigners_break_it": "explanation",
      "penalty": "punishment",
      "how_to_avoid": "tip",
      "severity": "minor/serious"
    }}
  ],
  "alcohol_smoking": {{
    "drinking_age": "legal age",
    "where_allowed": "locations",
    "public_drinking": "legal or not",
    "smoking_restrictions": "where not allowed"
  }},
  "photography_rules": {{
    "public_photography": "allowed",
    "people_photography": "consent needed",
    "government_buildings": "forbidden"
  }},
  "visa_laws": {{
    "overstay_consequences": "penalties",
    "illegal_work": "serious offense",
    "illegal_activities": ["activity1"]
  }},
  "traffic_rules": {{
    "speed_limits": "typical speeds",
    "violations": ["violation1"],
    "fines": "cost"
  }},
  "public_behavior": {{
    "obscenity": "what is illegal",
    "noise_hours": "quiet hours",
    "littering": "fines"
  }},
  "drug_policy": {{
    "legal_substances": ["substance1"],
    "illegal_substances": ["substance1"],
    "penalties": "severity"
  }},
  "safety_zones": {{
    "safe_areas": ["area1"],
    "avoid_areas": ["area1"],
    "night_safety": "advice"
  }},
  "scam_warnings": [
    {{
      "scam": "name",
      "how_it_works": "explanation",
      "prevention": "how to avoid"
    }}
  ],
  "emergency_services": {{
    "police": "number",
    "ambulance": "number",
    "fire": "number"
  }},
  "embassy": {{
    "address": "location",
    "phone": "number",
    "when_to_contact": "situations"
  }},
  "police_encounter": {{
    "your_rights": ["right1"],
    "what_to_do": "step by step",
    "what_not_to_do": "mistakes"
  }},
  "legal_resources": ["resource1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country"]
            ))
            result = await asyncio.create_task(chain.ainvoke({"country": country}))
            parsed = self._safe_json_parse(result['text'])
            self.cache.set(cache_key, parsed)
            return parsed
        except Exception as e:
            logger.error(f"Legal safety guide failed: {e}")
            raise
    
    # 8️⃣ Language Coach
    
    async def get_language_coach(self,
                                country: str,
                                language: str,
                                proficiency: str = "beginner") -> Dict[str, Any]:
        """🎤 Essential phrases with pronunciation and context"""
        
        prompt = """Provide language learning and phrase coaching.

Country: {country}
Language: {language}
Proficiency Level: {proficiency}

Output JSON:
{{
  "country": "{country}",
  "language": "{language}",
  "proficiency": "{proficiency}",
  "greetings": [
    {{
      "english": "phrase",
      "local": "local phrase",
      "pronunciation": "phonetic",
      "formality": "formal/informal",
      "when_to_use": "context"
    }}
  ],
  "polite_requests": [
    {{
      "request": "what to say",
      "local_phrase": "phrase",
      "alternatives": ["alternate1"]
    }}
  ],
  "emergency_phrases": [
    {{
      "emergency": "type",
      "phrase": "what to say",
      "pronunciation": "how to pronounce"
    }}
  ],
  "shopping_phrases": [
    {{
      "phrase": "phrase",
      "local": "local version",
      "context": "where to use"
    }}
  ],
  "restaurant_ordering": [
    {{
      "phrase": "ordering phrase",
      "local": "local version"
    }}
  ],
  "transportation": [
    {{
      "need": "what you need",
      "phrase": "phrase to use"
    }}
  ],
  "numbers_and_time": {{
    "numbers": "1-10 and key numbers",
    "time_telling": "how to tell time",
    "days_weeks_months": "calendar terms"
  }},
  "common_mistakes": ["mistake1"],
  "accent_tips": ["tip1"],
  "cultural_phrases": ["phrase1"],
  "learning_resources": ["resource1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "language", "proficiency"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "language": language,
                "proficiency": proficiency
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Language coach failed: {e}")
            raise
    
    # 9️⃣ Scenario Simulator
    
    async def simulate_scenario(self,
                               scenario_type: ScenarioType,
                               country: str,
                               user_context: Dict[str, Any]) -> Dict[str, Any]:
        """🎭 Step-by-step behavior guidance for real situations"""
        
        prompt = """Simulate a realistic scenario with step-by-step guidance.

Scenario: {scenario}
Country: {country}
Context: {context}

Output JSON:
{{
  "scenario": "{scenario}",
  "country": "{country}",
  "steps": [
    {{
      "step_number": 1,
      "action": "what to do",
      "what_to_say": "exact phrases",
      "what_not_to_say": ["phrase_to_avoid"],
      "body_language": "non-verbal tips",
      "cultural_note": "cultural context",
      "common_mistake": "what could go wrong"
    }}
  ],
  "overview": "situation summary",
  "cultural_considerations": ["consideration1"],
  "success_indicators": ["indicator1"],
  "recovery_tips": "if something goes wrong",
  "timeline": "how long it takes",
  "confidence_building": ["tip1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["scenario", "country", "context"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "scenario": scenario_type.value,
                "country": country,
                "context": json.dumps(user_context)
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Scenario simulation failed: {e}")
            raise
    
    # 🔟 City & Neighborhood Intelligence
    
    async def get_city_neighborhood_guide(self,
                                        country: str,
                                        city: str,
                                        user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Complete city and neighborhood guide for long-term living"""
        
        prompt = """Provide comprehensive city and neighborhood intelligence.

Country: {country}
City: {city}
User Profile: {profile}

Output JSON:
{{
  "location": "{city}, {country}",
  "city_overview": "general description",
  "neighborhoods": [
    {{
      "name": "neighborhood",
      "vibe": "description",
      "demographics": "who lives there",
      "affordability": "$$$",
      "safety_level": "Safe/Medium/Risky",
      "transportation_access": "good/moderate/poor",
      "amenities": ["amenity1"],
      "best_for": ["student", "family", "young_professional"],
      "dining_nightlife": "description",
      "parks_recreation": ["park1"]
    }}
  ],
  "safe_vs_risky": {{
    "safest_areas": ["area1"],
    "risky_areas": ["area1"],
    "night_safety": "recommendations"
  }},
  "commute_patterns": {{
    "public_transit": "coverage",
    "commute_times": "typical times",
    "bike_friendly": true/false
  }},
  "cost_of_living": {{
    "neighborhood_comparison": {{"area": "price"}},
    "hidden_costs": ["cost1"],
    "best_value": "area recommendation"
  }},
  "expat_friendly": {{
    "expat_areas": ["area1"],
    "community": "international community presence",
    "services": ["service1"]
  }},
  "student_friendly": {{
    "university_areas": ["area1"],
    "student_hangouts": ["place1"],
    "affordability": "cost for students"
  }},
  "family_friendly": {{
    "neighborhoods": ["area1"],
    "schools": "school quality",
    "childcare": "availability",
    "parks_playgrounds": ["place1"]
  }},
  "job_centers": {{
    "business_districts": ["district1"],
    "tech_hubs": ["hub1"],
    "commute_from_residential": "feasibility"
  }},
  "local_events": ["event1"],
  "practical_tips": ["tip1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "city", "profile"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "city": city,
                "profile": json.dumps(user_profile)
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"City neighborhood guide failed: {e}")
            raise
    
    # 1️⃣1️⃣ Social Integration Helper
    
    async def get_social_integration_tips(self,
                                         country: str,
                                         city: str,
                                         duration: str = "long-term") -> Dict[str, Any]:
        """Reduce loneliness and integrate into community"""
        
        prompt = """Provide social integration and community engagement guidance.

Country: {country}
City: {city}
Duration: {duration}

Output JSON:
{{
  "location": "{city}, {country}",
  "cultural_events": [
    {{
      "event": "event name",
      "frequency": "when it happens",
      "cultural_significance": "why it matters",
      "how_to_attend": "step by step",
      "foreigner_friendly": true/false,
      "cost": "entry fee"
    }}
  ],
  "community_groups": [
    {{
      "group": "group name",
      "type": "expat/hobby/professional",
      "where_to_find": "how to discover",
      "activities": ["activity1"],
      "cost": "membership"
    }}
  ],
  "language_exchange": {{
    "how_to_find": "where to look",
    "benefits": ["benefit1"],
    "platforms": ["platform1"],
    "tips_for_success": ["tip1"]
  }},
  "making_friends": {{
    "approaches": ["approach1"],
    "where_to_meet": ["place1"],
    "conversation_starters": ["starter1"],
    "cultural_considerations": ["consideration1"]
  }},
  "friendship_norms": {{
    "how_close_friendships_form": "explanation",
    "commitment_level": "what to expect",
    "social_obligations": ["obligation1"]
  }},
  "networking": {{
    "professional_groups": ["group1"],
    "industry_events": ["event1"],
    "how_to_approach": "networking tips"
  }},
  "online_communities": [
    {{
      "platform": "platform name",
      "communities": ["community1"],
      "how_to_join": "steps"
    }}
  ],
  "dating_scene": {{
    "apps": ["app1"],
    "in_person_venues": ["venue1"],
    "cultural_norms": ["norm1"]
  }},
  "volunteer_opportunities": [
    {{
      "organization": "org name",
      "cause": "what they do",
      "commitment": "time required",
      "how_to_join": "process"
    }}
  ],
  "mental_health_support": ["resource1"],
  "expat_forums": ["forum1"],
  "loneliness_prevention": ["tip1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "city", "duration"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "city": city,
                "duration": duration
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Social integration tips failed: {e}")
            raise
    
    # 1️⃣2️⃣ Unified Country Copilot
    
    async def country_copilot_ask(self, 
                                 country: str,
                                 user_query: str,
                                 context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """🧠 Unified "Ask Anything" country intelligence copilot"""
        
        context_str = json.dumps(context) if context else "{}"
        
        prompt = """You are an expert global mobility AI copilot for {country}.
Answer the user's query with comprehensive, practical guidance.

User Query: {query}
Context: {context}

Output JSON:
{{
  "query_type": "culture/living/dining/tourism/social/legal/other",
  "answer": "detailed comprehensive answer",
  "relevant_insights": ["insight1"],
  "cultural_context": "why this is important",
  "practical_tips": ["tip1"],
  "things_to_avoid": ["thing1"],
  "local_perspective": "how locals would view this",
  "alternatives": ["alternative1"],
  "related_questions": ["question1"],
  "next_steps": ["step1"],
  "confidence_level": 0.0-1.0,
  "sources": ["source1"],
  "estimated_usefulness": "how helpful this is"
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["country", "query", "context"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "country": country,
                "query": user_query,
                "context": context_str
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Copilot query failed: {e}")
            raise
    
    # ==================== PLATFORM FEATURES ====================
    
    def store_user_memory(self, user_id: str, key: str, value: Any) -> None:
        """Store user preference for future reference"""
        if user_id not in self.user_memory:
            self.user_memory[user_id] = {}
        self.user_memory[user_id][key] = value
        logger.info(f"Stored memory for user {user_id}: {key}")
    
    def get_user_memory(self, user_id: str, key: Optional[str] = None) -> Any:
        """Retrieve stored user memory"""
        if user_id not in self.user_memory:
            return None
        if key:
            return self.user_memory[user_id].get(key)
        return self.user_memory[user_id]
    
    def get_explainability_report(self) -> Dict[str, Any]:
        """Get full explainability chain of thought"""
        return {
            "chain_of_thought": self.explainability.get_chain_of_thought(),
            "total_steps": len(self.explainability.explanations),
            "timestamp": datetime.now().isoformat()
        }
    
    def clear_cache(self) -> None:
        """Clear all cached data"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def clear_user_memory(self, user_id: Optional[str] = None) -> None:
        """Clear user memory"""
        if user_id:
            if user_id in self.user_memory:
                del self.user_memory[user_id]
                logger.info(f"Cleared memory for user {user_id}")
        else:
            self.user_memory.clear()
            logger.info("Cleared all user memory")
            
            # ==================== 13️⃣ AI LOCAL CONNECTOR (SMART PEOPLE MATCHING) ====================
    
    async def create_matching_profile(self,
                                     user_id: str,
                                     user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive matching profile for connection discovery"""
        
        prompt = """Analyze user profile and create comprehensive matching profile.

User Profile: {profile}

Output JSON:
{{
  "user_id": "{user_id}",
  "matching_profile": {{
    "purpose": "tourism/study/work/relocation/other",
    "interests": ["interest1", "interest2"],
    "language_comfort": {{"native": ["lang1"], "fluent": ["lang2"], "learning": ["lang3"]}},
    "duration_of_stay": "months/years",
    "current_location": "city, country",
    "personality_type": "introvert/extrovert/ambivert",
    "profession": "profession/student/freelancer",
    "hobbies": ["hobby1", "hobby2"],
    "social_preference": "solo/small_group/large_group",
    "budget_level": "low/medium/high",
    "learning_goals": ["goal1"],
    "cultural_interests": ["interest1"],
    "age_range": "20s/30s/40s/50s+",
    "looking_for": ["locals", "expats", "travelers", "professionals", "students"],
    "communication_style": "casual/formal/friendly",
    "timezone": "timezone",
    "values": ["value1"],
    "unique_traits": ["trait1"]
  }},
  "compatibility_keywords": ["keyword1"],
  "profile_summary": "brief summary for matching",
  "matching_strength": 0.0-1.0
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["profile", "user_id"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "profile": json.dumps(user_profile),
                "user_id": user_id
            }))
            parsed = self._safe_json_parse(result['text'])
            self.store_user_memory(user_id, "matching_profile", parsed)
            return parsed
        except Exception as e:
            logger.error(f"Matching profile creation failed: {e}")
            raise
    
    async def find_connection_matches(self,
                                     user_id: str,
                                     target_country: str,
                                     target_city: str,
                                     connection_types: List[str],
                                     available_profiles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """🎯 Smart context-aware people matching based on multiple criteria"""
        
        user_profile = self.get_user_memory(user_id, "matching_profile")
        if not user_profile:
            raise ValueError("User matching profile not found. Create one first.")
        
        prompt = """Find the best connection matches for a user based on context-aware criteria.

User Profile: {user_profile}
Available Profiles: {available_profiles}
Connection Types: {connection_types}
Location: {city}, {country}

Match people based on:
- Purpose alignment (work/study/tourism/relocation)
- Shared interests and hobbies
- Language compatibility
- Duration overlap
- Personality compatibility
- Professional/educational alignment
- Geographic proximity in city

Output JSON:
{{
  "matches": [
    {{
      "rank": 1,
      "matched_user_id": "user_id",
      "matched_user_name": "name",
      "match_score": 0.0-1.0,
      "match_type": "local/expat/traveler/student/professional",
      "why_matched": "detailed explanation of why they match",
      "common_interests": ["interest1", "interest2"],
      "complementary_strengths": ["strength1"],
      "language_compatibility": "explanation",
      "purpose_alignment": "explanation",
      "introduction_starter": "suggested opening message",
      "shared_experiences": ["experience1"],
      "potential_collaboration": "what they could do together",
      "meeting_suggestions": ["suggestion1"],
      "confidence_level": 0.0-1.0
    }}
  ],
  "matching_summary": "overview of match quality",
  "network_potential": "potential for building network",
  "top_3_matches": ["match1", "match2", "match3"],
  "group_activity_suggestions": ["activity1"],
  "total_quality_matches": 5
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["user_profile", "available_profiles", "connection_types", "city", "country"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "user_profile": json.dumps(user_profile),
                "available_profiles": json.dumps(available_profiles),
                "connection_types": ", ".join(connection_types),
                "city": target_city,
                "country": target_country
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Connection matching failed: {e}")
            raise
    
    async def explain_match_connection(self,
                                      user_a_id: str,
                                      user_b_id: str,
                                      user_a_profile: Dict[str, Any],
                                      user_b_profile: Dict[str, Any]) -> Dict[str, Any]:
        """🔍 Detailed explanation of why two people should connect"""
        
        prompt = """Analyze why two people should connect and provide deep insights.

User A Profile: {profile_a}
User B Profile: {profile_b}

Output JSON:
{{
  "users": {{
    "user_a": "{user_a}",
    "user_b": "{user_b}"
  }},
  "overall_compatibility_score": 0.0-1.0,
  "why_they_match": "comprehensive explanation",
  "shared_values": ["value1"],
  "complementary_differences": ["difference1"],
  "conversation_starters": [
    {{
      "topic": "topic",
      "why_it_works": "explanation",
      "follow_up": "next question"
    }}
  ],
  "common_ground": {{
    "interests": ["interest1"],
    "experiences": ["experience1"],
    "goals": ["goal1"],
    "challenges": ["challenge1"]
  }},
  "potential_synergies": [
    {{
      "synergy": "description",
      "benefit_for_user_a": "how it helps",
      "benefit_for_user_b": "how it helps"
    }}
  ],
  "personality_fit": {{
    "communication_style_match": "explanation",
    "social_energy_compatibility": "match description",
    "decision_making_alignment": "explanation"
  }},
  "activity_suggestions": [
    {{
      "activity": "activity name",
      "why_it_works": "explanation",
      "frequency": "once/regularly",
      "cost": "free/paid"
    }}
  ],
  "potential_challenges": ["challenge1"],
  "how_to_approach": "step by step meeting tips",
  "conversation_dos_and_donts": {{
    "dos": ["do1"],
    "donts": ["dont1"]
  }},
  "long_term_potential": "friendship/professional/both/casual",
  "best_ways_to_stay_connected": ["way1"],
  "mutual_benefit_areas": ["area1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["profile_a", "profile_b", "user_a", "user_b"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "profile_a": json.dumps(user_a_profile),
                "profile_b": json.dumps(user_b_profile),
                "user_a": user_a_id,
                "user_b": user_b_id
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Match explanation failed: {e}")
            raise
    
    async def get_personalized_connection_recommendations(self,
                                                        user_id: str,
                                                        country: str,
                                                        city: str,
                                                        num_recommendations: int = 5) -> Dict[str, Any]:
        """Get personalized recommendations for types of people to connect with"""
        
        user_profile = self.get_user_memory(user_id, "matching_profile")
        if not user_profile:
            raise ValueError("User matching profile not found. Create one first.")
        
        prompt = """Provide personalized recommendations for types of connections to make.

User Profile: {profile}
Location: {city}, {country}

Output JSON:
{{
  "user_id": "{user_id}",
  "location": "{city}, {country}",
  "connection_recommendations": [
    {{
      "recommendation_type": "locals/expats/students/professionals/travelers",
      "why_valuable": "explanation of why this type is important",
      "what_to_look_for": ["characteristic1"],
      "where_to_find": ["place1", "platform1"],
      "conversation_topics": ["topic1"],
      "potential_benefits": ["benefit1"],
      "time_investment": "low/medium/high",
      "compatibility_score": 0.0-1.0,
      "sample_profiles": "types of people in this category",
      "first_meeting_ideas": ["idea1"],
      "long_term_value": "explanation"
    }}
  ],
  "network_building_strategy": {{
    "phase_1": "week 1-2 activities",
    "phase_2": "week 3-4 activities",
    "phase_3": "month 2 activities",
    "long_term": "sustained connection"
  }},
  "platforms_to_use": [
    {{
      "platform": "name",
      "purpose": "what to use it for",
      "how_to_optimize_profile": "tips",
      "what_to_avoid": ["thing1"]
    }}
  ],
  "red_flags_to_watch": ["flag1"],
  "cultural_considerations": ["consideration1"],
  "language_practice_opportunities": ["opportunity1"],
  "success_metrics": {{
    "week_1": "goals",
    "month_1": "goals",
    "month_3": "goals"
  }},
  "personalized_messaging": "how to present yourself"
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["profile", "user_id", "city", "country"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "profile": json.dumps(user_profile),
                "user_id": user_id,
                "city": city,
                "country": country
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Connection recommendations failed: {e}")
            raise
    
    async def match_based_on_interest(self,
                                     user_id: str,
                                     interest: str,
                                     available_profiles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Match people based on specific shared interest"""
        
        user_profile = self.get_user_memory(user_id, "matching_profile")
        if not user_profile:
            raise ValueError("User matching profile not found. Create one first.")
        
        prompt = """Find matches based on specific shared interest.

User Profile: {profile}
Shared Interest: {interest}
Available Profiles: {available_profiles}

Output JSON:
{{
  "interest": "{interest}",
  "interest_matches": [
    {{
      "matched_user": "user_id",
      "proficiency_level": "beginner/intermediate/advanced/expert",
      "shared_passion": "explanation",
      "experience_level": "how experienced",
      "how_they_share_interest": "their involvement",
      "collaboration_opportunities": ["opportunity1"],
      "can_learn_from_each_other": "what each can teach",
      "local_groups_and_communities": ["group1"],
      "event_suggestions": ["event1"],
      "match_score": 0.0-1.0
    }}
  ],
  "interest_community": {{
    "local_groups": ["group1"],
    "meetups": ["meetup1"],
    "online_communities": ["community1"],
    "events_and_workshops": ["event1"]
  }},
  "group_activity_ideas": ["activity1"],
  "learning_opportunities": ["opportunity1"]
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["profile", "interest", "available_profiles", "user_id"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "profile": json.dumps(user_profile),
                "interest": interest,
                "available_profiles": json.dumps(available_profiles),
                "user_id": user_id
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Interest-based matching failed: {e}")
            raise
    
    async def get_connection_introduction_tips(self,
                                              user_id: str,
                                              matched_user_profile: Dict[str, Any],
                                              match_explanation: Dict[str, Any]) -> Dict[str, Any]:
        """Get tips on how to introduce yourself to a matched person"""
        
        user_profile = self.get_user_memory(user_id, "matching_profile")
        if not user_profile:
            raise ValueError("User matching profile not found. Create one first.")
        
        prompt = """Provide personalized introduction tips for making contact with matched person.

Your Profile: {your_profile}
Matched Person Profile: {matched_profile}
Match Analysis: {match_analysis}

Output JSON:
{{
  "introduction_strategy": "overall approach",
  "opening_message_templates": [
    {{
      "template": "message text",
      "tone": "casual/formal/friendly",
      "why_it_works": "explanation",
      "personalization_tips": ["tip1"]
    }}
  ],
  "best_communication_channel": {{
    "platform": "best platform to use",
    "why_best": "explanation",
    "timing": "when to reach out",
    "frequency": "how often to message"
  }},
  "conversation_flow": {{
    "message_1": "first message",
    "message_2": "follow-up",
    "message_3": "suggest meeting",
    "suggested_transition": "from chat to real life"
  }},
  "things_to_mention": ["thing1"],
  "things_to_avoid": ["thing1"],
  "common_interests_to_highlight": ["interest1"],
  "confidence_building": ["tip1"],
  "handling_no_response": "what to do if no reply",
  "first_meeting_proposal": {{
    "location_suggestion": "where to meet",
    "activity_suggestion": "what to do",
    "duration": "how long",
    "timing": "best time",
    "backup_conversation_topics": ["topic1"]
  }},
  "red_flags_during_chat": ["flag1"],
  "safety_tips": ["tip1"],
  "building_rapport": ["tip1"],
  "moving_from_virtual_to_real": "how to suggest meeting",
  "follow_up_after_meeting": "next steps"
}}

Return ONLY valid JSON."""
        
        try:
            chain = LLMChain(llm=self.llm, prompt=PromptTemplate(
                template=prompt, input_variables=["your_profile", "matched_profile", "match_analysis", "user_id"]
            ))
            result = await asyncio.create_task(chain.ainvoke({
                "your_profile": json.dumps(user_profile),
                "matched_profile": json.dumps(matched_user_profile),
                "match_analysis": json.dumps(match_explanation),
                "user_id": user_id
            }))
            return self._safe_json_parse(result['text'])
        except Exception as e:
            logger.error(f"Introduction tips failed: {e}")
            raise
    
    # ==================== PLATFORM FEATURES ====================
    
    def store_user_memory(self, user_id: str, key: str, value: Any) -> None:
        """Store user preference for future reference"""
        if user_id not in self.user_memory:
            self.user_memory[user_id] = {}
        self.user_memory[user_id][key] = value
        logger.info(f"Stored memory for user {user_id}: {key}")
    
    def get_user_memory(self, user_id: str, key: Optional[str] = None) -> Any:
        """Retrieve stored user memory"""
        if user_id not in self.user_memory:
            return None
        if key:
            return self.user_memory[user_id].get(key)
        return self.user_memory[user_id]
    
    def get_explainability_report(self) -> Dict[str, Any]:
        """Get full explainability chain of thought"""
        return {
            "chain_of_thought": self.explainability.get_chain_of_thought(),
            "total_steps": len(self.explainability.explanations),
            "timestamp": datetime.now().isoformat()
        }
    
    def clear_cache(self) -> None:
        """Clear all cached data"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def clear_user_memory(self, user_id: Optional[str] = None) -> None:
        """Clear user memory"""
        if user_id:
            if user_id in self.user_memory:
                del self.user_memory[user_id]
                logger.info(f"Cleared memory for user {user_id}")
        else:
            self.user_memory.clear()
            logger.info("Cleared all user memory")


# Global service instance
ai_service = AIGlobalMobilityService()