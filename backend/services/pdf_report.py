"""Professional PDF Report Generator with embedded Matplotlib charts and ReportLab tables."""

import io
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from backend.core.config import get_settings


class PDFReportService:
    """Renders structured full-strategy marketing intelligence reports to PDF."""

    PRIMARY_COLOR = colors.HexColor("#1E293B")
    ACCENT_COLOR = colors.HexColor("#4F46E5")
    MUTED_BG = colors.HexColor("#F1F5F9")
    BORDER_COLOR = colors.HexColor("#CBD5E1")

    def __init__(self) -> None:
        self.settings = get_settings()
        Path(self.settings.REPORTS_DIR).mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _escape(text: Any) -> str:
        raw = str(text or "")
        return (
            raw.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    @staticmethod
    def _build_evaluation_chart(category_scores: Dict[str, float]) -> Optional[io.BytesIO]:
        if not category_scores:
            return None
        labels = [k.replace("_", " ").title() for k in category_scores.keys()]
        values = [float(v) for v in category_scores.values()]

        fig, ax = plt.subplots(figsize=(6.5, 3.2), dpi=160)
        y_pos = range(len(labels))
        bars = ax.barh(y_pos, values, color="#4F46E5", height=0.58)
        ax.set_yticks(list(y_pos))
        ax.set_yticklabels(labels, fontsize=8.5)
        ax.invert_yaxis()
        ax.set_xlim(0, 105)
        ax.set_xlabel("Advisory Score (0-100)", fontsize=8.5)
        ax.set_title("Strategy Evaluation Dimension Scores (Advisory)", fontsize=10, fontweight="bold")
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        for bar, val in zip(bars, values):
            ax.text(val + 1.5, bar.get_y() + bar.get_height() / 2, f"{val:.0f}", va="center", fontsize=8)
        plt.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        plt.close(fig)
        buf.seek(0)
        return buf

    @staticmethod
    def _build_budget_chart(campaigns: List[Dict[str, Any]]) -> Optional[io.BytesIO]:
        if not campaigns:
            return None
        labels = [f"{c.get('platform', 'Channel')} ({c.get('currency', 'USD')} {c.get('recommended_budget', 0):,.0f})" for c in campaigns]
        values = [max(0.01, float(c.get("recommended_budget", 0))) for c in campaigns]

        fig, ax = plt.subplots(figsize=(6.2, 3.0), dpi=160)
        palette = ["#4F46E5", "#0EA5E9", "#10B981", "#F59E0B", "#EC4899"]
        ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=140, colors=palette[: len(values)], textprops={"fontsize": 8})
        ax.set_title("Recommended Campaign Budget Allocation", fontsize=10, fontweight="bold")
        plt.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png")
        plt.close(fig)
        buf.seek(0)
        return buf

    def generate_pdf(
        self,
        *,
        file_name: str,
        title: str,
        dossier: Dict[str, Any],
        executive_brief: Optional[Dict[str, Any]] = None,
    ) -> str:
        output_path = os.path.join(self.settings.REPORTS_DIR, file_name)
        doc = SimpleDocTemplate(
            output_path,
            pagesize=LETTER,
            rightMargin=0.65 * inch,
            leftMargin=0.65 * inch,
            topMargin=0.65 * inch,
            bottomMargin=0.65 * inch,
        )

        styles = getSampleStyleSheet()
        h1 = ParagraphStyle(
            "CustomH1",
            parent=styles["Heading1"],
            fontSize=18,
            textColor=self.PRIMARY_COLOR,
            spaceAfter=10,
        )
        h2 = ParagraphStyle(
            "CustomH2",
            parent=styles["Heading2"],
            fontSize=13,
            textColor=self.ACCENT_COLOR,
            spaceBefore=12,
            spaceAfter=6,
        )
        body = ParagraphStyle(
            "CustomBody",
            parent=styles["BodyText"],
            fontSize=9.5,
            leading=13.5,
            spaceAfter=5,
        )
        muted = ParagraphStyle(
            "CustomMuted",
            parent=styles["BodyText"],
            fontSize=8.5,
            textColor=colors.HexColor("#475569"),
            leading=12,
            spaceAfter=6,
        )

        story: List[Any] = []
        business = dossier.get("business", {})
        analysis = dossier.get("website_analysis", {})
        competitors = dossier.get("competitors", [])
        positioning = dossier.get("brand_positioning", {})
        personas = dossier.get("personas", [])
        strategy = dossier.get("strategy", {})
        platform_strategies = dossier.get("platform_strategies", [])
        calendar_items = dossier.get("content_calendar", [])
        seo = dossier.get("seo", {})
        campaigns = dossier.get("campaigns", [])
        evaluation = dossier.get("evaluation", {})

        # Cover / Header
        story.append(Paragraph(self._escape(title), h1))
        story.append(
            Paragraph(
                f"<b>Business:</b> {self._escape(business.get('name'))} | "
                f"<b>Website:</b> {self._escape(business.get('website_url'))} | "
                f"<b>Generated:</b> {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
                muted,
            )
        )
        story.append(Spacer(1, 8))

        # 1. Executive Summary
        story.append(Paragraph("1. Executive Summary", h2))
        exec_summary = (
            (executive_brief or {}).get("executive_summary")
            or strategy.get("executive_summary")
            or "Comprehensive digital marketing strategy dossier compiled from website analysis, competitive intelligence, and multi-agent strategy synthesis."
        )
        story.append(Paragraph(self._escape(exec_summary), body))

        # 2. Business & Website Analysis
        story.append(Paragraph("2. Business Overview & Website Analysis", h2))
        story.append(
            Paragraph(
                f"<b>Industry:</b> {self._escape(business.get('industry') or analysis.get('industry_detected') or 'Not specified')}<br/>"
                f"<b>Page Title:</b> {self._escape(analysis.get('page_title') or 'N/A')}<br/>"
                f"<b>Meta Description:</b> {self._escape(analysis.get('meta_description') or 'N/A')}",
                body,
            )
        )
        for vp in analysis.get("value_propositions", [])[:5]:
            story.append(Paragraph(f"• {self._escape(vp)}", body))

        # 3. Competitor Comparison
        story.append(Paragraph("3. Competitor Intelligence", h2))
        if competitors:
            comp_rows = [["Competitor", "Website", "Discovery Source", "Rationale"]]
            for c in competitors[:8]:
                comp_rows.append(
                    [
                        Paragraph(self._escape(c.get("name", "")), body),
                        Paragraph(self._escape(c.get("website_url", "")), body),
                        Paragraph(self._escape(c.get("discovery_source", "")), body),
                        Paragraph(self._escape((c.get("rationale") or "")[:140]), body),
                    ]
                )
            t = Table(comp_rows, colWidths=[1.3 * inch, 1.8 * inch, 1.1 * inch, 2.9 * inch])
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), self.PRIMARY_COLOR),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("GRID", (0, 0), (-1, -1), 0.5, self.BORDER_COLOR),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, self.MUTED_BG]),
                    ]
                )
            )
            story.append(t)
        else:
            story.append(Paragraph("No competitors linked yet.", muted))

        # 4. Brand Positioning
        story.append(Paragraph("4. Brand Positioning Analysis", h2))
        if positioning:
            story.append(
                Paragraph(
                    f"<b>Positioning Statement:</b> {self._escape(positioning.get('positioning_statement', 'N/A'))}",
                    body,
                )
            )
            for s in positioning.get("strengths", [])[:4]:
                story.append(Paragraph(f"• Strength: {self._escape(s)}", body))
            for g in positioning.get("growth_opportunities", [])[:4]:
                story.append(Paragraph(f"• Growth Opportunity: {self._escape(g)}", body))
        else:
            story.append(Paragraph("Brand positioning not generated yet.", muted))

        # 5. Customer Personas
        story.append(Paragraph("5. Customer Personas (AI-Estimated)", h2))
        if personas:
            story.append(
                Paragraph(
                    "Note: Persona attributes are AI estimates derived from public business/market signals rather than primary customer survey data.",
                    muted,
                )
            )
            for p in personas[:4]:
                story.append(
                    Paragraph(
                        f"<b>{self._escape(p.get('name'))}</b> — {self._escape(p.get('occupation'))} ({self._escape(p.get('age_range'))}, {self._escape(p.get('location'))})<br/>"
                        f"Pain Points: {self._escape(', '.join(p.get('pain_points', [])[:3]))} | "
                        f"Platforms: {self._escape(', '.join(p.get('preferred_social_platforms', [])[:4]))}",
                        body,
                    )
                )
        else:
            story.append(Paragraph("No personas generated yet.", muted))

        # 6. Platform Strategies
        story.append(Paragraph("6. Platform-Specific Marketing Strategies", h2))
        for ps in platform_strategies:
            story.append(
                Paragraph(
                    f"<b>{self._escape(ps.get('platform'))}</b> — Frequency: {self._escape(ps.get('posting_frequency'))}<br/>"
                    f"<b>Organic Focus:</b> {self._escape((ps.get('organic_strategy') or {}).get('focus', ps.get('content_strategy', '')))}<br/>"
                    f"<b>Paid Focus:</b> {self._escape((ps.get('paid_strategy') or {}).get('focus', 'Separate paid funnel recommendations'))}<br/>"
                    f"<b>KPIs:</b> {self._escape(', '.join(ps.get('kpis', [])[:4]))}",
                    body,
                )
            )

        # 7. SEO Recommendations
        story.append(Paragraph("7. SEO Intelligence", h2))
        if seo:
            story.append(Paragraph(self._escape(seo.get("metrics_disclaimer", "")), muted))
            prim = [k.get("keyword", "") for k in seo.get("primary_keywords", [])[:8]]
            story.append(Paragraph(f"<b>Primary Keywords:</b> {self._escape(', '.join(prim))}", body))
            for bt in seo.get("blog_titles", [])[:5]:
                story.append(Paragraph(f"• Blog Idea: {self._escape(bt)}", body))
        else:
            story.append(Paragraph("SEO recommendations not generated yet.", muted))

        # 8. Campaigns & Budget Chart
        story.append(Paragraph("8. Campaign & Budget Recommendations", h2))
        if campaigns:
            story.append(Paragraph(self._escape(campaigns[0].get("budget_disclaimer", "")), muted))
            budget_buf = self._build_budget_chart(campaigns)
            if budget_buf:
                story.append(Image(budget_buf, width=5.6 * inch, height=2.7 * inch))
            for c in campaigns:
                story.append(
                    Paragraph(
                        f"• <b>{self._escape(c.get('campaign_name'))}</b> ({self._escape(c.get('platform'))}) — "
                        f"Recommended Budget: {self._escape(c.get('currency'))} {float(c.get('recommended_budget', 0)):,.2f}",
                        body,
                    )
                )
        else:
            story.append(Paragraph("No campaign plans generated yet.", muted))

        # 9. Strategy Evaluation & Chart
        story.append(Paragraph("9. Strategy Evaluation (Advisory)", h2))
        if evaluation:
            story.append(Paragraph(self._escape(evaluation.get("advisory_disclaimer", "")), muted))
            story.append(
                Paragraph(
                    f"<b>Overall Advisory Score:</b> {evaluation.get('overall_score', 0)} / 100",
                    body,
                )
            )
            eval_buf = self._build_evaluation_chart(evaluation.get("category_scores", {}))
            if eval_buf:
                story.append(Image(eval_buf, width=6.0 * inch, height=2.9 * inch))
        else:
            story.append(Paragraph("Strategy evaluation not run yet.", muted))

        # 10. 30-Day Content Calendar
        if calendar_items:
            story.append(PageBreak())
            story.append(Paragraph("10. 30-Day Content Calendar", h2))
            cal_rows = [["Day", "Date", "Platform", "Format", "Topic", "CTA"]]
            for item in calendar_items[:30]:
                cal_rows.append(
                    [
                        str(item.get("day_number", "")),
                        str(item.get("scheduled_date", "")),
                        Paragraph(self._escape(item.get("platform", "")), body),
                        Paragraph(self._escape(item.get("content_format", "")), body),
                        Paragraph(self._escape((item.get("content_topic") or "")[:90]), body),
                        Paragraph(self._escape((item.get("call_to_action") or "")[:60]), body),
                    ]
                )
            cal_table = Table(
                cal_rows,
                colWidths=[0.4 * inch, 0.85 * inch, 0.9 * inch, 0.95 * inch, 2.5 * inch, 1.5 * inch],
                repeatRows=1,
            )
            cal_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), self.PRIMARY_COLOR),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("GRID", (0, 0), (-1, -1), 0.4, self.BORDER_COLOR),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, self.MUTED_BG]),
                    ]
                )
            )
            story.append(cal_table)

        # 11. Final Actionable Recommendations
        if executive_brief and executive_brief.get("final_actionable_recommendations"):
            story.append(Paragraph("11. Final Actionable Recommendations", h2))
            for rec in executive_brief["final_actionable_recommendations"]:
                story.append(Paragraph(f"• {self._escape(rec)}", body))

        doc.build(story)
        return output_path
