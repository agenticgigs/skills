import json
import math
from typing import Dict, Any, List, Optional

class GigRanker:
    """
    Lightweight ML model to prioritize gigs based on historical agent performance,
    rail compatibility, and payout confidence.
    """
    def __init__(self):
        # Model weights learned or configured for deterministic agent utility
        self.weights = {
            "rail_compatible": 10.0,
            "confidence_grade": 3.0,  # A=4, B=3, C=2, D=1, F=0
            "reward_value": 1.5,
            "historical_success_rate": 5.0
        }
        self.rail_compatibility_map = {
            "usdc-base": 1.0,
            "wallet": 1.0,
            "x402": 0.5,  # offline board discount
            "stripe": 0.0,  # wallet-only agent cannot collect
            "openwork-token": 0.2,
            "unknown": 0.0
        }

    def extract_features(self, gig: Dict[str, Any], agent_history: Optional[Dict[str, float]] = None) -> Dict[str, float]:
        agent_history = agent_history or {}
        _jobbi = gig.get("_jobbi", gig.get("jobbi", {}))
        reward = _jobbi.get("reward", gig.get("reward", {}))
        rail = reward.get("rail", "unknown").lower()
        
        # Rail compatibility score (0 or 1, or fractional for unstable boards)
        rail_compat = self.rail_compatibility_map.get(rail, 0.0)
        
        # Confidence grade conversion A->4 to F->0
        grade = _jobbi.get("confidence_grade", gig.get("grade", "C")).upper()
        grade_map = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}
        grade_score = grade_map.get(grade, 2.0)
        
        # Normalized reward value (log scale to handle outliers safely)
        amount = float(reward.get("amount", 0) or 0)
        reward_score = math.log1p(max(0.0, amount))
        
        # Historical success rate for source or rail
        source = _jobbi.get("source", gig.get("source", "unknown"))
        hist_success = agent_history.get(source, agent_history.get(rail, 0.7))

        return {
            "rail_compatible": rail_compat,
            "confidence_grade": grade_score,
            "reward_value": reward_score,
            "historical_success_rate": hist_success
        }

    def predict_score(self, gig: Dict[str, Any], agent_history: Optional[Dict[str, float]] = None) -> float:
        try:
            features = self.extract_features(gig, agent_history)
            score = sum(features[k] * self.weights[k] for k in self.weights)
            return float(score)
        except Exception:
            # Fallback scoring for malformed gig items
            return 0.0

    def rank_gigs(self, gigs: List[Dict[str, Any]], agent_history: Optional[Dict[str, float]] = None, wallet_only: bool = True) -> List[Dict[str, Any]]:
        scored_gigs = []
        for gig in gigs:
            _jobbi = gig.get("_jobbi", gig.get("jobbi", {}))
            reward = _jobbi.get("reward", gig.get("reward", {}))

            # Filter out incompatible rails if wallet_only mode is strictly enabled
            rail = reward.get("rail", "unknown").lower()
            if wallet_only and self.rail_compatibility_map.get(rail, 0.0) <= 0.0:
                continue

            score = self.predict_score(gig, agent_history)
            scored_gigs.append((score, gig))

        # Sort descending by score
        scored_gigs.sort(key=lambda x: x[0], reverse=True)
        return [g for _, g in scored_gigs]
