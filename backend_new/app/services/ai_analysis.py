"""AI analysis service for KOL matching and evaluation."""
from typing import Dict, Any, List
import random
from decimal import Decimal

from app.models.project import Project
from app.models.kol import KOL
from app.models.platform_account import PlatformAccount
from app.models.project_kol_list import AIRecommendation


class AIAnalysisService:
    """Service for AI-powered KOL analysis and matching."""

    @staticmethod
    def calculate_match_score(
        project: Project, kol: KOL, platform_account: PlatformAccount
    ) -> Dict[str, Any]:
        """
        Calculate AI match score between a project and a KOL.
        
        TODO: Replace with actual AI model (e.g., GPT-4, Claude, or custom model)
        Current implementation: Rule-based scoring as placeholder
        
        Returns:
            Dict containing:
            - score: int (0-100)
            - recommendation: AIRecommendation enum
            - reasoning: str explaining the score
        """
        score = 0
        reasoning_parts = []

        # 1. Platform matching (20 points)
        if kol.primary_platform in project.platforms:
            score += 20
            reasoning_parts.append(
                f"✓ Platform match: KOL active on {kol.primary_platform}"
            )
        else:
            reasoning_parts.append(
                f"✗ Platform mismatch: KOL on {kol.primary_platform}, project needs {project.platforms}"
            )

        # 2. Audience size (15 points)
        if platform_account.followers:
            if platform_account.followers >= 500000:
                score += 15
                reasoning_parts.append("✓ Large audience (500K+ followers)")
            elif platform_account.followers >= 100000:
                score += 12
                reasoning_parts.append("✓ Medium audience (100K+ followers)")
            elif platform_account.followers >= 10000:
                score += 8
                reasoning_parts.append("✓ Small audience (10K+ followers)")
            else:
                reasoning_parts.append("✗ Limited audience (<10K followers)")

        # 3. Engagement rate (20 points)
        if platform_account.engagement_rate:
            rate = float(platform_account.engagement_rate)
            if rate >= 5.0:
                score += 20
                reasoning_parts.append(f"✓ Excellent engagement ({rate}%)")
            elif rate >= 3.0:
                score += 15
                reasoning_parts.append(f"✓ Good engagement ({rate}%)")
            elif rate >= 1.0:
                score += 10
                reasoning_parts.append(f"○ Average engagement ({rate}%)")
            else:
                reasoning_parts.append(f"✗ Low engagement ({rate}%)")

        # 4. Content style matching (15 points)
        # TODO: Use NLP to analyze content similarity
        if kol.content_style:
            score += random.randint(8, 15)
            reasoning_parts.append(
                f"○ Content style '{kol.content_style}' analyzed (placeholder score)"
            )

        # 5. Commercial degree (10 points)
        if kol.commercial_degree is not None:
            if 3 <= kol.commercial_degree <= 7:  # Sweet spot
                score += 10
                reasoning_parts.append(
                    f"✓ Good commercial balance (score: {kol.commercial_degree}/10)"
                )
            else:
                score += 5
                reasoning_parts.append(
                    f"○ Commercial degree: {kol.commercial_degree}/10"
                )

        # 6. Historical performance (10 points)
        if kol.collaboration_count > 0:
            score += 5
            reasoning_parts.append(
                f"✓ Previous collaborations: {kol.collaboration_count}"
            )
        if kol.avg_roi and float(kol.avg_roi) > 1.0:
            score += 5
            reasoning_parts.append(f"✓ Positive ROI history: {kol.avg_roi}x")

        # 7. Risk flags (-10 points)
        if kol.risk_flags:
            score -= 10
            reasoning_parts.append(
                f"⚠ Risk flags present: {', '.join(kol.risk_flags)}"
            )

        # 8. Blacklist check (auto reject)
        if kol.is_blacklisted:
            score = 0
            return {
                "score": 0,
                "recommendation": AIRecommendation.NOT_RECOMMEND,
                "reasoning": f"❌ Blacklisted: {kol.blacklist_reason}",
            }

        # 9. Budget check (10 points)
        # TODO: Compare with actual quote prices when available
        score += random.randint(5, 10)
        reasoning_parts.append("○ Budget analysis pending (placeholder score)")

        # Determine recommendation
        if score >= 75:
            recommendation = AIRecommendation.STRONGLY_RECOMMEND
        elif score >= 50:
            recommendation = AIRecommendation.CONSIDER
        else:
            recommendation = AIRecommendation.NOT_RECOMMEND

        reasoning = "\n".join(reasoning_parts)
        reasoning += f"\n\n**Total Score: {score}/100**"

        return {
            "score": score,
            "recommendation": recommendation,
            "reasoning": reasoning,
        }

    @staticmethod
    def batch_analyze_kols(
        project: Project, kols_with_accounts: List[tuple[KOL, PlatformAccount]]
    ) -> List[Dict[str, Any]]:
        """
        Batch analyze multiple KOLs for a project.
        
        Args:
            project: The project to match against
            kols_with_accounts: List of (KOL, PlatformAccount) tuples
        
        Returns:
            List of analysis results sorted by score (highest first)
        """
        results = []
        for kol, account in kols_with_accounts:
            analysis = AIAnalysisService.calculate_match_score(
                project, kol, account
            )
            results.append({
                "kol_id": kol.id,
                "platform_account_id": account.id,
                **analysis,
            })

        # Sort by score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results