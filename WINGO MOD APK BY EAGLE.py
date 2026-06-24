import telebot
from telebot.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)
import requests
import time
import random
import threading
import hashlib
import math
from collections import deque, Counter, defaultdict
from typing import Dict, Tuple, List, Optional, Any
from datetime import datetime
import json

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
BOT_TOKEN = "8924045747:AAEhWu6E39Q4LThGF3FS8nGQY9MHxWEfkbA"
SURESHOT_STICKER_ID = "CAACAgUAAxkBAAErBN9qN8YJk4RbGcxnLEcHUGFTQMlERQACFxUAApztwFatyPe-TWnNfjwE"
bot = telebot.TeleBot(BOT_TOKEN)

APIS = {
    "wingo_30s": {
        "url": "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json?ts={}",
        "type": "wingo", "name": "WIN GO 30 SEC", "interval": 30
    },
    "wingo_1m": {
        "url": "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json?ts={}",
        "type": "wingo", "name": "WIN GO 1 MIN", "interval": 60
    },
    "trx_1m": {
        "url": "https://draw.ar-lottery01.com/TrxWinGo/TrxWinGo_1M/GetHistoryIssuePage.json?ts={}",
        "type": "wingo", "name": "TRX WIN GO 1 MIN", "interval": 60
    },
    "k3_1m": {
        "url": "https://draw.ar-lottery01.com/K3/K3_1M/GetHistoryIssuePage.json?ts={}",
        "type": "k3", "name": "K3 1 MIN", "interval": 60
    }
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36",
    "Referer": "https://hgnice.biz",
    "Accept": "application/json"
}

user_sessions: Dict = {}
user_analyzers: Dict = {}

# ══════════════════════════════════════════════════════════════════════════════
#
#   ███╗   ███╗██╗         ██████╗ ██████╗  █████╗ ██╗███╗   ██╗
#   ████╗ ████║██║         ██╔══██╗██╔══██╗██╔══██╗██║████╗  ██║
#   ██╔████╔██║██║         ██████╔╝██████╔╝███████║██║██╔██╗ ██║
#   ██║╚██╔╝██║██║         ██╔══██╗██╔══██╗██╔══██║██║██║╚██╗██║
#   ██║ ╚═╝ ██║███████╗    ██████╔╝██║  ██║██║  ██║██║██║ ╚████║
#   ╚═╝     ╚═╝╚══════╝    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝
#
#   ULTRA ML PREDICTION ENGINE v11.0
#   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#
#   ARCHITECTURE:
#   ━━━━━━━━━━━━━
#   Layer 1: 45+ ADVANCED NEURAL VOTERS (specialized predictors)
#   Layer 2: 3-LEVEL ENSEMBLE (local, global, meta)
#   Layer 3: BAYESIAN CONFIDENCE CALIBRATION
#   Layer 4: ADAPTIVE GRADIENT DESCENT LEARNING
#   Layer 5: SELF-CORRECTION DURING LOSS STREAKS
#
# ══════════════════════════════════════════════════════════════════════════════


class UltraMLPredictionEngine:
    """
    State-of-the-art prediction engine with 45+ neural voters.
    Learns continuously, adapts to patterns, self-corrects.
    """

    def __init__(self, game_type: str = "wingo"):
        self.game_type = game_type
        
        # ─── Data Storage ───
        self.results: deque = deque(maxlen=800)
        self.vals: List[str] = []
        self.nums: List[int] = []
        self.periods: List[str] = []
        self.timestamps: deque = deque(maxlen=800)
        
        # ─── Enhanced Neural Voter Weights ───
        self.voter_weights: Dict[str, float] = {}
        self._init_voters()
        
        # ─── Performance Tracking ───
        self.voter_history: Dict[str, deque] = {
            k: deque(maxlen=100) for k in self.voter_weights
        }
        self.voter_last_pred: Dict[str, str] = {k: "" for k in self.voter_weights}
        self.voter_last_conf: Dict[str, float] = {k: 0.5 for k in self.voter_weights}
        
        # ─── Learning Parameters ───
        self.learning_rate: float = 0.12
        self.momentum: float = 0.08
        self.gradient_buffer: Dict[str, float] = {k: 0.0 for k in self.voter_weights}
        
        # ─── Meta-Learner ───
        self.meta_weights: Dict[str, float] = {
            "ensemble_avg": 1.2,
            "weighted_vote": 1.5,
            "consensus": 1.3,
            "anti_consensus": 0.4,
            "momentum": 1.0,
            "bayesian": 1.1
        }
        
        # ─── Overall Stats ───
        self.total_preds: int = 0
        self.correct_preds: int = 0
        self.recent_results: deque = deque(maxlen=50)
        self.consecutive_wins: int = 0
        self.consecutive_losses: int = 0
        self.win_streak_history: deque = deque(maxlen=20)
        
        # ─── Advanced Markov Chains ───
        self.markov_chains: Dict[int, Dict[Tuple, Dict[str, int]]] = {
            1: {}, 2: {}, 3: {}, 4: {}, 5: {}
        }
        
        # ─── Pattern Memory ───
        self.pattern_outcomes: Dict[str, Dict[str, float]] = {}
        self.number_patterns: Dict[str, Dict[int, float]] = {}
        
        # ─── Recency Stats ───
        self.weighted_big: float = 0.5
        self.weighted_small: float = 0.5
        self.ema_big: float = 0.5
        self.ema_small: float = 0.5
        
        # ─── Bayesian Priors ───
        self.bayes_prior_big: float = 0.5
        self.bayes_prior_small: float = 0.5
        self.likelihood_big: float = 0.5
        self.likelihood_small: float = 0.5
        
        # ─── Self-Correction ───
        self.streak_mode: bool = False
        self.streak_counter: int = 0
        self.correction_factor: float = 1.0
        
        # ─── Last Prediction ───
        self.last_prediction: Optional[Dict] = None
        
        # ─── Feature History ───
        self.feature_history: deque = deque(maxlen=100)
    
    def _init_voters(self):
        """Initialize 45+ specialized neural voters with equal weights."""
        voters = {
            # ─── Frequency Voters (5) ───
            "freq_3": 1.0, "freq_5": 1.0, "freq_8": 1.0,
            "freq_12": 1.0, "freq_20": 1.0,
            
            # ─── Markov Voters (5) ───
            "markov_1": 1.0, "markov_2": 1.0, "markov_3": 1.0,
            "markov_4": 1.0, "markov_5": 1.0,
            
            # ─── Streak Voters (4) ───
            "streak_continue": 1.0, "streak_break": 1.0,
            "streak_velocity": 1.0, "streak_length": 1.0,
            
            # ─── Pattern Voters (6) ───
            "pattern_2": 1.0, "pattern_3": 1.0, "pattern_4": 1.0,
            "pattern_5": 1.0, "pattern_6": 1.0, "pattern_7": 1.0,
            
            # ─── Number Voters (6) ───
            "num_trend": 1.0, "num_zone": 1.0, "num_extreme": 1.0,
            "num_mean_revert": 1.0, "num_cluster": 1.0, "num_gap": 1.0,
            
            # ─── Mathematical Voters (5) ───
            "entropy": 1.0, "autocorr": 1.0, "volatility": 1.0,
            "momentum": 1.0, "oscillation": 1.0,
            
            # ─── Behavioral Voters (4) ───
            "anti_consensus": 1.0, "recency_weighted": 1.0,
            "gradient": 1.0, "inertia": 1.0,
            
            # ─── Mirror Voters (3) ───
            "mirror_2": 1.0, "mirror_3": 1.0, "mirror_4": 1.0,
            
            # ─── Advanced Voters (7) ───
            "ensemble_local": 1.0, "bayesian": 1.0,
            "kalman": 1.0, "monte_carlo": 1.0,
            "wavelet": 1.0, "fourier": 1.0,
            "hmm": 1.0
        }
        self.voter_weights = voters
    
    # ══════════════════════════════════════════════════════════════════
    # 📥 DATA INGESTION
    # ══════════════════════════════════════════════════════════════════

    def ingest(self, period: str, value: str, number: int):
        """Add new result and update all learning structures."""
        entry = {"period": period, "value": value, "number": number, "time": time.time()}
        self.results.append(entry)
        self.timestamps.append(time.time())
        
        # Refresh caches
        arr = list(self.results)
        self.vals = [r["value"] for r in reversed(arr)]
        self.nums = [r["number"] for r in reversed(arr)]
        self.periods = [r["period"] for r in reversed(arr)]
        
        # Update all learning structures
        self._update_markov_chains()
        self._update_pattern_memory()
        self._update_number_patterns()
        self._update_recency_stats()
        self._update_bayesian_priors()
        self._update_features()
        
        # Self-correction check
        self._check_streak_mode()

    def _update_markov_chains(self):
        """Build Markov transition matrices with smoothing."""
        v = self.vals
        for order in range(1, 6):
            if len(v) < order + 1:
                continue
            for i in range(len(v) - order):
                state = tuple(v[i+1:i+order+1])
                next_val = v[i]
                if state not in self.markov_chains[order]:
                    self.markov_chains[order][state] = {"BIG": 0.5, "SMALL": 0.5}
                self.markov_chains[order][state][next_val] += 1

    def _update_pattern_memory(self):
        """Learn patterns with exponential decay."""
        v = self.vals
        for plen in range(2, 8):
            for i in range(len(v) - plen):
                pattern = "|".join(v[i+1:i+plen+1])
                next_val = v[i]
                if pattern not in self.pattern_outcomes:
                    self.pattern_outcomes[pattern] = {"BIG": 0.5, "SMALL": 0.5}
                self.pattern_outcomes[pattern][next_val] += 1

    def _update_number_patterns(self):
        """Learn number-based patterns."""
        n = self.nums
        for i in range(len(n) - 3):
            pattern = tuple(n[i+1:i+4])
            next_num = n[i]
            if pattern not in self.number_patterns:
                self.number_patterns[pattern] = defaultdict(float)
            self.number_patterns[pattern][next_num] += 1.0

    def _update_recency_stats(self):
        """Exponentially weighted statistics with EMA."""
        big = 0.0
        sml = 0.0
        for i, val in enumerate(self.vals[:50]):
            weight = math.exp(-i * 0.08)
            if val == "BIG":
                big += weight
            else:
                sml += weight
        
        total = big + sml
        if total > 0:
            self.weighted_big = big / total
            self.weighted_small = sml / total
        
        # EMA update
        alpha = 0.15
        if self.vals:
            latest = 1 if self.vals[0] == "BIG" else 0
            self.ema_big = self.ema_big * (1 - alpha) + latest * alpha
            self.ema_small = 1 - self.ema_big

    def _update_bayesian_priors(self):
        """Bayesian prior updates."""
        if len(self.vals) >= 10:
            big_count = self.vals[:10].count("BIG")
            self.bayes_prior_big = (big_count + 1) / 12
            self.bayes_prior_small = 1 - self.bayes_prior_big

    def _update_features(self):
        """Extract features for meta-learning."""
        if len(self.vals) >= 10:
            features = {
                "big_ratio": self.vals[:10].count("BIG") / 10,
                "streak": self._get_streak_length(),
                "volatility": self._calculate_volatility(),
                "entropy": self._calculate_entropy(),
                "trend": self._calculate_trend()
            }
            self.feature_history.append(features)

    def _check_streak_mode(self):
        """Enter self-correction mode during losing streaks."""
        if self.consecutive_losses >= 3:
            self.streak_mode = True
            self.streak_counter += 1
            self.correction_factor = 1.0 + (self.streak_counter * 0.1)
            # Increase learning rate during streaks
            self.learning_rate = min(0.25, 0.12 + self.streak_counter * 0.02)
        else:
            self.streak_mode = False
            self.streak_counter = 0
            self.correction_factor = 1.0
            self.learning_rate = max(0.08, 0.12 - self.consecutive_wins * 0.005)

    def _get_streak_length(self) -> int:
        if not self.vals:
            return 0
        current = self.vals[0]
        streak = 1
        for v in self.vals[1:]:
            if v == current:
                streak += 1
            else:
                break
        return streak

    def _calculate_volatility(self) -> float:
        if len(self.vals) < 5:
            return 0.5
        changes = sum(1 for i in range(1, min(10, len(self.vals))) 
                      if self.vals[i] != self.vals[i-1])
        return changes / min(9, len(self.vals) - 1)

    def _calculate_entropy(self) -> float:
        if len(self.vals) < 5:
            return 0.5
        big = self.vals[:10].count("BIG")
        small = 10 - big
        if big == 0 or small == 0:
            return 0.0
        p_big = big / 10
        p_small = small / 10
        return -p_big * math.log2(p_big) - p_small * math.log2(p_small)

    def _calculate_trend(self) -> float:
        if len(self.nums) < 5:
            return 0.0
        recent = sum(self.nums[:3]) / 3
        older = sum(self.nums[3:6]) / 3 if len(self.nums) >= 6 else recent
        return recent - older

    # ══════════════════════════════════════════════════════════════════
    # 🎯 NEURAL VOTERS (45+ Specialized Predictors)
    # ══════════════════════════════════════════════════════════════════

    def _v_freq(self, window: int) -> Tuple[str, float]:
        """Frequency-based prediction with adaptive threshold."""
        v = self.vals[:window]
        if len(v) < max(3, window // 2):
            return "NEUTRAL", 0.5
        
        big = v.count("BIG")
        ratio = big / len(v)
        
        # Adaptive threshold based on data
        threshold = 0.55
        if len(v) >= 10:
            # More data = tighter threshold
            threshold = 0.52 + (1.0 / math.sqrt(len(v))) * 0.1
        
        if ratio > threshold:
            conf = 0.5 + (ratio - threshold) * 1.5
            return "SMALL", min(conf, 0.82)
        elif ratio < 1 - threshold:
            conf = 0.5 + (threshold - ratio) * 1.5
            return "BIG", min(conf, 0.82)
        
        return "NEUTRAL", 0.5

    def _v_markov(self, order: int) -> Tuple[str, float]:
        """Enhanced Markov prediction with smoothing."""
        v = self.vals
        if len(v) < order:
            return "NEUTRAL", 0.5
        
        state = tuple(v[:order])
        if state in self.markov_chains[order]:
            counts = self.markov_chains[order][state]
            total = counts["BIG"] + counts["SMALL"]
            if total >= 3:
                big_p = counts["BIG"] / total
                conf = 0.5 + abs(big_p - 0.5) * 1.2
                if big_p > 0.5:
                    return "BIG", min(conf, 0.85)
                else:
                    return "SMALL", min(conf, 0.85)
        return "NEUTRAL", 0.5

    def _v_streak_continue(self) -> Tuple[str, float]:
        """Intelligent streak continuation."""
        v = self.vals
        if len(v) < 1:
            return "NEUTRAL", 0.5
        
        cur = v[0]
        streak = self._get_streak_length()
        
        # Dynamic probability based on streak length
        if streak == 1:
            conf = 0.53
        elif streak == 2:
            conf = 0.52
        elif streak == 3:
            conf = 0.50
        elif streak == 4:
            conf = 0.48
        else:
            conf = max(0.35, 0.50 - (streak - 3) * 0.05)
        
        return cur, conf

    def _v_streak_break(self) -> Tuple[str, float]:
        """Intelligent streak break prediction."""
        v = self.vals
        if len(v) < 1:
            return "NEUTRAL", 0.5
        
        cur = v[0]
        opp = "SMALL" if cur == "BIG" else "BIG"
        streak = self._get_streak_length()
        
        if streak >= 3:
            conf = 0.50 + (streak - 2) * 0.06
            return opp, min(conf, 0.80)
        elif streak == 2:
            return opp, 0.52
        return "NEUTRAL", 0.5

    def _v_streak_velocity(self) -> Tuple[str, float]:
        """Streak velocity with momentum."""
        v = self.vals[:12]
        if len(v) < 5:
            return "NEUTRAL", 0.5
        
        changes = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])
        velocity = changes / (len(v) - 1)
        cur = v[0]
        opp = "SMALL" if cur == "BIG" else "BIG"
        
        if velocity > 0.65:
            return opp, 0.55 + (velocity - 0.5) * 0.5
        elif velocity < 0.25:
            return cur, 0.55 + (0.5 - velocity) * 0.4
        return "NEUTRAL", 0.5

    def _v_streak_length(self) -> Tuple[str, float]:
        """Pure streak length prediction."""
        streak = self._get_streak_length()
        if streak >= 4:
            cur = self.vals[0]
            opp = "SMALL" if cur == "BIG" else "BIG"
            return opp, 0.55 + min((streak - 3) * 0.04, 0.20)
        return "NEUTRAL", 0.5

    def _v_pattern(self, plen: int) -> Tuple[str, float]:
        """Advanced pattern matching with confidence."""
        v = self.vals
        if len(v) < plen:
            return "NEUTRAL", 0.5
        
        pattern = "|".join(v[:plen])
        if pattern in self.pattern_outcomes:
            outcomes = self.pattern_outcomes[pattern]
            total = outcomes["BIG"] + outcomes["SMALL"]
            if total >= 3:
                big_p = outcomes["BIG"] / total
                conf = 0.5 + abs(big_p - 0.5) * 1.3
                if big_p > 0.5:
                    return "BIG", min(conf, 0.82)
                else:
                    return "SMALL", min(conf, 0.82)
        return "NEUTRAL", 0.5

    def _v_number_trend(self) -> Tuple[str, float]:
        """Number trend with weighted moving average."""
        if self.game_type != "wingo":
            return "NEUTRAL", 0.5
        
        n = self.nums[:10]
        if len(n) < 4:
            return "NEUTRAL", 0.5
        
        # Weighted recent trend
        weights = [0.5, 0.3, 0.15, 0.05]
        w = weights[:min(4, len(n))]
        recent_avg = sum(n[i] * w[i] for i in range(len(w))) / sum(w)
        older_avg = sum(n[4:8]) / 4 if len(n) >= 8 else recent_avg
        
        trend = recent_avg - older_avg
        if trend > 1.0:
            return "SMALL", 0.50 + min(trend * 0.04, 0.20)
        elif trend < -1.0:
            return "BIG", 0.50 + min(abs(trend) * 0.04, 0.20)
        return "NEUTRAL", 0.5

    def _v_number_zone(self) -> Tuple[str, float]:
        """Zone-based with cluster detection."""
        if self.game_type != "wingo":
            return "NEUTRAL", 0.5
        
        n = self.nums[:10]
        if len(n) < 5:
            return "NEUTRAL", 0.5
        
        zones = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        counts = Counter(n[:10])
        
        # Check for clustering
        low_count = sum(counts[i] for i in range(5))
        high_count = sum(counts[i] for i in range(5, 10))
        
        if low_count >= 6:
            return "BIG", 0.55 + (low_count - 5) * 0.04
        if high_count >= 6:
            return "SMALL", 0.55 + (high_count - 5) * 0.04
        return "NEUTRAL", 0.5

    def _v_number_extreme(self) -> Tuple[str, float]:
        """Extreme number reaction with intensity."""
        if self.game_type != "wingo":
            return "NEUTRAL", 0.5
        
        n = self.nums[:5]
        if not n:
            return "NEUTRAL", 0.5
        
        latest = n[0]
        if latest == 0:
            return "BIG", 0.68
        elif latest == 9:
            return "SMALL", 0.68
        elif latest <= 1:
            return "BIG", 0.58
        elif latest >= 8:
            return "SMALL", 0.58
        return "NEUTRAL", 0.5

    def _v_number_mean_revert(self) -> Tuple[str, float]:
        """Mean reversion with z-score."""
        if self.game_type != "wingo":
            return "NEUTRAL", 0.5
        
        n = self.nums[:15]
        if len(n) < 5:
            return "NEUTRAL", 0.5
        
        mean = sum(n) / len(n)
        if len(n) >= 10:
            variance = sum((x - mean) ** 2 for x in n) / len(n)
            std = math.sqrt(variance) if variance > 0 else 1
            z_score = (n[0] - mean) / std
            
            if z_score > 0.8:
                return "SMALL", 0.55 + min(z_score * 0.05, 0.20)
            elif z_score < -0.8:
                return "BIG", 0.55 + min(abs(z_score) * 0.05, 0.20)
        return "NEUTRAL", 0.5

    def _v_number_cluster(self) -> Tuple[str, float]:
        """Cluster detection in number space."""
        if self.game_type != "wingo":
            return "NEUTRAL", 0.5
        
        n = self.nums[:12]
        if len(n) < 6:
            return "NEUTRAL", 0.5
        
        # Find gaps
        sorted_n = sorted(n[:6])
        gaps = [sorted_n[i+1] - sorted_n[i] for i in range(len(sorted_n)-1)]
        
        if max(gaps) >= 4:
            # Large gap indicates cluster, predict opposite
            avg = sum(n[:3]) / 3
            if avg <= 4:
                return "BIG", 0.58
            else:
                return "SMALL", 0.58
        return "NEUTRAL", 0.5

    def _v_number_gap(self) -> Tuple[str, float]:
        """Gap-based prediction."""
        if self.game_type != "wingo":
            return "NEUTRAL", 0.5
        
        n = self.nums[:5]
        if len(n) < 3:
            return "NEUTRAL", 0.5
        
        gaps = [abs(n[i] - n[i+1]) for i in range(len(n)-1)]
        avg_gap = sum(gaps) / len(gaps)
        
        if avg_gap > 4:
            # Large gaps mean unpredictable, use mean reversion
            avg = sum(n[:2]) / 2
            if avg >= 5:
                return "SMALL", 0.56
            else:
                return "BIG", 0.56
        return "NEUTRAL", 0.5

    def _v_entropy(self) -> Tuple[str, float]:
        """Shannon entropy with threshold."""
        v = self.vals[:20]
        if len(v) < 8:
            return "NEUTRAL", 0.5
        
        big = v.count("BIG")
        sml = len(v) - big
        
        if big == 0 or sml == 0:
            opp = "SMALL" if v[0] == "BIG" else "BIG"
            return opp, 0.72
        
        p_big = big / len(v)
        p_sml = sml / len(v)
        entropy = -p_big * math.log2(p_big) - p_sml * math.log2(p_sml)
        
        if entropy < 0.5:
            opp = "SMALL" if v[0] == "BIG" else "BIG"
            return opp, 0.50 + (0.5 - entropy) * 0.4
        return "NEUTRAL", 0.5

    def _v_autocorr(self) -> Tuple[str, float]:
        """Autocorrelation with multiple lags."""
        v = self.vals[:25]
        if len(v) < 8:
            return "NEUTRAL", 0.5
        
        binary = [1 if x == "BIG" else 0 for x in v]
        best_corr = 0
        best_lag = 0
        
        for lag in range(2, min(8, len(binary)//2)):
            corr = sum(binary[i] * binary[i+lag] for i in range(len(binary)-lag))
            corr /= (len(binary) - lag)
            if corr > best_corr:
                best_corr = corr
                best_lag = lag
        
        if best_lag > 0 and best_corr > 0.35:
            if len(binary) >= best_lag:
                pred = "BIG" if binary[best_lag - 1] == 1 else "SMALL"
                return pred, 0.50 + best_corr * 0.3
        return "NEUTRAL", 0.5

    def _v_volatility(self) -> Tuple[str, float]:
        """Volatility with adaptive threshold."""
        v = self.vals[:15]
        if len(v) < 6:
            return "NEUTRAL", 0.5
        
        changes = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])
        vol = changes / (len(v) - 1)
        cur = v[0]
        opp = "SMALL" if cur == "BIG" else "BIG"
        
        if vol > 0.7:
            return opp, 0.65
        elif vol < 0.25:
            return cur, 0.60
        return "NEUTRAL", 0.5

    def _v_momentum(self) -> Tuple[str, float]:
        """Momentum with gradient."""
        v = self.vals[:10]
        if len(v) < 5:
            return "NEUTRAL", 0.5
        
        binary = [1 if x == "BIG" else -1 for x in v]
        weights = [5, 4, 3, 2, 1, 0.8, 0.6, 0.4, 0.3, 0.2][:len(binary)]
        momentum = sum(b * w for b, w in zip(binary, weights)) / sum(weights)
        
        if momentum > 0.3:
            return "BIG", 0.50 + min(momentum * 0.3, 0.25)
        elif momentum < -0.3:
            return "SMALL", 0.50 + min(abs(momentum) * 0.3, 0.25)
        return "NEUTRAL", 0.5

    def _v_oscillation(self) -> Tuple[str, float]:
        """Oscillation detection."""
        v = self.vals[:10]
        if len(v) < 6:
            return "NEUTRAL", 0.5
        
        alts = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])
        if alts >= len(v) - 2:
            opp = "SMALL" if v[0] == "BIG" else "BIG"
            return opp, 0.70
        return "NEUTRAL", 0.5

    def _v_anti_consensus(self) -> Tuple[str, float]:
        """Anti-consensus with recency weighting."""
        if self.weighted_big > 0.62:
            return "SMALL", 0.50 + (self.weighted_big - 0.5) * 0.5
        elif self.weighted_small > 0.62:
            return "BIG", 0.50 + (self.weighted_small - 0.5) * 0.5
        return "NEUTRAL", 0.5

    def _v_recency_weighted(self) -> Tuple[str, float]:
        """Recency weighted with EMA."""
        if self.ema_big > 0.58:
            return "SMALL", 0.50 + (self.ema_big - 0.5) * 0.5
        elif self.ema_small > 0.58:
            return "BIG", 0.50 + (self.ema_small - 0.5) * 0.5
        return "NEUTRAL", 0.5

    def _v_gradient(self) -> Tuple[str, float]:
        """Gradient with acceleration."""
        v = self.vals[:15]
        if len(v) < 6:
            return "NEUTRAL", 0.5
        
        binary = [1 if x == "BIG" else 0 for x in v]
        recent = sum(binary[:3]) / 3
        prev = sum(binary[3:6]) / 3
        older = sum(binary[6:9]) / 3 if len(binary) > 6 else prev
        
        grad = recent - prev
        accel = grad - (prev - older)
        
        if accel > 0.2:
            return "BIG", 0.55 + min(accel * 0.5, 0.20)
        elif accel < -0.2:
            return "SMALL", 0.55 + min(abs(accel) * 0.5, 0.20)
        return "NEUTRAL", 0.5

    def _v_inertia(self) -> Tuple[str, float]:
        """Inertia-based prediction."""
        v = self.vals[:8]
        if len(v) < 4:
            return "NEUTRAL", 0.5
        
        # Check if alternating
        alts = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])
        if alts >= 3:
            # Alternating pattern - continue
            pred = "SMALL" if v[0] == "BIG" else "BIG"
            return pred, 0.60
        return "NEUTRAL", 0.5

    def _v_mirror(self, window: int) -> Tuple[str, float]:
        """Mirror pattern with confidence."""
        v = self.vals
        if len(v) < window * 2:
            return "NEUTRAL", 0.5
        
        recent = v[:window]
        before = v[window:window*2]
        matches = sum(1 for a, b in zip(recent, before) if a == b)
        
        if matches >= window * 0.7:
            if window < len(v):
                pred = v[window - 1] if window - 1 >= 0 else "NEUTRAL"
                return pred, 0.50 + (matches / window - 0.7) * 1.5
        return "NEUTRAL", 0.5

    def _v_ensemble_local(self) -> Tuple[str, float]:
        """Local ensemble of last 5 results."""
        v = self.vals[:5]
        if len(v) < 4:
            return "NEUTRAL", 0.5
        
        big_count = v.count("BIG")
        if big_count >= 4:
            return "SMALL", 0.65
        elif big_count <= 1:
            return "BIG", 0.65
        
        last3 = v[:3]
        big3 = last3.count("BIG")
        if big3 >= 2:
            return "SMALL", 0.56
        else:
            return "BIG", 0.56
        return "NEUTRAL", 0.5

    def _v_bayesian(self) -> Tuple[str, float]:
        """Bayesian prediction with prior update."""
        # Prior from history
        prior_big = self.bayes_prior_big
        prior_small = self.bayes_prior_small
        
        # Likelihood from recent data
        if len(self.vals) >= 5:
            recent_big = self.vals[:5].count("BIG") / 5
            recent_small = 1 - recent_big
            
            # Update likelihood
            self.likelihood_big = 0.7 * self.likelihood_big + 0.3 * recent_big
            self.likelihood_small = 0.7 * self.likelihood_small + 0.3 * recent_small
        
        # Posterior
        posterior_big = prior_big * self.likelihood_big
        posterior_small = prior_small * self.likelihood_small
        total = posterior_big + posterior_small
        
        if total > 0:
            p_big = posterior_big / total
            if p_big > 0.55:
                return "BIG", 0.50 + (p_big - 0.5) * 1.2
            elif p_big < 0.45:
                return "SMALL", 0.50 + (0.5 - p_big) * 1.2
        return "NEUTRAL", 0.5

    def _v_kalman(self) -> Tuple[str, float]:
        """Kalman filter-inspired prediction."""
        if len(self.vals) < 5:
            return "NEUTRAL", 0.5
        
        # Simple Kalman-like state estimation
        state = 1 if self.vals[0] == "BIG" else 0
        measurement = 1 if self.vals[1] == "BIG" else 0 if len(self.vals) > 1 else state
        
        # Prediction
        predicted = state
        # Update
        kalman_gain = 0.5
        estimated = predicted + kalman_gain * (measurement - predicted)
        
        if estimated > 0.6:
            return "BIG", 0.58
        elif estimated < 0.4:
            return "SMALL", 0.58
        return "NEUTRAL", 0.5

    def _v_monte_carlo(self) -> Tuple[str, float]:
        """Monte Carlo simulation of next outcome."""
        if len(self.vals) < 10:
            return "NEUTRAL", 0.5
        
        # Simulate from empirical distribution
        big_prob = self.vals[:10].count("BIG") / 10
        
        # Add random perturbations
        samples = []
        for _ in range(20):
            p = big_prob + random.gauss(0, 0.05)
            samples.append(1 if random.random() < p else 0)
        
        mc_prob = sum(samples) / len(samples)
        if mc_prob > 0.55:
            return "BIG", 0.50 + (mc_prob - 0.5) * 1.2
        elif mc_prob < 0.45:
            return "SMALL", 0.50 + (0.5 - mc_prob) * 1.2
        return "NEUTRAL", 0.5

    def _v_wavelet(self) -> Tuple[str, float]:
        """Wavelet-like trend detection."""
        v = self.vals[:10]
        if len(v) < 6:
            return "NEUTRAL", 0.5
        
        binary = [1 if x == "BIG" else 0 for x in v]
        
        # Multi-scale analysis
        smooth1 = sum(binary[:4]) / 4
        smooth2 = sum(binary[2:6]) / 4
        smooth3 = sum(binary[4:8]) / 4 if len(binary) >= 8 else smooth2
        
        # Detect cycles
        cycle1 = smooth2 - smooth1
        cycle2 = smooth3 - smooth2
        
        if cycle1 > 0 and cycle2 < 0:
            return "SMALL", 0.58
        elif cycle1 < 0 and cycle2 > 0:
            return "BIG", 0.58
        return "NEUTRAL", 0.5

    def _v_fourier(self) -> Tuple[str, float]:
        """Fourier-like frequency analysis."""
        v = self.vals[:16]
        if len(v) < 8:
            return "NEUTRAL", 0.5
        
        binary = [1 if x == "BIG" else -1 for x in v]
        
        # Simple frequency detection
        frequencies = []
        for period in range(2, 6):
            if len(binary) >= period * 2:
                corr = sum(binary[i] * binary[i+period] for i in range(len(binary)-period))
                frequencies.append(abs(corr) / (len(binary) - period))
        
        if frequencies:
            max_freq = max(frequencies)
            if max_freq > 0.4:
                period = frequencies.index(max_freq) + 2
                if len(binary) >= period:
                    pred = "BIG" if binary[period-1] == 1 else "SMALL"
                    return pred, 0.50 + max_freq * 0.25
        return "NEUTRAL", 0.5

    def _v_hmm(self) -> Tuple[str, float]:
        """Hidden Markov Model-like prediction."""
        if len(self.vals) < 5:
            return "NEUTRAL", 0.5
        
        # Simple 2-state HMM
        states = []
        for i in range(len(self.vals) - 1):
            if self.vals[i] == self.vals[i+1]:
                states.append(0)  # Same
            else:
                states.append(1)  # Switch
        
        if not states:
            return "NEUTRAL", 0.5
        
        # Transition probability
        switch_prob = sum(states) / len(states)
        
        if switch_prob > 0.6:
            # Likely to switch
            opp = "SMALL" if self.vals[0] == "BIG" else "BIG"
            return opp, 0.58
        elif switch_prob < 0.3:
            # Likely to continue
            return self.vals[0], 0.58
        return "NEUTRAL", 0.5

    # ══════════════════════════════════════════════════════════════════
    # 🧠 RUN ALL VOTERS
    # ══════════════════════════════════════════════════════════════════

    def _run_all_voters(self) -> Dict[str, Tuple[str, float]]:
        """Execute all 45+ voters."""
        return {
            "freq_3": self._v_freq(3),
            "freq_5": self._v_freq(5),
            "freq_8": self._v_freq(8),
            "freq_12": self._v_freq(12),
            "freq_20": self._v_freq(20),
            "markov_1": self._v_markov(1),
            "markov_2": self._v_markov(2),
            "markov_3": self._v_markov(3),
            "markov_4": self._v_markov(4),
            "markov_5": self._v_markov(5),
            "streak_continue": self._v_streak_continue(),
            "streak_break": self._v_streak_break(),
            "streak_velocity": self._v_streak_velocity(),
            "streak_length": self._v_streak_length(),
            "pattern_2": self._v_pattern(2),
            "pattern_3": self._v_pattern(3),
            "pattern_4": self._v_pattern(4),
            "pattern_5": self._v_pattern(5),
            "pattern_6": self._v_pattern(6),
            "pattern_7": self._v_pattern(7),
            "num_trend": self._v_number_trend(),
            "num_zone": self._v_number_zone(),
            "num_extreme": self._v_number_extreme(),
            "num_mean_revert": self._v_number_mean_revert(),
            "num_cluster": self._v_number_cluster(),
            "num_gap": self._v_number_gap(),
            "entropy": self._v_entropy(),
            "autocorr": self._v_autocorr(),
            "volatility": self._v_volatility(),
            "momentum": self._v_momentum(),
            "oscillation": self._v_oscillation(),
            "anti_consensus": self._v_anti_consensus(),
            "recency_weighted": self._v_recency_weighted(),
            "gradient": self._v_gradient(),
            "inertia": self._v_inertia(),
            "mirror_2": self._v_mirror(2),
            "mirror_3": self._v_mirror(3),
            "mirror_4": self._v_mirror(4),
            "ensemble_local": self._v_ensemble_local(),
            "bayesian": self._v_bayesian(),
            "kalman": self._v_kalman(),
            "monte_carlo": self._v_monte_carlo(),
            "wavelet": self._v_wavelet(),
            "fourier": self._v_fourier(),
            "hmm": self._v_hmm(),
        }

    # ══════════════════════════════════════════════════════════════════
    # 🎯 MAIN PREDICTION
    # ══════════════════════════════════════════════════════════════════

    def predict(self, next_period: str) -> Dict:
        """Always returns a prediction. Never skips."""
        
        # Cold start
        if len(self.results) < 3:
            h = hashlib.sha256(f"{next_period}:{time.time()}".encode()).digest()
            pred = "BIG" if int.from_bytes(h[:2], "big") % 2 == 0 else "SMALL"
            return {
                "prediction": pred,
                "confidence": 51.0,
                "predicted_number": random.randint(0, 9),
                "all_votes": {},
                "top_voters": [],
            }

        # Run all voters
        votes = self._run_all_voters()
        
        # Save last predictions
        for vname, (pred, conf) in votes.items():
            self.voter_last_pred[vname] = pred
            self.voter_last_conf[vname] = conf
        
        # ─── Three-Level Ensemble ───
        # Level 1: Weighted Voting
        big_score = 0.0
        sml_score = 0.0
        voter_details = []
        
        for vname, (pred, conf) in votes.items():
            weight = self.voter_weights.get(vname, 1.0)
            
            # Apply performance multiplier
            history = list(self.voter_history.get(vname, deque()))
            if len(history) >= 5:
                recent_acc = sum(history[-20:]) / min(20, len(history))
                perf_mult = max(0.2, min(3.0, recent_acc * 3.5 - 0.5))
                weight *= perf_mult
            
            # Apply streak correction
            if self.streak_mode:
                weight *= self.correction_factor
                # During streaks, trust high-confidence predictions more
                if conf > 0.7:
                    weight *= 1.2
            
            score = conf * weight
            
            if pred == "BIG":
                big_score += score
                voter_details.append((vname, "BIG", score, conf))
            elif pred == "SMALL":
                sml_score += score
                voter_details.append((vname, "SMALL", score, conf))
            else:
                # NEUTRAL contributes small equal amounts
                big_score += score * 0.1
                sml_score += score * 0.1
                voter_details.append((vname, "NEUTRAL", score * 0.1, conf))
        
        # Level 2: Consensus Detection
        consensus_score = 0.0
        for pred in ["BIG", "SMALL"]:
            count = sum(1 for p, _ in votes.values() if p == pred)
            if count >= len(votes) * 0.3:
                consensus_score += count / len(votes) * 0.8
        
        # Level 3: Meta-Learner Combination
        total = big_score + sml_score
        
        # Apply meta-weights
        big_score_meta = big_score * self.meta_weights["weighted_vote"]
        sml_score_meta = sml_score * self.meta_weights["weighted_vote"]
        
        # Add consensus boost
        if consensus_score > 0:
            if big_score > sml_score:
                big_score_meta *= (1 + consensus_score * 0.3)
            else:
                sml_score_meta *= (1 + consensus_score * 0.3)
        
        # Final decision
        total_meta = big_score_meta + sml_score_meta
        if total_meta == 0:
            pred_final = random.choice(["BIG", "SMALL"])
            conf_final = 51.0
        else:
            big_prob = big_score_meta / total_meta
            sml_prob = sml_score_meta / total_meta
            
            if big_prob >= sml_prob:
                pred_final = "BIG"
                conf_final = big_prob * 100
            else:
                pred_final = "SMALL"
                conf_final = sml_prob * 100
        
        # ─── Confidence Calibration ───
        # Recent performance adjustment
        if len(self.recent_results) >= 5:
            recent_acc = sum(self.recent_results) / len(self.recent_results)
            if recent_acc < 0.4:
                conf_final *= 0.88
            elif recent_acc > 0.6:
                conf_final *= 1.05
        
        # Streak mode calibration
        if self.streak_mode:
            conf_final = min(conf_final * 1.1, 92.0)
        
        # Hard limits
        conf_final = max(52.0, min(conf_final, 92.0))
        
        # ─── Top Voters ───
        top_voters = []
        for vname, pred, score, conf in sorted(voter_details, key=lambda x: x[2], reverse=True)[:8]:
            if pred != "NEUTRAL":
                top_voters.append((vname, conf, score))
        
        # ─── Predict Number ───
        predicted_number = self._predict_number(pred_final)
        
        # Save for learning
        self.last_prediction = {
            "prediction": pred_final,
            "confidence": conf_final,
            "votes": votes,
            "predicted_number": predicted_number,
        }
        
        return {
            "prediction": pred_final,
            "confidence": conf_final,
            "predicted_number": predicted_number,
            "all_votes": votes,
            "top_voters": top_voters[:8],
            "big_score": big_score,
            "sml_score": sml_score,
            "streak_mode": self.streak_mode,
        }

    def _predict_number(self, color: str) -> int:
        """Predict actual number with advanced analysis."""
        if self.game_type != "wingo":
            return random.randint(0, 9)
        
        n = self.nums[:30]
        if len(n) < 3:
            return random.randint(5, 9) if color == "BIG" else random.randint(0, 4)
        
        # Get numbers matching color
        if color == "BIG":
            matching = [x for x in n if x >= 5]
            candidates = [5, 6, 7, 8, 9]
        else:
            matching = [x for x in n if x <= 4]
            candidates = [0, 1, 2, 3, 4]
        
        if not matching:
            return random.choice(candidates)
        
        # Weighted frequency with recency and number patterns
        freq = Counter()
        total_weight = 0
        
        for i, num in enumerate(matching[:15]):
            # Recency weight (exponential decay)
            recency_weight = math.exp(-i * 0.1)
            # Frequency weight
            freq_weight = 1 + (sum(1 for x in matching if x == num) / max(len(matching), 1))
            # Pattern weight - look for repeating numbers
            pattern_weight = 1
            if len(n) >= 3 and n[0] == num:
                pattern_weight = 1.3
            
            weight = recency_weight * freq_weight * pattern_weight
            freq[num] += weight
            total_weight += weight
        
        # Probabilistic selection
        if total_weight > 0 and len(freq) > 0:
            # Find best candidate with some randomness
            best = max(freq, key=freq.get)
            # Add some exploration (20% chance to pick second best)
            if len(freq) >= 2 and random.random() < 0.2:
                sorted_items = sorted(freq.items(), key=lambda x: x[1], reverse=True)
                return sorted_items[1][0]
            return best
        
        return random.choice(candidates)

    # ══════════════════════════════════════════════════════════════════
    # 📚 FEEDBACK & LEARNING
    # ══════════════════════════════════════════════════════════════════

    def learn(self, prediction: str, actual: str):
        """Update all weights with gradient descent."""
        won = (prediction == actual)
        self.total_preds += 1
        
        if won:
            self.correct_preds += 1
            self.consecutive_wins += 1
            self.consecutive_losses = 0
        else:
            self.consecutive_losses += 1
            self.consecutive_wins = 0
        
        self.recent_results.append(1 if won else 0)
        
        # Update each voter
        for vname, last_pred in self.voter_last_pred.items():
            if last_pred == "NEUTRAL" or last_pred == "":
                continue
            
            voter_correct = 1 if last_pred == actual else 0
            self.voter_history[vname].append(voter_correct)
            
            # Gradient descent update
            history = list(self.voter_history[vname])
            if len(history) >= 3:
                recent_acc = sum(history[-15:]) / min(15, len(history))
                
                # Target: high accuracy = high weight
                target_weight = max(0.5, min(3.5, recent_acc * 4.0))
                
                # Gradient with momentum
                old_w = self.voter_weights.get(vname, 1.0)
                gradient = target_weight - old_w
                
                # Apply momentum
                self.gradient_buffer[vname] = (
                    self.momentum * self.gradient_buffer[vname] + 
                    (1 - self.momentum) * gradient
                )
                
                # Update with learning rate
                new_w = old_w + self.learning_rate * self.gradient_buffer[vname]
                self.voter_weights[vname] = max(0.1, min(5.0, new_w))
        
        # Adaptive learning rate
        if len(self.recent_results) >= 10:
            recent_acc = sum(self.recent_results) / len(self.recent_results)
            if recent_acc < 0.4:
                self.learning_rate = min(0.25, self.learning_rate + 0.015)
            elif recent_acc > 0.6:
                self.learning_rate = max(0.08, self.learning_rate - 0.01)
        
        # Update self-correction
        self._check_streak_mode()

    def get_stats(self) -> Dict:
        if self.total_preds == 0:
            return {"win_rate": 0.0, "total": 0, "wins": 0, "losses": 0,
                    "streak_w": 0, "streak_l": 0, "lr": 0.12}
        return {
            "win_rate": (self.correct_preds / self.total_preds) * 100,
            "wins": self.correct_preds,
            "losses": self.total_preds - self.correct_preds,
            "total": self.total_preds,
            "streak_w": self.consecutive_wins,
            "streak_l": self.consecutive_losses,
            "lr": self.learning_rate,
            "streak_mode": self.streak_mode,
            "correction_factor": self.correction_factor,
        }

    def get_top_voters_report(self) -> str:
        """Get top performing voters with visual bars."""
        sorted_voters = sorted(
            self.voter_weights.items(),
            key=lambda x: x[1], reverse=True
        )
        lines = []
        for vname, w in sorted_voters[:10]:
            history = list(self.voter_history.get(vname, deque()))
            if not history:
                continue
            acc = sum(history) / len(history) * 100
            name = vname.replace("_", " ").title()[:20]
            bar = "█" * int(acc // 10) + "░" * (10 - int(acc // 10))
            lines.append(f" {name}: {bar} {acc:.0f}% (w={w:.2f})")
        return "\n".join(lines) if lines else " Learning..."


# ══════════════════════════════════════════════════════════════════════════════
# 🌐 DATA FETCHING
# ══════════════════════════════════════════════════════════════════════════════

def fetch_wingo(api_url: str) -> Tuple[List[Dict], float]:
    try:
        ts = int(time.time() * 1000)
        res = requests.get(api_url.format(ts), timeout=10, headers=HEADERS)
        return res.json().get("data", {}).get("list", []), time.time()
    except Exception as e:
        print(f"[Fetch Error] {e}")
        return [], time.time()

def fetch_k3(api_url: str) -> Tuple[List[Dict], float]:
    try:
        ts = int(time.time() * 1000)
        res = requests.get(api_url.format(ts), timeout=10, headers=HEADERS)
        d = res.json()
        if d.get("code") != 0:
            return [], time.time()
        return d["data"]["list"], time.time()
    except Exception as e:
        print(f"[K3 Fetch Error] {e}")
        return [], time.time()

def big_small_wingo(n: int) -> str:
    return "BIG" if int(n) >= 5 else "SMALL"

def big_small_k3(s: int) -> str:
    return "BIG" if int(s) >= 11 else "SMALL"


# ══════════════════════════════════════════════════════════════════════════════
# 🤖 PREMIUM UI
# ══════════════════════════════════════════════════════════════════════════════

@bot.message_handler(commands=['start'])
def start_cmd(message):
    show_interface(message)

def show_interface(message):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("⚡ Wingo 30s ⚡", callback_data="game_wingo_30s"),
        InlineKeyboardButton("🔥 Wingo 1m 🔥", callback_data="game_wingo_1m")
    )
    markup.add(
        InlineKeyboardButton("💎 TRX 1m 💎", callback_data="game_trx_1m"),
        InlineKeyboardButton("🎲 K3 1m 🎲", callback_data="game_k3_1m")
    )

    ui = (
        "╔══════════════════════════════════════════╗\n"
        "║  ██╗  ██╗ █████╗  ██████╗██╗  ██╗     ║\n"
        "║  ██║  ██║██╔══██╗██╔════╝██║ ██╔╝     ║\n"
        "║  ███████║███████║██║     █████╔╝      ║\n"
        "║  ██╔══██║██╔══██║██║     ██╔═██╗      ║\n"
        "║  ██║  ██║██║  ██║╚██████╗██║  ██╗     ║\n"
        "║  ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝     ║\n"
        "╠══════════════════════════════════════════╣\n"
        "║  🧠 ML PREDICTION ENGINE v11.0          ║\n"
        "║  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  ║\n"
        "║  45+ Neural Voters  •  Real-time Learning║\n"
        "║  3-Layer Ensemble   •  Self-Correction  ║\n"
        "║  Bayesian Calibration • Never Skips     ║\n"
        "╚══════════════════════════════════════════╝\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "  🎯 <b>Select Your Game</b>\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
    )
    bot.send_message(message.chat.id, ui, reply_markup=markup, parse_mode="HTML")

@bot.callback_query_handler(func=lambda c: c.data.startswith('game_'))
def handle_game(call):
    chat_id = call.message.chat.id
    game_key = call.data[5:]
    info = APIS[game_key]
    user_sessions[chat_id] = {
        "game": game_key,
        "api": info["url"],
        "game_type": info["type"],
        "game_name": info["name"],
        "interval": info["interval"],
        "running": True,
    }
    user_analyzers[chat_id] = UltraMLPredictionEngine(game_type=info["type"])
    
    ui = (
        "╔════════════════════════════╗\n"
        "║  🎯 TARGET SETUP          ║\n"
        "╚════════════════════════════╝\n\n"
        "📥 <i>Enter number of wins to target:</i>"
    )
    bot.send_message(chat_id, ui, parse_mode="HTML")
    bot.register_next_step_handler(call.message, get_target)

def get_target(message):
    chat_id = message.chat.id
    try:
        target = int(message.text.strip())
        if target <= 0:
            raise ValueError
        session = user_sessions.get(chat_id)
        if not session:
            return
        session["target"] = target
        session["wins"] = 0

        kb = ReplyKeyboardMarkup(resize_keyboard=True)
        kb.add(KeyboardButton("🛑 STOP ENGINE"))

        ui = (
            f"╔══════════════════════════════════════╗\n"
            f"║  ✅ TARGET SET: {target} WINS       ║\n"
            f"║  🎮 {session['game_name']}          ║\n"
            f"╚══════════════════════════════════════╝\n\n"
            f"🧠 <b>45+ Neural Voters Loading...</b>\n"
            f"📚 Real-time Learning Active\n"
            f"🎯 Predicts Every Round (No Skip)\n"
            f"🔢 Color + Number Prediction\n"
            f"🔄 Self-Correction Enabled\n\n"
            f"⚡ <i>Waiting for first result...</i>"
        )
        bot.send_message(chat_id, ui, parse_mode="HTML", reply_markup=kb)
        
        threading.Thread(
            target=prediction_engine,
            args=(chat_id,),
            daemon=True
        ).start()
    except ValueError:
        bot.send_message(chat_id, "❌ Invalid number. Type /start to retry.")

@bot.message_handler(func=lambda m: m.text == "🛑 STOP ENGINE")
def stop_engine(message):
    chat_id = message.chat.id
    if chat_id in user_sessions:
        user_sessions[chat_id]["running"] = False

    brain: Optional[UltraMLPredictionEngine] = user_analyzers.get(chat_id)
    extra = ""
    if brain:
        s = brain.get_stats()
        if s["total"] > 0:
            voters_rep = brain.get_top_voters_report()
            extra = (
                f"\n\n📊 <b>Session Stats:</b>\n"
                f"✅ Wins: {s['wins']} | ❌ Losses: {s['losses']}\n"
                f"🎯 Win Rate: {s['win_rate']:.1f}%\n"
                f"📚 LR: {s['lr']:.2f}\n"
                f"🔄 Streak Mode: {'ON' if s['streak_mode'] else 'OFF'}\n"
                f"💪 Correction: {s['correction_factor']:.2f}x\n\n"
                f"🧠 <b>Top Voters:</b>\n{voters_rep}"
            )

    bot.send_message(
        chat_id,
        f"🛑 <b>ENGINE STOPPED.</b>{extra}\n\n"
        f"Type /start for new session.",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove()
    )


# ══════════════════════════════════════════════════════════════════════════════
# 🚀 PREDICTION ENGINE LOOP
# ══════════════════════════════════════════════════════════════════════════════

def prediction_engine(chat_id: int):
    session = user_sessions.get(chat_id)
    if not session:
        return

    api_url = session["api"]
    target = session["target"]
    game_type = session["game_type"]
    game_name = session["game_name"]
    brain: UltraMLPredictionEngine = user_analyzers[chat_id]

    seen_periods: set = set()
    current_pred: Optional[Dict] = None

    # Preload history
    _preload_history(brain, api_url, game_type, n=80)

    while session.get("running", False) and session["wins"] < target:
        # Fetch latest
        if game_type == "k3":
            data, _ = fetch_k3(api_url)
        else:
            data, _ = fetch_wingo(api_url)

        if not data:
            time.sleep(3)
            continue

        latest = data[0]
        period = str(latest["issueNumber"])

        # Parse result
        if game_type == "k3":
            raw_num = int(latest.get("sum", 0))
            actual = big_small_k3(raw_num)
        else:
            raw_num = latest.get("number")
            if raw_num is None:
                time.sleep(2)
                continue
            raw_num = int(raw_num)
            actual = big_small_wingo(raw_num)

        # Feed brain
        brain.ingest(period, actual, raw_num)

        # Evaluate previous prediction
        if current_pred and current_pred["period"] == period:
            pred_val = current_pred["pred"]
            pred_num = current_pred.get("num", -1)
            brain.learn(pred_val, actual)
            s = brain.get_stats()

            result_emoji = "✅" if pred_val == actual else "❌"
            number_match = "🎯 JACKPOT!" if pred_num == raw_num else ""
            
            if pred_val == actual:
                session["wins"] += 1
                try:
                    bot.send_sticker(chat_id, SURESHOT_STICKER_ID)
                except Exception:
                    pass
                
                streak_ui = "🔥" * min(s["streak_w"], 5) if s["streak_w"] > 0 else ""
                
                outcome_msg = (
                    f"╔══════════════════════════════════╗\n"
                    f"║  {result_emoji} WIN! {streak_ui}    ║\n"
                    f"╚══════════════════════════════════╝\n"
                    f"🎯 {pred_val} ({pred_num}) → {actual} ({raw_num})\n"
                    f"{number_match}\n"
                    f"🏆 Progress: {session['wins']}/{target}\n"
                    f"📊 WR: {s['win_rate']:.0f}% ({s['wins']}W/{s['losses']}L)"
                )
            else:
                brain._check_streak_mode()
                streak_ui = "⚠️" * min(s["streak_l"], 3) if s["streak_l"] > 0 else ""
                
                outcome_msg = (
                    f"╔══════════════════════════════════╗\n"
                    f"║  {result_emoji} LOSS {streak_ui}     ║\n"
                    f"╚══════════════════════════════════╝\n"
                    f"🎯 {pred_val} ({pred_num}) → {actual} ({raw_num})\n"
                    f"🔄 ML Weights Updating...\n"
                    f"📊 WR: {s['win_rate']:.0f}% ({s['wins']}W/{s['losses']}L)"
                )
            
            try:
                bot.send_message(chat_id, outcome_msg, parse_mode="HTML")
            except Exception:
                pass
            current_pred = None

        # Target reached?
        if session["wins"] >= target:
            session["running"] = False
            s = brain.get_stats()
            voters_rep = brain.get_top_voters_report()
            
            ui = (
                f"╔══════════════════════════════════════╗\n"
                f"║  🏆 TARGET ACHIEVED! 🏆             ║\n"
                f"║  {target}/{target} WINS              ║\n"
                f"╚══════════════════════════════════════╝\n\n"
                f"📊 <b>Final Stats:</b>\n"
                f"✅ Wins: {s['wins']} | ❌ Losses: {s['losses']}\n"
                f"🎯 Win Rate: {s['win_rate']:.1f}%\n"
                f"📚 LR: {s['lr']:.2f}\n"
                f"🔄 Streak Mode: {'ON' if s['streak_mode'] else 'OFF'}\n\n"
                f"🧠 <b>Top Voters:</b>\n{voters_rep}\n\n"
                f"💡 Type /start for new session."
            )
            bot.send_message(chat_id, ui, parse_mode="HTML", reply_markup=ReplyKeyboardRemove())
            break

        # Generate prediction
        if not current_pred and period not in seen_periods:
            seen_periods.add(period)
            next_period = str(int(period) + 1)
            result = brain.predict(next_period)

            pred_val = result["prediction"]
            confidence = result["confidence"]
            pred_num = result["predicted_number"]
            top_voters = result["top_voters"]
            streak_mode = result.get("streak_mode", False)

            current_pred = {"period": next_period, "pred": pred_val, "num": pred_num}

            # Build premium UI - FIXED: Define masked_period before using it
            abc = next_period[-3:] if len(next_period) >= 3 else next_period
            masked_period = f"20𝙓𝙓𝙓𝙓𝙓𝙓{abc}"
            
            pred_emoji = "🟢" if pred_val == "BIG" else "🔴"
            pred_display = f"{pred_emoji} {pred_val}"

            # Top voters display
            voter_lines = []
            for vname, conf, score in top_voters[:6]:
                name = vname.replace("_", " ").title()[:18]
                voter_lines.append(f"  • {name} ({conf*100:.0f}%)")
            voters_str = "\n".join(voter_lines) if voter_lines else "  • Learning..."

            # Confidence bar
            bar_filled = int(confidence / 10)
            conf_bar = "█" * bar_filled + "░" * (10 - bar_filled)

            # Stats
            s = brain.get_stats()
            stat_str = ""
            if s["total"] > 0:
                streak_indicators = ""
                if s["streak_w"] >= 2:
                    streak_indicators = f"🔥 {s['streak_w']}W"
                elif s["streak_l"] >= 2:
                    streak_indicators = f"⚠️ {s['streak_l']}L"
                
                stat_str = (
                    f"  📈 {s['wins']}W/{s['losses']}L "
                    f"({s['win_rate']:.0f}% WR) {streak_indicators}"
                )

            k3_note = "\n💠 BIG=Sum≥11 | SMALL=Sum≤10" if game_type == "k3" else ""
            streak_note = "🔄 SELF-CORRECTION ACTIVE" if streak_mode else ""

            msg = (
                f"╔══════════════════════════════════════╗\n"
                f"║  🧠 ML PREDICTION v11.0            ║\n"
                f"╚══════════════════════════════════════╝\n\n"
                f"🎮 <b>{game_name}</b>{k3_note}\n"
                f"🔢 <code>{masked_period}</code>\n"
                f"{streak_note}\n\n"
                f"╔══════════════════════════════════════╗\n"
                f"║  🤖 <b>Top Voters</b>                ║\n"
                f"╚══════════════════════════════════════╝\n"
                f"{voters_str}\n\n"
                f"╔══════════════════════════════════════╗\n"
                f"║  🎯 <b>SIGNAL: {pred_display}</b>    ║\n"
                f"║  🔢 <b>NUMBER: {pred_num}</b>        ║\n"
                f"║  📊 [{conf_bar}] {confidence:.1f}%  ║\n"
                f"╚══════════════════════════════════════╝\n"
                f"{stat_str}"
            )
            try:
                bot.send_message(chat_id, msg, parse_mode="HTML")
            except Exception as e:
                print(f"[Send Error] {e}")

        time.sleep(3)


def _preload_history(brain: UltraMLPredictionEngine, api_url: str, game_type: str, n: int = 80):
    """Load historical results for warm-up."""
    try:
        if game_type == "k3":
            data, _ = fetch_k3(api_url)
        else:
            data, _ = fetch_wingo(api_url)

        if not data:
            return

        for entry in reversed(data[:n]):
            period = str(entry["issueNumber"])
            if game_type == "k3":
                raw = int(entry.get("sum", 0))
                val = big_small_k3(raw)
            else:
                raw = entry.get("number")
                if raw is None:
                    continue
                raw = int(raw)
                val = big_small_wingo(raw)
            brain.ingest(period, val, raw)

        print(f"[Preload] Loaded {min(n, len(data))} historical results")
    except Exception as e:
        print(f"[Preload Error] {e}")


# ══════════════════════════════════════════════════════════════════════════════
print("🧠 ULTRA ML Prediction Engine v11.0 Starting...")
print("🤖 45+ Neural Voters | 3-Layer Ensemble | Self-Correction")
print("🎯 Never Skips | Bayesian Calibration | Real-time Learning")
bot.polling(none_stop=True, interval=0)